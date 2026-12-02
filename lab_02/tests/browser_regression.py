import concurrent.futures
import json
import os
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request


def request(path):
    with urllib.request.urlopen("http://127.0.0.1:5000/" + path, timeout=2) as response:
        return json.load(response)


with tempfile.TemporaryDirectory() as directory:
    env = dict(os.environ, PORT="5000", DATA_FILE=directory + "/counter.txt")
    server = subprocess.Popen([sys.executable, "/app/main.py"], env=env,
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    idle = None
    try:
        for attempt in range(50):
            try:
                request("counter")
                break
            except OSError:
                time.sleep(0.1)
        else:
            raise RuntimeError("Server did not start")

        # Браузер может заранее открыть TCP-соединение и не отправить запрос.
        idle = socket.create_connection(("127.0.0.1", 5000), timeout=2)
        time.sleep(0.3)
        try:
            count = request("counter")["count"]
        except (TimeoutError, OSError) as error:
            if "--expect-blocking" not in sys.argv:
                raise
            print("REPRODUCED: idle browser connection blocks the old single-threaded server")
            print(type(error).__name__ + ": " + str(error))
        else:
            if "--expect-blocking" in sys.argv:
                raise AssertionError("Old server did not reproduce the expected blocking")
            assert count == 0
            print("PASS: /counter responds while an idle browser connection stays open")

        idle.close()
        idle = None

        if "--expect-blocking" not in sys.argv:
            with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
                values = list(pool.map(lambda _: request("increment")["count"], range(40)))
            assert sorted(values) == list(range(1, 41)), values
            assert request("counter")["count"] == 40
            print("PASS: 40 concurrent increments produce exactly 1..40 with no lost updates")
    finally:
        if idle is not None:
            idle.close()
        server.terminate()
        try:
            server.wait(timeout=3)
        except subprocess.TimeoutExpired:
            server.kill()
            server.wait()
