# Лабораторная работа № 2. Docker

**Выполнили:**

- Виноградов Михаил Романович
- Вершков Савва Андреевич

**Группа:** М8О-103БВ-26

**Дата проверки:** 23 ноября 2026 года

## 1. Цель

Собрать Docker-образ HTTP-сервиса и проверить проброс порта, запись в volume,
запрет записи при read-only монтировании и сохранение данных после удаления контейнера.

## 2. Структура проекта

```text
service/
├── main.py                         HTTP-сервис и файловый счётчик
├── requirements.txt                версии библиотек
├── Dockerfile                      сборка и запуск образа
├── .env                            настройки локального запуска
├── .dockerignore                   исключения для Docker
├── .gitignore                      исключения для Git
├── README.md                       инструкция по запуску
├── REPORT.md                       отчёт
├── logs/
│   ├── run-2026-11-21.md            первоначальная проверка
│   └── browser-fix-2026-11-23.md    проверка версии 1.1
└── tests/
    └── browser_regression.py       проверка соединений и параллельных запросов
```

## 3. Приложение

Сервис написан на Python с Flask. Значение счётчика хранится в текстовом файле.

| Адрес | Действие |
|---|---|
| `GET /counter` | Читает значение без записи в файл |
| `GET /increment` | Увеличивает значение на 1 и записывает его |

Ответ содержит `count`, `container` и `file`: число, имя хоста контейнера
и абсолютный путь к файлу. Параметр `--hostname` задаётся равным `--name`.
Если файла нет, чтение возвращает 0 и не создаёт файл.

При отказе записи обработчик перехватывает `OSError` и возвращает HTTP 500
с описанием ошибки. Значение счётчика не меняется, сервис продолжает работать.

Порт и путь к файлу читаются через `os.getenv()`. `python-dotenv` загружает
`.env` рядом с `main.py`. Установленные переменные окружения имеют приоритет.
Локальные настройки:

```dotenv
PORT=5000
DATA_FILE=data/counter.txt
```

В контейнере используются `PORT=5000` и `DATA_FILE=/data/counter.txt`.
Их можно изменить параметрами `docker run -e`.

Flask запущен с `threaded=True`. Чтение и изменение счётчика защищены
`threading.Lock`, чтобы параллельные запросы не перезаписывали результаты
друг друга. Блокировка действует внутри одного процесса приложения.

## 4. Docker-образ

```dockerfile
FROM python:3.13-alpine

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY main.py .
RUN mkdir -p /data

ENV PORT=5000 DATA_FILE=/data/counter.txt
EXPOSE 5000

CMD ["python", "main.py"]
```

Базовый образ — `python:3.13-alpine`. Сборка одноэтапная: отдельного этапа
компиляции в проекте нет. Версии библиотек закреплены в `requirements.txt`.
Напрямую используются Flask и python-dotenv; остальные пакеты — зависимости Flask.

Зависимости устанавливаются до копирования `main.py`. При изменении кода
Docker может использовать готовый слой с библиотеками. `--no-cache-dir`
отключает загрузочный кэш pip внутри образа.

В `.dockerignore` разрешены только `main.py` и `requirements.txt`.
Локальные данные, `.env`, `.git`, отчёт и логи не копируются в образ.

Каталог `/data` создаётся при сборке. Volume подключается к нему с записью
или с суффиксом `:ro`. Пользователь по умолчанию образа имеет права записи.
Для сохранения данных новый контейнер подключается к тому же именованному volume.

Сервер слушает `0.0.0.0:5000`, чтобы принимать подключения через сетевой
интерфейс контейнера. Параметр `-p 127.0.0.1:18080:5000` публикует сервис
на порту 18080 компьютера. `EXPOSE` сам по себе порт не публикует.

## 5. Проверка

Проверка версии `ipr-lab2:1.1` выполнена в PowerShell на Windows с Docker Desktop 4.99.0
и Docker Engine 29.9.3. В образе установлен Python 3.13.18.
Команды выполнены из папки `service`.

