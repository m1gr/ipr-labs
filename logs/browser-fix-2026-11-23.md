# Фактический лог лабораторной № 2

Начало: 2026-11-23 23:21:19 (Europe/Moscow).

Рабочий каталог: `C:\Users\misha\Desktop\ипр лаба 2\service`.

Команды выполнены в PowerShell. Вывод сохранён без подстановки ожидаемых значений. Перед HTTP-проверками выполнялось ожидание готовности через читающий адрес /counter.

## Окружение и сборка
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
PS> docker build --progress=plain -t ipr-lab2:1.1 .
#0 building with "desktop-linux" instance using docker driver

#1 [internal] load build definition from Dockerfile
#1 transferring dockerfile: 270B done
#1 DONE 0.0s

#2 [internal] load metadata for docker.io/library/python:3.13-alpine
#2 ...

#3 [auth] library/python:pull token for registry-1.docker.io
#3 DONE 0.0s

#2 [internal] load metadata for docker.io/library/python:3.13-alpine
#2 DONE 1.2s

#4 [internal] load .dockerignore
#4 transferring context: 69B done
#4 DONE 0.0s

#5 [1/6] FROM docker.io/library/python:3.13-alpine@sha256:9ef1a599f863231c3d91e941389bfdc4a2d6070557243d54df1a4e57015b960e
#5 resolve docker.io/library/python:3.13-alpine@sha256:9ef1a599f863231c3d91e941389bfdc4a2d6070557243d54df1a4e57015b960e 0.0s done
#5 DONE 0.0s

#6 [internal] load build context
#6 transferring context: 2.02kB done
#6 DONE 0.0s

#7 [2/6] WORKDIR /app
#7 CACHED

#8 [3/6] COPY requirements.txt .
#8 DONE 0.0s

#9 [4/6] RUN pip install --no-cache-dir -r requirements.txt
#9 2.363 Collecting Flask==3.1.3 (from -r requirements.txt (line 1))
#9 2.558   Downloading flask-3.1.3-py3-none-any.whl.metadata (3.2 kB)
#9 2.660 Collecting python-dotenv==1.2.4 (from -r requirements.txt (line 2))
#9 2.722   Downloading python_dotenv-1.2.4-py3-none-any.whl.metadata (29 kB)
#9 2.854 Collecting blinker==1.9.0 (from -r requirements.txt (line 3))
#9 2.920   Downloading blinker-1.9.0-py3-none-any.whl.metadata (1.6 kB)
#9 3.019 Collecting click==8.5.1 (from -r requirements.txt (line 4))
#9 3.081   Downloading click-8.5.1-py3-none-any.whl.metadata (2.6 kB)
#9 3.149 Collecting itsdangerous==2.2.0 (from -r requirements.txt (line 5))
#9 3.212   Downloading itsdangerous-2.2.0-py3-none-any.whl.metadata (1.9 kB)
#9 3.299 Collecting Jinja2==3.1.6 (from -r requirements.txt (line 6))
#9 3.361   Downloading jinja2-3.1.6-py3-none-any.whl.metadata (2.9 kB)
#9 3.634 Collecting MarkupSafe==3.0.4 (from -r requirements.txt (line 7))
#9 3.701   Downloading markupsafe-3.0.4-cp313-cp313-musllinux_1_2_x86_64.whl.metadata (2.7 kB)
#9 3.800 Collecting Werkzeug==3.1.9 (from -r requirements.txt (line 8))
#9 3.863   Downloading werkzeug-3.1.9-py3-none-any.whl.metadata (4.1 kB)
#9 3.951 Downloading flask-3.1.3-py3-none-any.whl (103 kB)
#9 4.124 Downloading python_dotenv-1.2.4-py3-none-any.whl (23 kB)
#9 4.409 Downloading blinker-1.9.0-py3-none-any.whl (8.5 kB)
#9 4.487 Downloading click-8.5.1-py3-none-any.whl (126 kB)
#9 4.692 Downloading itsdangerous-2.2.0-py3-none-any.whl (16 kB)
#9 4.755 Downloading jinja2-3.1.6-py3-none-any.whl (134 kB)
#9 4.945 Downloading markupsafe-3.0.4-cp313-cp313-musllinux_1_2_x86_64.whl (23 kB)
#9 5.038 Downloading werkzeug-3.1.9-py3-none-any.whl (228 kB)
#9 5.294 Installing collected packages: python-dotenv, MarkupSafe, itsdangerous, click, blinker, Werkzeug, Jinja2, Flask
#9 5.740 
#9 5.741 Successfully installed Flask-3.1.3 Jinja2-3.1.6 MarkupSafe-3.0.4 Werkzeug-3.1.9 blinker-1.9.0 click-8.5.1 itsdangerous-2.2.0 python-dotenv-1.2.4
#9 5.741 WARNING: Running pip as the 'root' user can result in broken permissions and conflicting behaviour with the system package manager, possibly rendering your system unusable. It is recommended to use a virtual environment instead: https://pip.pypa.io/warnings/venv. Use the --root-user-action option if you know what you are doing and want to suppress this warning.
#9 5.742 
#9 5.742 [notice] A new release of pip is available: 26.2.2 -> 26.3
#9 5.742 [notice] To update, run: pip install --upgrade pip
#9 DONE 5.8s

