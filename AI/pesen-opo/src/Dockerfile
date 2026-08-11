FROM python:3.13-alpine

WORKDIR /app

RUN apk add --no-cache ffmpeg gcc musl-dev linux-headers

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

RUN adduser -D -u 1001 appuser

COPY main.py .
COPY static/ ./static/

USER appuser

EXPOSE 5000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "5000"]
