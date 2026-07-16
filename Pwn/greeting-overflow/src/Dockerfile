FROM alpine:3.22

RUN apk add --no-cache build-base socat

WORKDIR /app

COPY main.c /app/main.c

RUN gcc -fno-stack-protector -no-pie -z execstack -o /app/greeting-overflow /app/main.c

EXPOSE 5000

CMD ["socat", "TCP-LISTEN:5000,reuseaddr,fork", "EXEC:/app/greeting-overflow,stderr"]
