import os
from fcntl import LOCK_EX, flock
from pathlib import Path

from flask import Flask

app = Flask(__name__)
counter_file = Path(os.getenv("DATA_FILE", "/data/counter.txt"))
service_name = os.getenv("SERVICE_NAME", "local")


def read_count():
    try:
        return int(counter_file.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return 0


def response(count):
    return {"count": count, "container": service_name, "file": str(counter_file)}


@app.get("/counter")
def counter():
    return response(read_count())


def increment_count():
    counter_file.parent.mkdir(parents=True, exist_ok=True)
    with counter_file.with_suffix(".lock").open("a") as lock:
        # Две реплики меняют число по очереди.
        flock(lock, LOCK_EX)
        count = read_count() + 1
        # Сначала записываем целое число, затем заменяем старый файл.
        temp_file = counter_file.with_suffix(".tmp")
        temp_file.write_text(str(count), encoding="utf-8")
        temp_file.replace(counter_file)
    return count


@app.get("/increment")
def increment():
    return response(increment_count())


@app.errorhandler(OSError)
@app.errorhandler(ValueError)
def file_error(_error):
    return {"error": "Ошибка файла счётчика"}, 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))
