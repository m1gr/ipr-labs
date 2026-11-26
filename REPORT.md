# Лабораторная работа № 2. Docker

**Дисциплина:** ИПР  
**Выполнили:**

- Виноградов Михаил Романович
- Вершков Савва Андреевич

**Группа:** М8О-103БВ-26  
**Дата выполнения и проверки:** 21 ноября 2026 года
**Исправление и повторная проверка:** 23 ноября 2026 года

## 1. Цель работы

Освоить базовый рабочий цикл Docker: сборку образа Python-приложения,
запуск контейнера, проброс портов, подключение Docker volume для хранения
данных и работу с монтированием в режиме «только для чтения».

## 2. Задание и результат

Разработан HTTP-сервис на Python и Flask. Счётчик хранится в текстовом файле.
Сервис предоставляет два адреса:

| Запрос | Назначение | Успешный ответ |
|---|---|---|
| `GET /counter` | Прочитать значение без записи в файл | HTTP 200 и JSON |
| `GET /increment` | Увеличить значение на 1 и сохранить его | HTTP 200 и JSON |

Ответ содержит `count` — значение счётчика, `container` — имя хоста внутри
контейнера, `file` — абсолютный путь к файлу данных. При запуске `--hostname`
задаётся равным `--name`, поэтому поле `container` совпадает с именем контейнера.

При отсутствии файла чтение возвращает 0, не создавая файл. Первый успешный
запрос `/increment` создаёт файл и записывает 1. При ошибке записи сервис
возвращает HTTP 500 и JSON с описанием ошибки, сохраняя работоспособность.

Проверены сценарии `rw`, `volume` и `ro`. Фактические команды, HTTP-ответы
и вывод Docker приведены в разделе 6 и отдельно в [логе](logs/run-2026-11-21.md).

## 3. Структура проекта

Корень решения — папка `service`. Она является отдельным локальным Git-репозиторием.
Соседняя папка `idp-lab-2` содержит исходные материалы преподавателя и не входит
в репозиторий решения.

```text
service/
├── .git/                       история локального Git-репозитория
├── .dockerignore               исключения из контекста сборки Docker
├── .env                        настройки для локального запуска
├── .gitignore                  исключения для Git
├── Dockerfile                  инструкция по сборке и запуску образа
├── main.py                     весь код HTTP-сервиса
├── requirements.txt            точные версии зависимостей
├── README.md                   инструкция по запуску
├── REPORT.md                   настоящий отчёт
└── logs/
    └── run-2026-11-21.md        фактический вывод проверки
```

При локальном запуске после первого увеличения создаётся `data/counter.txt`.
В Docker файл находится по пути `/data/counter.txt` в подключённом volume.
Данные счётчика исключены из Git и Docker-контекста.

## 4. Ключевые решения

### 4.1. Простая реализация на Python

Весь сервис размещён в одном файле `main.py`.

- `read_count()` читает число из файла, а при отсутствии файла возвращает 0.
- `result(count)` создаёт словарь с полями `count`, `container` и `file`.
- `counter()` возвращает результат чтения без изменения файла.
- `increment()` читает значение, записывает увеличенное число и возвращает его.
- `file_error()` обрабатывает ошибки чтения и некорректное содержимое файла.

Flask преобразует возвращаемый словарь Python в JSON. Настройка
`app.json.ensure_ascii = False` сохраняет русские буквы в сообщениях об ошибках.
Для имени хоста используется `socket.gethostname()`.

Сервис запускается с `threaded=True`: отдельные соединения обслуживаются
в разных потоках. Поэтому заранее открытое браузером соединение без HTTP-запроса
не блокирует остальные запросы.

`counter_lock = Lock()` из стандартного модуля `threading` защищает чтение
и весь цикл «прочитать — увеличить — записать». Пока один запрос работает
с файлом, другой ожидает освобождения блокировки. Это предотвращает потерю
увеличений и чтение файла в середине записи. Блокировка автоматически
освобождается при выходе из `with`, в том числе при ошибке.