#10 [5/6] COPY main.py .
#10 DONE 0.0s

#11 [6/6] RUN mkdir -p /data
#11 DONE 0.2s

#12 exporting to image
#12 exporting layers
#12 exporting layers 0.5s done
#12 exporting manifest sha256:1422a2a8ab7c9d8b31b5a3f7a39a651c4c116052c0e165ede53b494baf4ff49f done
#12 exporting config sha256:8e6beb0d136a8dc1a19074da4b6937dc629bae7b41504c9d8f7c05917f9918d6 done
#12 exporting attestation manifest sha256:959a3d91083494e9768af5b7a548c94acadd4c4ad59740a421ef1442a6b7c6bb done
#12 exporting manifest list sha256:5d7f1004b74b3b722bb6a7e31708c932af80129666449727df950c73aee0e06f done
#12 naming to docker.io/library/ipr-lab2:1.1 done
#12 unpacking to docker.io/library/ipr-lab2:1.1
#12 unpacking to docker.io/library/ipr-lab2:1.1 0.2s done
#12 DONE 0.7s
```

```powershell
PS> docker run --rm ipr-lab2:1.1 python --version
Python 3.13.18
```

```powershell
PS> docker run --rm ipr-lab2:1.1 python -m pip check
No broken requirements found.
```

## Регрессия: предварительное соединение браузера и параллельные запросы
```powershell
PS> docker run --rm --mount 'type=bind,source=C:\Users\misha\Documents\ChatGPT\ИПР\.lab2-finalize\browser-regression.py,target=/checks/browser-regression.py,readonly' ipr-lab2:1.1 python /checks/browser-regression.py
PASS: /counter responds while an idle browser connection stays open
PASS: 40 concurrent increments produce exactly 1..40 with no lost updates
```

## Сценарий rw
```powershell
PS> docker volume create ipr-lab2-data-20261123
ipr-lab2-data-20261123
```

```powershell
PS> docker run -d --name ipr-lab2-rw-20261123 --hostname ipr-lab2-rw-20261123 -p 127.0.0.1:18080:5000 -v ipr-lab2-data-20261123:/data ipr-lab2:1.1
29e7116b39c2f58a38c3c88973a97d5085fbe358b4b2fd01c02d6337a0964ed5
```

```powershell
PS> curl.exe --silent --show-error -i http://127.0.0.1:18080/counter
HTTP/1.1 200 OK
Server: Werkzeug/3.1.9 Python/3.13.18
Date: Mon, 23 Nov 2026 20:21:31 GMT
Content-Type: application/json
Content-Length: 74
Connection: close

{"container":"ipr-lab2-rw-20261123","count":0,"file":"/data/counter.txt"}
```

```powershell
PS> docker exec ipr-lab2-rw-20261123 sh -c 'if [ ! -e /data/counter.txt ]; then echo FILE_NOT_CREATED_BY_READ; else exit 1; fi'
FILE_NOT_CREATED_BY_READ
```

```powershell
PS> curl.exe --silent --show-error -i http://127.0.0.1:18080/increment
HTTP/1.1 200 OK
Server: Werkzeug/3.1.9 Python/3.13.18
Date: Mon, 23 Nov 2026 20:21:31 GMT
Content-Type: application/json
Content-Length: 74
Connection: close

{"container":"ipr-lab2-rw-20261123","count":1,"file":"/data/counter.txt"}
```

```powershell
PS> curl.exe --silent --show-error -i http://127.0.0.1:18080/increment
HTTP/1.1 200 OK
Server: Werkzeug/3.1.9 Python/3.13.18
Date: Mon, 23 Nov 2026 20:21:31 GMT
Content-Type: application/json
Content-Length: 74
Connection: close

{"container":"ipr-lab2-rw-20261123","count":2,"file":"/data/counter.txt"}
```

```powershell
PS> curl.exe --silent --show-error -i http://127.0.0.1:18080/counter
HTTP/1.1 200 OK
Server: Werkzeug/3.1.9 Python/3.13.18
Date: Mon, 23 Nov 2026 20:21:31 GMT
Content-Type: application/json
Content-Length: 74
Connection: close

