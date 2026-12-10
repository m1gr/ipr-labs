# ЛР4 по ИПР — GitLab CI/CD

Счётчик из ЛР3. Запрос `/increment` увеличивает число, `/counter` читает его. Docker Compose поднимает две копии приложения за Nginx. Копии используют общий файл `data/counter.txt`.

## Тесты

Откройте эту папку в Linux или WSL и выполните команды.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

## Локальный запуск приложения

Откройте эту папку в PowerShell с запущенным Docker Desktop.

```powershell
if (-not (Test-Path .env)) {
    'PORT=5000', 'DATA_FILE=/data/counter.txt' | Set-Content -Encoding ascii .env
}
docker compose up --build -d --wait
curl.exe -fsS http://localhost/increment
curl.exe -fsS http://localhost/counter
docker compose down
```

## Пайплайн

`unit` и `integration` запускаются на стадии `test`. После них `build` собирает образ и сохраняет `counter.tar`. Джоба `check` получает архив и загружает образ командой `docker load`.

[Отчёт](REPORT.md)