Решение рассчитано на один процесс приложения. Для одновременной записи
из нескольких контейнеров потребовалась бы межпроцессная синхронизация
или база данных. Подробности исправления и проверки приведены в разделе 10.

### 4.2. Переменные окружения и dotenv

В `.env` содержатся настройки локального запуска:

```dotenv
PORT=5000
DATA_FILE=data/counter.txt
```

В начале программы выполняется:

```python
load_dotenv(Path(__file__).with_name(".env"))
data_file = Path(os.getenv("DATA_FILE", "data/counter.txt")).resolve()
port = int(os.getenv("PORT", "5000"))
```

`load_dotenv()` читает `.env` рядом с `main.py`. `os.getenv()` получает значения
из окружения, а при отсутствии использует значения по умолчанию.
`resolve()` формирует абсолютный путь. Установленные переменные окружения
имеют приоритет: `load_dotenv()` по умолчанию не перезаписывает их.

При обычной Docker-сборке `.env` не включается в образ. Настройки задаёт Dockerfile:

```dockerfile
ENV PORT=5000 DATA_FILE=/data/counter.txt
```

При запуске контейнера их можно изменить параметрами `-e PORT=...` и
`-e DATA_FILE=...`. В разделе 6 отдельно проверены чтение настоящего `.env`
и приоритет значений, переданных через `-e`.

### 4.3. Зависимости

В `requirements.txt` зафиксированы точные версии всех используемых пакетов:

```text
Flask==3.1.3
python-dotenv==1.2.4
blinker==1.9.0
click==8.5.1
itsdangerous==2.2.0
Jinja2==3.1.6
MarkupSafe==3.0.4
Werkzeug==3.1.9
```

Flask реализует HTTP-сервис, python-dotenv загружает `.env`, остальные пакеты
являются прямыми или косвенными зависимостями Flask.
Команда `python -m pip check` в собранном образе подтвердила согласованность зависимостей.

Программа напрямую использует Flask и python-dotenv. Остальные пакеты устанавливаются
автоматически вместе с Flask; их версии указаны явно для воспроизводимости сборки.

