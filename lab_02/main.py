import os
import socket
from pathlib import Path
from threading import Lock

from dotenv import load_dotenv
from flask import Flask

load_dotenv(Path(__file__).with_name(".env"))

app = Flask(__name__)
app.json.ensure_ascii = False
data_file = Path(os.getenv("DATA_FILE", "data/counter.txt")).resolve()
port = int(os.getenv("PORT", "5000"))
counter_lock = Lock()


def read_count():
    # Пока файл не создан, счётчик равен нулю.
    if not data_file.exists():
        return 0
    return int(data_file.read_text(encoding="utf-8"))


def result(count):
    return {
        "count": count,
        "container": socket.gethostname(),
        "file": str(data_file),
    }


@app.get("/counter")
def counter():
    # Только читаем: этот адрес работает и с read-only volume.
    with counter_lock:
        return result(read_count())


@app.get("/increment")
def increment():
    with counter_lock:
        count = read_count()
        try:
            data_file.parent.mkdir(parents=True, exist_ok=True)
            data_file.write_text(str(count + 1), encoding="utf-8")
        except OSError as error:
            response = result(count)
            response["error"] = f"Не удалось записать счётчик: {error}"
            return response, 500
        return result(count + 1)


@app.errorhandler(OSError)
@app.errorhandler(ValueError)
def file_error(error):
    response = result(None)
    response["error"] = f"Не удалось прочитать счётчик: {error}"
    return response, 500


if __name__ == "__main__":
    # Потоки не дают пустому соединению браузера остановить весь сервер.
    app.run(host="0.0.0.0", port=port, threaded=True)