Ниже приведены команды и результаты сохранённого прогона. В HTTP-ответах
оставлены статус и JSON, вывод сборки сокращён. Полный вывод со всеми
заголовками и этапами сборки: [лог от 23 ноября](logs/browser-fix-2026-11-23.md).

### Сборка

```powershell
PS> docker build --progress=plain -t ipr-lab2:1.1 .
#12 naming to docker.io/library/ipr-lab2:1.1 done
#12 unpacking to docker.io/library/ipr-lab2:1.1
#12 unpacking to docker.io/library/ipr-lab2:1.1 0.2s done
#12 DONE 0.7s
```

### Запись в volume: rw

```powershell
PS> docker volume create ipr-lab2-data-20261123
ipr-lab2-data-20261123

PS> docker run -d --name ipr-lab2-rw-20261123 --hostname ipr-lab2-rw-20261123 -p 127.0.0.1:18080:5000 -v ipr-lab2-data-20261123:/data ipr-lab2:1.1
29e7116b39c2f58a38c3c88973a97d5085fbe358b4b2fd01c02d6337a0964ed5

PS> curl.exe --silent --show-error -i http://127.0.0.1:18080/counter
HTTP/1.1 200 OK
{"container":"ipr-lab2-rw-20261123","count":0,"file":"/data/counter.txt"}

PS> docker exec ipr-lab2-rw-20261123 sh -c 'if [ ! -e /data/counter.txt ]; then echo FILE_NOT_CREATED_BY_READ; else exit 1; fi'
FILE_NOT_CREATED_BY_READ

PS> curl.exe --silent --show-error -i http://127.0.0.1:18080/increment
HTTP/1.1 200 OK
{"container":"ipr-lab2-rw-20261123","count":1,"file":"/data/counter.txt"}

PS> curl.exe --silent --show-error -i http://127.0.0.1:18080/increment
HTTP/1.1 200 OK
{"container":"ipr-lab2-rw-20261123","count":2,"file":"/data/counter.txt"}

PS> curl.exe --silent --show-error -i http://127.0.0.1:18080/counter
HTTP/1.1 200 OK
{"container":"ipr-lab2-rw-20261123","count":2,"file":"/data/counter.txt"}

PS> docker exec ipr-lab2-rw-20261123 cat /data/counter.txt
2
```

Чтение не создало файл. Два запроса увеличили счётчик до 2;
повторное чтение и содержимое файла подтвердили значение.

### Сохранение данных: volume

```powershell
PS> docker stop ipr-lab2-rw-20261123
ipr-lab2-rw-20261123

PS> docker rm ipr-lab2-rw-20261123
ipr-lab2-rw-20261123

PS> docker run -d --name ipr-lab2-volume-20261123 --hostname ipr-lab2-volume-20261123 -p 127.0.0.1:18080:5000 -v ipr-lab2-data-20261123:/data ipr-lab2:1.1
f5f34210fcc8243cc08399f430cfa5dbaffa2c4bc4e0bb312dad4b8b0e49275e

PS> curl.exe --silent --show-error -i http://127.0.0.1:18080/counter
HTTP/1.1 200 OK
{"container":"ipr-lab2-volume-20261123","count":2,"file":"/data/counter.txt"}

PS> curl.exe --silent --show-error -i http://127.0.0.1:18080/increment
HTTP/1.1 200 OK
{"container":"ipr-lab2-volume-20261123","count":3,"file":"/data/counter.txt"}

PS> docker volume inspect ipr-lab2-data-20261123
[
    {
        "CreatedAt": "2026-11-23T20:21:30Z",
        "Driver": "local",
        "Labels": null,
        "Mountpoint": "/var/lib/docker/volumes/ipr-lab2-data-20261123/_data",
        "Name": "ipr-lab2-data-20261123",
        "Options": null,
        "Scope": "local"
    }
]
```

