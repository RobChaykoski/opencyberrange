FROM ubuntu:22.04@sha256:b000e69a50ff940390233025e7a337fb8469b509e2334fa4d018ac30f3e18cdb

ENV DEBIAN_FRONTEND=noninteractive
ENV TZ=UTC

RUN apt-get update && apt-get install -y --no-install-recommends \
    python3 \
    python3-pip \
    iputils-ping \
    default-mysql-client \
    openssh-client \
    sshpass \
    libcap2-bin \
    && rm -rf /var/lib/apt/lists/*

# Bind the unprivileged port without running the application as root. The
# capability survives image build, so Flask can listen on 80 as www-data.
RUN setcap 'cap_net_bind_service=+ep' /usr/bin/python3.10

# PyMySQL is MIT-licensed. Do not swap it for mysqlclient, which links the
# GPL-2.0 MySQL client library.
RUN pip3 install --no-cache-dir flask pymysql

# ── Application ──────────────────────────────────────────────────────
RUN mkdir -p /app
COPY app.py /app/app.py
# The repository checkout can carry restrictive modes; the app runs as
# www-data, so make the sources world-readable explicitly. `chmod +x` on a
# 660 file produces 771 (execute-only for others), which breaks the shell.
RUN chmod 0644 /app/app.py

COPY start.sh /start.sh
RUN chmod 0755 /start.sh

EXPOSE 80

USER www-data

CMD ["/start.sh"]
