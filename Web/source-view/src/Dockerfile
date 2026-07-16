FROM python:3.13-alpine

WORKDIR /app

COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

COPY run.sh /app/run.sh
COPY app.py /app/app.py
COPY files /app/files

EXPOSE 5000

CMD ["/bin/sh", "/app/run.sh"]