После удаления первого контейнера новый прочитал 2 и увеличил счётчик до 3.
Поле `Mountpoint` показывает каталог volume внутри Linux-среды Docker Desktop:

```text
/var/lib/docker/volumes/ipr-lab2-data-20261123/_data
```

### Только чтение: ro

```powershell
PS> docker stop ipr-lab2-volume-20261123
ipr-lab2-volume-20261123

PS> docker rm ipr-lab2-volume-20261123
ipr-lab2-volume-20261123

PS> docker run -d --name ipr-lab2-ro-20261123 --hostname ipr-lab2-ro-20261123 -p 127.0.0.1:18080:5000 -v ipr-lab2-data-20261123:/data:ro ipr-lab2:1.1
c02c5aeb378d2813f7b5bcb5b2db77e2732c72e88e48393b17c3840ee98a5798

PS> curl.exe --silent --show-error -i http://127.0.0.1:18080/increment
HTTP/1.1 500 INTERNAL SERVER ERROR
{"container":"ipr-lab2-ro-20261123","count":3,"error":"Не удалось записать счётчик: [Errno 30] Read-only file system: '/data/counter.txt'","file":"/data/counter.txt"}

PS> curl.exe --silent --show-error -i http://127.0.0.1:18080/counter
HTTP/1.1 200 OK
{"container":"ipr-lab2-ro-20261123","count":3,"file":"/data/counter.txt"}

PS> docker exec ipr-lab2-ro-20261123 cat /data/counter.txt
3

PS> docker stop ipr-lab2-ro-20261123
ipr-lab2-ro-20261123

PS> docker rm ipr-lab2-ro-20261123
ipr-lab2-ro-20261123
```

Запись вернула HTTP 500. После ошибки чтение вернуло HTTP 200 и прежнее
значение 3. Контейнеры остановлены и удалены; именованный volume сохранён.

Для повторного прогона с нуля нужны свободные имена контейнеров и новый volume.
Повторная команда `docker volume create` с существующим именем данные не очищает.
Команды отдельного демонстрационного запуска приведены в [README](README.md).

### Дополнительные проверки

| Проверка | Результат |
|---|---|
| `python -m pip check` | `No broken requirements found.` |
| Чтение `.env` | Порт 5000, файл `/app/data/counter.txt` |
| Переопределение через `-e` | Порт 5050, файл `/data/custom.txt` |
| Пустое предварительное соединение | Остальные запросы продолжают обслуживаться |
| 40 запросов в 8 потоках | Получены все значения от 1 до 40 без потерь |

Тест соединений и параллельных запросов: [browser_regression.py](tests/browser_regression.py).
Команды и вывод дополнительных проверок находятся в полном логе.

## 6. Ответы на вопросы

**Почему приложение не может записать в read-only volume?**

Режим монтирования проверяет ядро Linux. Попытка записи получает ошибку
`Read-only file system`. Обычный код приложения и изменение прав файла
не снимают этот запрет. Нужно изменить монтирование при запуске контейнера.

**Почему без проброса порта сервис недоступен с хоста?**

Контейнер имеет отдельную сетевую среду. Его порт 5000 не становится
автоматически портом Windows-компьютера. Параметр `-p` создаёт перенаправление
с порта компьютера на порт контейнера.

**Чем удаление контейнера отличается от удаления образа?**

`docker rm` удаляет экземпляр приложения и его записываемый слой.
Образ и именованный volume остаются. Из образа можно создать новый контейнер
и подключить прежние данные. `docker image rm` удаляет образ или его тег;
volume удаляется отдельной командой `docker volume rm`.

## 7. Вывод

Сервис собран и запущен в Docker. Проверены запись в volume, сохранение счётчика
после удаления контейнера и отказ записи в режиме `ro`. После ошибки записи
сервис продолжил отвечать на чтение.
