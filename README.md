# ЛР3 по ИПР — Docker Compose

Nginx распределяет запросы между двумя копиями счётчика. Обе копии используют файл `data/counter.txt`.

## Запуск и проверка

Запустите Docker Desktop и откройте PowerShell в папке с `docker-compose.yaml`.

```powershell
if (-not (Test-Path .env)) {
    'PORT=5000', 'DATA_FILE=/data/counter.txt' | Set-Content -Encoding ascii .env
}
docker compose up --build -d --wait
docker compose ps
1..4 | ForEach-Object { curl.exe -fsS http://localhost/increment }
Get-Content .\data\counter.txt
curl.exe -sS --max-time 3 http://localhost:5000/counter
```

В ответах чередуются `backend-1` и `backend-2`. Последнее число видно в файле. Прямой запрос на порт `5000` даёт ошибку соединения.

```powershell
docker compose stop backend-1
curl.exe -fsS http://localhost/increment
docker compose down
```

После остановки первой копии отвечает `backend-2`. Команда `down` останавливает стек, счётчик остаётся в `data`.

[Короткий отчёт](REPORT.md) · [Лог проверки](logs/ПРОВЕРКА.txt)
