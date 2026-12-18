FROM debian:12-slim
RUN apt-get update && apt-get install -y --no-install-recommends curl ca-certificates \
    && rm -rf /var/lib/apt/lists/*
ARG RELEASE=RELEASE.2025-04-22T22-12-26Z
RUN cd /tmp \
    && curl -fLsS --retry 4 --retry-all-errors \
      "https://github.com/minio/minio/releases/download/${RELEASE}/minio.linux-amd64.${RELEASE}" \
      -o "minio.${RELEASE}" \
    && curl -fLsS --retry 4 --retry-all-errors \
      "https://github.com/minio/minio/releases/download/${RELEASE}/minio.linux-amd64.${RELEASE}.sha256sum" \
      -o checksum.txt \
    && sha256sum -c checksum.txt \
    && install -m 0755 "minio.${RELEASE}" /usr/local/bin/minio \
    && rm "minio.${RELEASE}" checksum.txt
LABEL org.opencontainers.image.source="https://github.com/minio/minio" \
      org.opencontainers.image.licenses="AGPL-3.0"
EXPOSE 9000 9001
ENTRYPOINT ["/usr/local/bin/minio"]
CMD ["server", "/data", "--console-address", ":9001"]
