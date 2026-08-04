FROM rust:1.80-slim-bookworm AS builder
WORKDIR /build
COPY Cargo.toml ./
COPY src ./src
RUN cargo build --release

FROM debian:bookworm-slim
RUN apt-get update \
    && apt-get install -y --no-install-recommends socat ca-certificates \
    && rm -rf /var/lib/apt/lists/* \
    && useradd -m -u 1001 -s /usr/sbin/nologin ctf
COPY --from=builder /build/target/release/rustyjail /app/rustyjail
COPY run.sh /app/run.sh
RUN chown -R root:root /app \
    && chmod 555 /app \
    && chmod 555 /app/rustyjail /app/run.sh
USER ctf
WORKDIR /app
EXPOSE 31337
CMD ["/app/run.sh"]
