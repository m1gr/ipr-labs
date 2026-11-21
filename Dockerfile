FROM python:3.13-alpine

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY main.py .
RUN mkdir -p /data

ENV PORT=5000 DATA_FILE=/data/counter.txt
EXPOSE 5000

CMD ["python", "main.py"]
