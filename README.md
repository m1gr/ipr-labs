# ИПР. Лабораторная работа № 2 — Docker

**Виноградов Михаил Романович, М8О-103БВ-26.**

Решение: HTTP-сервис со счётчиком на Python и Flask, Dockerfile,
настройки через dotenv, отчёт и фактические результаты проверки.

- [Полный отчёт](REPORT.md) — описание решения, команды, лог и ответы на вопросы.
- [Фактический лог от 21 ноября 2026 года](logs/run-2026-11-21.md).
- [Код приложения](main.py) — вся логика в одном файле.

## Что делает сервис

| Адрес | Действие |
|---|---|
| `GET /counter` | Читает счётчик без изменения файла |
| `GET /increment` | Увеличивает счётчик на 1 и сохраняет его |

Ответ — JSON с полями `count`, `container` и `file`.
При запрете записи возвращается HTTP 500 и поле `error`.
Если файла пока нет, чтение возвращает 0 и не создаёт файл.

## Запуск через Docker

Открой PowerShell в папке этого проекта. Docker Desktop должен быть запущен
в режиме Linux-контейнеров. Python отдельно на Windows устанавливать не требуется.

```powershell
docker build -t ipr-lab2:1.0 .
docker volume create ipr-lab2-demo-data
docker run -d --name ipr-lab2-demo --hostname ipr-lab2-demo -p 127.0.0.1:18080:5000 -v ipr-lab2-demo-data:/data ipr-lab2:1.0
```

Проверь сервис:

```powershell
curl.exe -i http://localhost:18080/counter
curl.exe -i http://localhost:18080/increment
curl.exe -i http://localhost:18080/increment
curl.exe -i http://localhost:18080/counter
docker exec ipr-lab2-demo cat /data/counter.txt
```

Для нового volume значения будут 0, 1, 2, 2, а в файле — 2.
После запуска нужно дождаться готовности Flask; если первый запрос опередил
запуск сервера, повтори его через секунду.

Можно открыть в браузере `http://localhost:18080/increment` и
`http://localhost:18080/counter`. Каждый запрос к `/increment` изменяет счётчик.
Порт 18080 выбран отдельно от ранее запущенного контейнера на 8080.

При повторной демонстрации используй новое имя volume, если нужен счётчик с нуля.
`docker volume create` с существующим именем сохраняет прежние данные.
Если имена контейнеров уже заняты, сначала проверь `docker ps -a` и используй
другие имена либо останови и удали только свои демонстрационные контейнеры.

## Сохранение после удаления контейнера

```powershell
docker stop ipr-lab2-demo
docker rm ipr-lab2-demo
docker run -d --name ipr-lab2-demo-new --hostname ipr-lab2-demo-new -p 127.0.0.1:18080:5000 -v ipr-lab2-demo-data:/data ipr-lab2:1.0
curl.exe -i http://localhost:18080/counter
curl.exe -i http://localhost:18080/increment
docker volume inspect ipr-lab2-demo-data
```

Если до удаления было 2, чтение вернёт 2, а увеличение — 3.
В поле `Mountpoint` находится путь volume внутри Linux-машины Docker Desktop.

## Режим только для чтения

```powershell
docker stop ipr-lab2-demo-new
docker rm ipr-lab2-demo-new
docker run -d --name ipr-lab2-demo-ro --hostname ipr-lab2-demo-ro -p 127.0.0.1:18080:5000 -v ipr-lab2-demo-data:/data:ro ipr-lab2:1.0
curl.exe -i http://localhost:18080/increment
curl.exe -i http://localhost:18080/counter
docker stop ipr-lab2-demo-ro
docker rm ipr-lab2-demo-ro
```

Увеличение вернёт HTTP 500 с ошибкой `Read-only file system`.
Чтение вернёт HTTP 200 и прежнее значение. Volume после удаления контейнера остаётся.

## Настройки

В Dockerfile заданы `PORT=5000` и `DATA_FILE=/data/counter.txt`.
При необходимости они переопределяются параметрами `docker run -e`.
Например, при `-e PORT=5050` внутренний порт в `-p` тоже нужно заменить на 5050.

Программа поддерживает `.env` рядом с `main.py`. Для запуска без Docker
этот файл задаёт порт 5000 и путь `data/counter.txt`.
Уже установленные переменные окружения имеют приоритет над `.env`.
В Docker-образ `.env` не копируется.

При наличии Python 3.10 или новее локальный запуск:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Адрес — `http://localhost:5000/counter`. Для остановки нажми Ctrl+C.

## Состояние решения

21 ноября 2026 года успешно выполнены `rw`, `volume`, `ro`, проверка dotenv
и приоритета переменных окружения. Их вывод включён в отчёт и отдельный лог.
После проверки контейнеры с именами `ipr-lab2-...-20261121` удалены,
volume `ipr-lab2-data-20261121` сохранён со значением 3.

Текущая папка содержит локальный Git-репозиторий решения. Соседняя папка
`idp-lab-2` содержит материалы преподавателя. Для передачи решения нужны
файлы этой папки, включая `REPORT.md` и `logs/`.