{"container":"ipr-lab2-rw-20261123","count":2,"file":"/data/counter.txt"}
```

```powershell
PS> docker exec ipr-lab2-rw-20261123 cat /data/counter.txt
2
```

## Сценарий volume: удаление и новый контейнер
```powershell
PS> docker stop ipr-lab2-rw-20261123
ipr-lab2-rw-20261123
```

```powershell
PS> docker rm ipr-lab2-rw-20261123
ipr-lab2-rw-20261123
```

```powershell
PS> docker run -d --name ipr-lab2-volume-20261123 --hostname ipr-lab2-volume-20261123 -p 127.0.0.1:18080:5000 -v ipr-lab2-data-20261123:/data ipr-lab2:1.1
f5f34210fcc8243cc08399f430cfa5dbaffa2c4bc4e0bb312dad4b8b0e49275e
```

```powershell
PS> curl.exe --silent --show-error -i http://127.0.0.1:18080/counter
HTTP/1.1 200 OK
Server: Werkzeug/3.1.9 Python/3.13.18
Date: Mon, 23 Nov 2026 20:21:35 GMT
Content-Type: application/json
Content-Length: 78
Connection: close

{"container":"ipr-lab2-volume-20261123","count":2,"file":"/data/counter.txt"}
```

```powershell
PS> curl.exe --silent --show-error -i http://127.0.0.1:18080/increment
HTTP/1.1 200 OK
Server: Werkzeug/3.1.9 Python/3.13.18
Date: Mon, 23 Nov 2026 20:21:35 GMT
Content-Type: application/json
Content-Length: 78
Connection: close

{"container":"ipr-lab2-volume-20261123","count":3,"file":"/data/counter.txt"}
```

```powershell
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

## Сценарий ro
```powershell
PS> docker stop ipr-lab2-volume-20261123
ipr-lab2-volume-20261123
```

```powershell
PS> docker rm ipr-lab2-volume-20261123
ipr-lab2-volume-20261123
```

```powershell
PS> docker run -d --name ipr-lab2-ro-20261123 --hostname ipr-lab2-ro-20261123 -p 127.0.0.1:18080:5000 -v ipr-lab2-data-20261123:/data:ro ipr-lab2:1.1
c02c5aeb378d2813f7b5bcb5b2db77e2732c72e88e48393b17c3840ee98a5798
```

```powershell
PS> curl.exe --silent --show-error -i http://127.0.0.1:18080/increment
HTTP/1.1 500 INTERNAL SERVER ERROR
Server: Werkzeug/3.1.9 Python/3.13.18
Date: Mon, 23 Nov 2026 20:21:40 GMT
Content-Type: application/json
Content-Length: 191
Connection: close

{"container":"ipr-lab2-ro-20261123","count":3,"error":"Не удалось записать счётчик: [Errno 30] Read-only file system: '/data/counter.txt'","file":"/data/counter.txt"}
```

```powershell
PS> curl.exe --silent --show-error -i http://127.0.0.1:18080/counter
HTTP/1.1 200 OK
Server: Werkzeug/3.1.9 Python/3.13.18
Date: Mon, 23 Nov 2026 20:21:40 GMT
Content-Type: application/json
Content-Length: 74
Connection: close

{"container":"ipr-lab2-ro-20261123","count":3,"file":"/data/counter.txt"}
```

```powershell
PS> docker exec ipr-lab2-ro-20261123 cat /data/counter.txt
3
```

```powershell
PS> docker stop ipr-lab2-ro-20261123
ipr-lab2-ro-20261123
```

```powershell
PS> docker rm ipr-lab2-ro-20261123
ipr-lab2-ro-20261123
```

## Проверка dotenv и приоритета переменных окружения
```powershell
PS> docker run --rm --mount 'type=bind,source=C:\Users\misha\Desktop\ипр лаба 2\service\.env,target=/app/.env,readonly' --entrypoint sh ipr-lab2:1.1 -c 'unset PORT DATA_FILE; python -c ''import main; print(main.port); print(main.data_file)'''
5000
/app/data/counter.txt
```

```powershell
PS> docker run --rm --mount 'type=bind,source=C:\Users\misha\Desktop\ипр лаба 2\service\.env,target=/app/.env,readonly' -e PORT=5050 -e DATA_FILE=/data/custom.txt --entrypoint sh ipr-lab2:1.1 -c 'python -c ''import main; print(main.port); print(main.data_file)'''
5050
/data/custom.txt
```

## Итог
Проверки прошли: rw, сохранение после удаления контейнера, ro с HTTP 500, чтение после ошибки, отсутствие записи при чтении, dotenv и приоритет переменных окружения. Проверочные контейнеры остановлены и удалены. Volume ipr-lab2-data-20261123 оставлен со значением 3. Пользовательский контейнер ipr-counter и его volume не изменялись.
