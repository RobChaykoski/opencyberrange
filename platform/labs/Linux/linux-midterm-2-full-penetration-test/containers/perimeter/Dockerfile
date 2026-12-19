FROM ubuntu:22.04@sha256:b000e69a50ff940390233025e7a337fb8469b509e2334fa4d018ac30f3e18cdb

ENV DEBIAN_FRONTEND=noninteractive
ENV TZ=UTC

RUN apt-get update && apt-get install -y --no-install-recommends \
    python3 python3-pip iputils-ping \
    && rm -rf /var/lib/apt/lists/*

RUN pip3 install --no-cache-dir flask

# ── Web application with command injection ───────────────────────────
RUN mkdir -p /var/www/trailline-app /opt/trailline/assessment

RUN printf 'APP_NAME=Trailline Platform\n\
APP_ENV=production\n\
API_VERSION=4.1.2\n\
\n\
CORE_SSH_HOST=trailline-core\n\
CORE_SSH_USER=deploy\n\
CORE_SSH_PASS=N3xus_D3pl0y#\n\
CORE_SSH_PORT=22\n\
\n\
DB_HOST=db.internal.trailline\n\
DB_NAME=trailline_prod\n' > /var/www/trailline-app/.env

# Marker 1
RUN printf 'br34ch\n' > /opt/trailline/assessment/marker1.txt

COPY app.py /var/www/trailline-app/app.py

WORKDIR /var/www/trailline-app
EXPOSE 80
CMD ["python3", "app.py"]
