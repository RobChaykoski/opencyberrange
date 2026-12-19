FROM python:3.11-slim@sha256:61e01f72680f86a5279ad510818ab7b2ee9f049822589d4e34e33e044360356c

ENV DEBIAN_FRONTEND=noninteractive
ENV TZ=UTC

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    net-tools \
    && rm -rf /var/lib/apt/lists/*

# ── API application ─────────────────────────────────────────────────
RUN mkdir -p /opt/trailline/core-api

COPY api.py /opt/trailline/core-api/api.py
RUN chmod +x /opt/trailline/core-api/api.py

EXPOSE 8080
CMD ["python3", "/opt/trailline/core-api/api.py"]