23 ноября 2026 года из списка удалена лишняя зависимость `colorama`:
[Click 8.5.1 не объявляет её зависимостью](https://github.com/pallets/click/blob/8.5.1/pyproject.toml).
Лог раздела 6 относится к прогону 21 ноября. В использованном Linux-образе
Colorama не устанавливалась из-за условия Windows, поэтому состав установленных
Linux-пакетов и код приложения после этой правки не изменились.

### 4.4. Базовый образ и порядок слоёв

Используется облегчённый образ `python:3.13-alpine`, содержащий Python и Alpine Linux.
Состав Dockerfile:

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

Сначала копируется список зависимостей, затем устанавливаются библиотеки,
и только после этого копируется изменяемый код приложения. При изменении
только `main.py` Docker может повторно использовать слой с установленными
зависимостями. В фактическом логе сборки видно использование `CACHED`.

`--no-cache-dir` отключает сохранение загрузочного кэша pip в образе.
Это отдельный механизм: он не отключает кэширование слоёв Docker.

Отдельный этап компиляции для этого небольшого Python-приложения отсутствует,
поэтому использована одноэтапная сборка. Multi-stage в задании указан как
возможное улучшение; для данного решения оставлен более простой Dockerfile.
В логе сборки сохранён digest фактически использованного базового образа.

### 4.5. Исключения из контекста сборки

Содержимое `.dockerignore`:

```text
*
!main.py
!requirements.txt
```

Правила исключают файлы проекта, кроме двух файлов, необходимых для приложения.
В контекст не попадают `.git`, `.env`, виртуальное окружение, локальные данные,
отчёт и логи. Сам Dockerfile и `.dockerignore` передаются Docker как файлы
управления сборкой, но не копируются в образ инструкциями `COPY`.

`.gitignore` отдельно исключает `__pycache__/`, `.venv/` и `data/` из Git.
Файл `.env` содержит только учебные настройки порта и пути; он включён в репозиторий.

### 4.6. Запись в Docker volume

Каталог `/data` создаётся внутри образа командой `RUN mkdir -p /data`.
Volume подключается к этому каталогу:

```text
-v ipr-lab2-data-20261121:/data
```

Без суффикса `:ro` монтирование допускает чтение и запись. Приложение работает
от пользователя по умолчанию базового образа, который может записывать в этот
каталог. Перед записью программа также создаёт родительский каталог файла,
если он отсутствует.

После подключения volume файл `/data/counter.txt` хранится в volume, отдельно
от записываемого слоя контейнера. Остановка или удаление контейнера не удаляет
этот именованный volume. Новый контейнер с тем же volume читает прежний файл.

### 4.7. Обработка read-only

Для запрета записи используется:

```text
-v ipr-lab2-data-20261121:/data:ro
```

При попытке `write_text()` Linux отклоняет запись и Python получает `OSError`.
Обработчик сохраняет прежнее значение счётчика и добавляет сообщение:

```python
except OSError as error:
    response = result(count)
    response["error"] = f"Не удалось записать счётчик: {error}"
    return response, 500
```

Проверка запрета выполняется реальной попыткой записи. `/counter` не вызывает
функций записи, поэтому продолжает работать при read-only монтировании.

### 4.8. Порт и адрес 0.0.0.0

Flask запускается с `host="0.0.0.0"`. Это означает прослушивание всех сетевых
интерфейсов внутри контейнера. При `127.0.0.1` приложение слушало бы только
внутренний loopback контейнера и было бы недоступно через обычный проброс порта.

В проверке использован параметр `-p 127.0.0.1:18080:5000`:
порт 18080 на компьютере направляется на порт 5000 контейнера.
Публикация привязана к `127.0.0.1` компьютера, поэтому проверка доступна локально.
В браузере используется `http://localhost:18080`, а не `0.0.0.0`.
Инструкция `EXPOSE 5000` описывает порт образа и сама по себе его не публикует.

## 5. Инструкция по запуску и воспроизведению

Требуются запущенный Docker Desktop в режиме Linux-контейнеров и PowerShell.
Установка Python на Windows для Docker-запуска не нужна: Python находится в образе.
Команды выполняются из папки `service`.

Ниже используются отдельные имена `demo`, чтобы не менять volume,
сохранённый после проверки для отчёта. При первом прогоне volume должен быть новым.
Повторная команда `docker volume create` с существующим именем не обнуляет данные.
Если это имя уже занято данными, выберите другое имя и замените его во всех командах.

### 5.1. Сборка и сценарий rw

```powershell
cd "C:\Users\misha\Desktop\ипр лаба 2\service"
docker build -t ipr-lab2:1.1 .
docker volume create ipr-lab2-demo-data
docker run -d --name ipr-lab2-demo --hostname ipr-lab2-demo -p 127.0.0.1:18080:5000 -v ipr-lab2-demo-data:/data ipr-lab2:1.1
curl.exe -i http://localhost:18080/counter
curl.exe -i http://localhost:18080/increment
curl.exe -i http://localhost:18080/increment
curl.exe -i http://localhost:18080/counter
docker exec ipr-lab2-demo cat /data/counter.txt
```

Для нового volume ответы содержат 0, 1, 2 и 2. В файле находится 2.
Если запрос выполнен раньше запуска Flask, его следует повторить после готовности сервера.

### 5.2. Сценарий volume

```powershell
docker stop ipr-lab2-demo
docker rm ipr-lab2-demo
docker run -d --name ipr-lab2-demo-new --hostname ipr-lab2-demo-new -p 127.0.0.1:18080:5000 -v ipr-lab2-demo-data:/data ipr-lab2:1.1
curl.exe -i http://localhost:18080/counter
curl.exe -i http://localhost:18080/increment
docker volume inspect ipr-lab2-demo-data
```

После удаления первого контейнера новый читает 2, затем записывает 3.
Именованный volume между запусками не удаляется.

### 5.3. Сценарий ro и завершение

```powershell
docker stop ipr-lab2-demo-new
docker rm ipr-lab2-demo-new
docker run -d --name ipr-lab2-demo-ro --hostname ipr-lab2-demo-ro -p 127.0.0.1:18080:5000 -v ipr-lab2-demo-data:/data:ro ipr-lab2:1.1
curl.exe -i http://localhost:18080/increment
curl.exe -i http://localhost:18080/counter
docker stop ipr-lab2-demo-ro
docker rm ipr-lab2-demo-ro
```

Увеличение возвращает HTTP 500 и объяснение запрета записи.
Чтение возвращает HTTP 200 и прежнее значение 3.
Параметр `-i` у curl показывает HTTP-заголовки вместе с JSON.
Контейнеры удаляются, volume остаётся для последующего запуска.

### 5.4. Локальный запуск без Docker

При наличии Python 3.10 или новее можно выполнить:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Настройки читаются из `.env`. Адрес сервиса — `http://localhost:5000/counter`,
путь к данным при запуске из папки проекта — `data/counter.txt`.
Этот дополнительный способ не используется для проверки сценариев Docker.

## 6. Фактический прогон

Ниже сохранён исходный прогон версии 1.0 от 21 ноября. Актуальная версия 1.1 повторно проверена 23 ноября; результаты находятся в разделе 10 и отдельном новом логе.

Проверка выполнена 21 ноября 2026 года. Использованы Docker Desktop 4.99.0,
Docker Engine 29.9.3 и Python 3.13.18 внутри образа.
Имена контейнеров и volume ниже относятся к реальному прогону.
Порт 18080 выбран для проверки отдельно от уже работающего сервиса на 8080.

| Проверка | Фактический результат |
|---|---|
| Начальное чтение | HTTP 200, count = 0; файл не создан |
| Два увеличения в rw | HTTP 200, count = 1 и 2 |
| Чтение и просмотр файла | count = 2, файл содержит 2 |
| Новый контейнер с тем же volume | HTTP 200, count = 2 |
| Увеличение в новом контейнере | HTTP 200, count = 3 |
| Запись в ro | HTTP 500, Read-only file system, count = 3 |
| Чтение после ошибки ro | HTTP 200, count = 3; файл содержит 3 |
| Загрузка .env | PORT = 5000, DATA_FILE = /app/data/counter.txt |
| Приоритет окружения | PORT = 5050, DATA_FILE = /data/custom.txt |
| Согласованность зависимостей | No broken requirements found. |

Физический путь volume на Linux-машине Docker:

```text
/var/lib/docker/volumes/ipr-lab2-data-20261121/_data
```

Полный путь к файлу счётчика на этой машине:

```text
/var/lib/docker/volumes/ipr-lab2-data-20261121/_data/counter.txt
```

В Docker Desktop Linux-машина работает внутри управляемой среды виртуализации.
Этот путь находится в её файловой системе и не является обычным каталогом `C:\`.
Основание для указанного расположения — поле `Mountpoint` в фактическом выводе
`docker volume inspect`, приведённом ниже.

Ниже включён полный лог. Даты в HTTP-заголовках приведены сервером в GMT,
время начала лога указано по Москве.

Начало: 2026-11-21 13:37:11 (Europe/Moscow).

Рабочий каталог: `C:\Users\misha\Desktop\ипр лаба 2\service`.

Команды выполнены в PowerShell. Вывод сохранён без подстановки ожидаемых значений. Перед HTTP-проверками выполнялось ожидание готовности через читающий адрес /counter.

### Окружение и сборка
```powershell
PS> docker version
Client:
 Version:           29.9.3
 API version:       1.56
 Go version:        go1.26.10
 Git commit:        5457199
 Built:             Tue Nov  3 21:46:10 2026
 OS/Arch:           windows/amd64
 Context:           desktop-linux

Server: Docker Desktop 4.99.0 (245822)
 Engine:
  Version:          29.9.3
  API version:      1.56 (minimum version 1.40)
  Go version:       go1.26.10
  Git commit:       70efc0e
  Built:            Tue Nov  3 21:41:42 2026
  OS/Arch:          linux/amd64
  Experimental:     false
 containerd:
  Version:          v2.4.2
  GitCommit:        b7a25261e029d68978bbf290df0a62fc819b3c51
 runc:
  Version:          1.5.2
  GitCommit:        v1.5.2-0-g29dd3dc2
 docker-init:
  Version:          0.19.0
  GitCommit:        de40ad0
```

```powershell
PS> docker build --progress=plain -t ipr-lab2:1.0 .
#0 building with "desktop-linux" instance using docker driver

#1 [internal] load build definition from Dockerfile
#1 transferring dockerfile: 270B 0.0s done
#1 DONE 0.0s

#2 [internal] load metadata for docker.io/library/python:3.13-alpine
#2 DONE 1.6s

#3 [internal] load .dockerignore
#3 transferring context: 69B 0.0s done
#3 DONE 0.0s

#4 [1/6] FROM docker.io/library/python:3.13-alpine@sha256:9ef1a599f863231c3d91e941389bfdc4a2d6070557243d54df1a4e57015b960e
#4 resolve docker.io/library/python:3.13-alpine@sha256:9ef1a599f863231c3d91e941389bfdc4a2d6070557243d54df1a4e57015b960e 0.0s done
#4 DONE 0.0s

#5 [internal] load build context
#5 transferring context: 65B done
#5 DONE 0.0s

#6 [2/6] WORKDIR /app
#6 CACHED

#7 [3/6] COPY requirements.txt .
#7 CACHED

#8 [4/6] RUN pip install --no-cache-dir -r requirements.txt
#8 CACHED

#9 [5/6] COPY main.py .
#9 CACHED

#10 [6/6] RUN mkdir -p /data
#10 CACHED

#11 exporting to image
#11 exporting layers done
#11 exporting manifest sha256:a866ded8c7ccc1b317b064f57a6ee0404699023d346d445fe8f4478de5e45a73
#11 exporting manifest sha256:a866ded8c7ccc1b317b064f57a6ee0404699023d346d445fe8f4478de5e45a73 done
#11 exporting config sha256:8917f3c4fce0848df73b81df4699648bfb21ae4eafa16e78361ba5cfe83fea2f done
#11 exporting attestation manifest sha256:1ff9ef6687d59bdf804e8b5cfde9424fd079107b1c8f06054118210083455337 0.0s done
#11 exporting manifest list sha256:3d8f58a5e7ac4d5121115ee6280f5b7162b5913450910beec17fa27873463575 0.0s done
#11 naming to docker.io/library/ipr-lab2:1.0 done
#11 unpacking to docker.io/library/ipr-lab2:1.0 done
#11 DONE 0.1s
```

```powershell
PS> docker run --rm ipr-lab2:1.0 python --version
Python 3.13.18
```

```powershell
PS> docker run --rm ipr-lab2:1.0 python -m pip check
No broken requirements found.
```

### Сценарий rw
```powershell
PS> docker volume create ipr-lab2-data-20261121
ipr-lab2-data-20261121
```

```powershell
PS> docker run -d --name ipr-lab2-rw-20261121 --hostname ipr-lab2-rw-20261121 -p 127.0.0.1:18080:5000 -v ipr-lab2-data-20261121:/data ipr-lab2:1.0
546f85923f7393e4b30e2008a03821d48663f043c4fc0015277c01b8a283d3b8
```

```powershell
PS> curl.exe --silent --show-error -i http://127.0.0.1:18080/counter
HTTP/1.0 200 OK
Server: Werkzeug/3.1.9 Python/3.13.18
Date: Sat, 21 Nov 2026 10:37:17 GMT
Content-Type: application/json
Content-Length: 74
Connection: close

{"container":"ipr-lab2-rw-20261121","count":0,"file":"/data/counter.txt"}
```

```powershell
PS> docker exec ipr-lab2-rw-20261121 sh -c 'if [ ! -e /data/counter.txt ]; then echo FILE_NOT_CREATED_BY_READ; else exit 1; fi'
FILE_NOT_CREATED_BY_READ
```

```powershell
PS> curl.exe --silent --show-error -i http://127.0.0.1:18080/increment
HTTP/1.0 200 OK
Server: Werkzeug/3.1.9 Python/3.13.18
Date: Sat, 21 Nov 2026 10:37:17 GMT
Content-Type: application/json
Content-Length: 74
Connection: close

{"container":"ipr-lab2-rw-20261121","count":1,"file":"/data/counter.txt"}
```

```powershell
PS> curl.exe --silent --show-error -i http://127.0.0.1:18080/increment
HTTP/1.0 200 OK
Server: Werkzeug/3.1.9 Python/3.13.18
Date: Sat, 21 Nov 2026 10:37:17 GMT
Content-Type: application/json
Content-Length: 74
Connection: close

{"container":"ipr-lab2-rw-20261121","count":2,"file":"/data/counter.txt"}
```

```powershell
PS> curl.exe --silent --show-error -i http://127.0.0.1:18080/counter
HTTP/1.0 200 OK
Server: Werkzeug/3.1.9 Python/3.13.18
Date: Sat, 21 Nov 2026 10:37:17 GMT
Content-Type: application/json
Content-Length: 74
Connection: close

{"container":"ipr-lab2-rw-20261121","count":2,"file":"/data/counter.txt"}
```

```powershell
PS> docker exec ipr-lab2-rw-20261121 cat /data/counter.txt
2
```

### Сценарий volume: удаление и новый контейнер
```powershell
PS> docker stop ipr-lab2-rw-20261121
ipr-lab2-rw-20261121
```

```powershell
PS> docker rm ipr-lab2-rw-20261121
ipr-lab2-rw-20261121
```

```powershell
PS> docker run -d --name ipr-lab2-volume-20261121 --hostname ipr-lab2-volume-20261121 -p 127.0.0.1:18080:5000 -v ipr-lab2-data-20261121:/data ipr-lab2:1.0
cd9959e3fd2ebb044fdc7a62d4264141c7d5cfc7917fdef8337f9a99d2b239ae
```

```powershell
PS> curl.exe --silent --show-error -i http://127.0.0.1:18080/counter
HTTP/1.0 200 OK
Server: Werkzeug/3.1.9 Python/3.13.18
Date: Sat, 21 Nov 2026 10:37:21 GMT
Content-Type: application/json
Content-Length: 78
Connection: close

{"container":"ipr-lab2-volume-20261121","count":2,"file":"/data/counter.txt"}
```

```powershell
PS> curl.exe --silent --show-error -i http://127.0.0.1:18080/increment
HTTP/1.0 200 OK
Server: Werkzeug/3.1.9 Python/3.13.18
Date: Sat, 21 Nov 2026 10:37:21 GMT
Content-Type: application/json
Content-Length: 78
Connection: close

{"container":"ipr-lab2-volume-20261121","count":3,"file":"/data/counter.txt"}
```

```powershell
PS> docker volume inspect ipr-lab2-data-20261121
[
    {
        "CreatedAt": "2026-11-21T10:37:16Z",
        "Driver": "local",
        "Labels": null,
        "Mountpoint": "/var/lib/docker/volumes/ipr-lab2-data-20261121/_data",
        "Name": "ipr-lab2-data-20261121",
        "Options": null,
        "Scope": "local"
    }
]
```

### Сценарий ro
```powershell
PS> docker stop ipr-lab2-volume-20261121
ipr-lab2-volume-20261121
```

```powershell
PS> docker rm ipr-lab2-volume-20261121
ipr-lab2-volume-20261121
```

```powershell
PS> docker run -d --name ipr-lab2-ro-20261121 --hostname ipr-lab2-ro-20261121 -p 127.0.0.1:18080:5000 -v ipr-lab2-data-20261121:/data:ro ipr-lab2:1.0
30d33f496c44b87883ea263dc8647d2059b23b849c4d581195baa6ffaa51cd97
```

```powershell
PS> curl.exe --silent --show-error -i http://127.0.0.1:18080/increment
HTTP/1.0 500 INTERNAL SERVER ERROR
Server: Werkzeug/3.1.9 Python/3.13.18
Date: Sat, 21 Nov 2026 10:37:26 GMT
Content-Type: application/json
Content-Length: 191
Connection: close

{"container":"ipr-lab2-ro-20261121","count":3,"error":"Не удалось записать счётчик: [Errno 30] Read-only file system: '/data/counter.txt'","file":"/data/counter.txt"}
```

```powershell
PS> curl.exe --silent --show-error -i http://127.0.0.1:18080/counter
HTTP/1.0 200 OK
Server: Werkzeug/3.1.9 Python/3.13.18
Date: Sat, 21 Nov 2026 10:37:26 GMT
Content-Type: application/json
Content-Length: 74
Connection: close

{"container":"ipr-lab2-ro-20261121","count":3,"file":"/data/counter.txt"}
```

```powershell
PS> docker exec ipr-lab2-ro-20261121 cat /data/counter.txt
3
```

```powershell
PS> docker stop ipr-lab2-ro-20261121
ipr-lab2-ro-20261121
```

```powershell
PS> docker rm ipr-lab2-ro-20261121
ipr-lab2-ro-20261121
```

### Проверка dotenv и приоритета переменных окружения
```powershell
PS> docker run --rm --mount 'type=bind,source=C:\Users\misha\Desktop\ипр лаба 2\service\.env,target=/app/.env,readonly' --entrypoint sh ipr-lab2:1.0 -c 'unset PORT DATA_FILE; python -c ''import main; print(main.port); print(main.data_file)'''
5000
/app/data/counter.txt
```

```powershell
PS> docker run --rm --mount 'type=bind,source=C:\Users\misha\Desktop\ипр лаба 2\service\.env,target=/app/.env,readonly' -e PORT=5050 -e DATA_FILE=/data/custom.txt --entrypoint sh ipr-lab2:1.0 -c 'python -c ''import main; print(main.port); print(main.data_file)'''
5050
/data/custom.txt
```

### Итог
Проверки прошли: rw, сохранение после удаления контейнера, ro с HTTP 500, чтение после ошибки, отсутствие записи при чтении, dotenv и приоритет переменных окружения. Проверочные контейнеры остановлены и удалены. Volume ipr-lab2-data-20261121 оставлен со значением 3. Пользовательский контейнер ipr-counter и его volume не изменялись.

## 7. Ответы на контрольные вопросы

### 7.1. Почему код приложения не может обойти запрет записи при read-only монтировании?

Режим read-only задаётся для монтирования файловой системы и проверяется
ядром Linux. Когда Python пытается открыть файл для записи, ядро отклоняет
операцию с ошибкой `Read-only file system` (`EROFS`). Обычные операции приложения,
включая изменение прав файла через `chmod`, не делают read-only монтирование
доступным для записи. Необходимо изменить способ подключения volume при запуске.

В нашем сервисе исключение `OSError` перехватывается, поэтому клиент получает
HTTP 500 и JSON. Следующий запрос на чтение успешно возвращает прежнее значение.

### 7.2. Почему без проброса порта сервис недоступен с хоста?

Контейнер работает в отдельном сетевом пространстве. Его порт 5000 не становится
автоматически портом Windows-компьютера. В используемой схеме Docker Desktop
параметр `-p 127.0.0.1:18080:5000` создаёт перенаправление с порта компьютера
на порт контейнера. Без него обращение к `localhost:18080` не попадёт в сервис.
Инструкция `EXPOSE` в Dockerfile не заменяет публикацию порта.

### 7.3. Чем удаление контейнера отличается от удаления образа?

Образ содержит подготовленные слои окружения и приложения. Контейнер является
экземпляром образа со своим состоянием запуска и записываемым слоем.

`docker rm` удаляет контейнер и его записываемый слой. Образ остаётся:
из него можно создать новый контейнер. Использованный именованный volume
также остаётся, если его не удалить отдельно.

`docker image rm` удаляет образ или его тег. Это не является командой удаления
volume. Если образ нужен существующему контейнеру, Docker может отказать
в его удалении без дополнительных действий. Для удаления именованного volume
используется отдельная команда `docker volume rm`.

### 7.4. Почему используется 0.0.0.0?

`0.0.0.0` заставляет Flask слушать все IPv4-интерфейсы внутри контейнера.
Это позволяет принять запрос, который Docker направил через его сетевой интерфейс.
`127.0.0.1` внутри контейнера относится только к loopback этого контейнера.
В браузере используется адрес компьютера и опубликованный порт, например
`http://localhost:18080/counter`.

### 7.5. Чем volume отличается от bind mount?

Именованный volume создаётся и размещается Docker, а приложение получает
его содержимое в точке монтирования. Bind mount подключает конкретный путь
с компьютера пользователя. В обязательных сценариях работы со счётчиком
использован именованный Docker volume. Bind mount применён только для отдельной
проверки чтения `.env` без включения файла в образ.

## 8. Вывод

Разработан и упакован в Docker HTTP-сервис на Python. Реализованы чтение
и увеличение счётчика в файле, JSON-ответы с метаданными, настройки через
переменные окружения и dotenv, обработка ошибок файловой системы.

Фактический прогон подтвердил увеличение счётчика при записи, сохранение
данных после удаления контейнера и отказ записи при read-only монтировании.
После ошибки сервис продолжил обслуживать запросы на чтение. Получены
расположение volume и фактический вывод всех команд проверки.

## 9. Материалы

- [Задание преподавателя](https://gitlab.mai.ru/RAVarygin/idp-lab-2).
- [Исходный код сервиса](main.py).
- [Dockerfile](Dockerfile).
- [Инструкция](README.md).
- [Отдельный файл фактического лога](logs/run-2026-11-21.md).

## 10. Исправление браузерного зависания 23 ноября 2026 года

При обращении из браузера старая версия могла перестать отвечать, хотя
контейнер оставался запущенным. Причина воспроизведена в отдельном контейнере:
при `threaded=False` пустое предварительное TCP-соединение занимало единственный
поток сервера. Следующий HTTP-запрос ожидал ответа до тайм-аута.
Такое поведение однопоточного HTTP-сервера описано в
[документации Python](https://docs.python.org/3/library/http.server.html#http.server.ThreadingHTTPServer).

Результат теста старой версии:

```text
REPRODUCED: idle browser connection blocks the old single-threaded server
TimeoutError: timed out
```

В версии `ipr-lab2:1.1` включено `threaded=True` и добавлена `threading.Lock`
для защиты файлового счётчика. Новых сторонних библиотек не потребовалось.

Результат того же теста исправленной версии:

```text
PASS: /counter responds while an idle browser connection stays open
PASS: 40 concurrent increments produce exactly 1..40 with no lost updates
```

Проверка запускает отдельный сервер и использует временный файл, не затрагивая
данные рабочего контейнера. Копия выполненного теста сохранена в
[tests/browser_regression.py](tests/browser_regression.py). В полном логе
его путь указан в служебной папке, из которой он выполнялся; код копии идентичен.

После исправления заново выполнены все сценарии:

| Проверка версии 1.1 | Результат |
|---|---|
| Чтение нового счётчика | HTTP 200, 0; файл не создаётся |
| Два увеличения rw | HTTP 200, 1 и 2 |
| Пересоздание контейнера с тем же volume | HTTP 200, сохранено 2 |
| Увеличение в новом контейнере | HTTP 200, 3 |
| Увеличение при ro | HTTP 500, прежнее значение 3 |
| Чтение после отказа записи | HTTP 200, 3 |
| Пустое соединение браузера | Другие запросы продолжают обслуживаться |
| 40 параллельных увеличений | Получены все значения от 1 до 40 |
| Dotenv и приоритет окружения | Проверки прошли |

[Полный фактический лог новой сборки и повторного прогона](logs/browser-fix-2026-11-23.md).
Volume этой проверки — `ipr-lab2-data-20261123`; счётчик в нём равен 3.
Проверочные контейнеры после прогона удалены.

Рабочий контейнер `ipr-counter` на порту 8080 заменён версией 1.1 с тем же
volume `ipr-counter-data`. До и после замены значение счётчика равно 1.
Проверка `http://localhost:8080/counter` после замены вернула:

```text
HTTP/1.1 200 OK
{"container":"ipr-counter","count":1,"file":"/data/counter.txt"}
```