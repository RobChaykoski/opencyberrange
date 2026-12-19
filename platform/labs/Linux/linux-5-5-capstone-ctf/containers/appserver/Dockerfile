FROM ubuntu:22.04@sha256:b000e69a50ff940390233025e7a337fb8469b509e2334fa4d018ac30f3e18cdb

ENV DEBIAN_FRONTEND=noninteractive
ENV TZ=UTC

RUN apt-get update && apt-get install -y --no-install-recommends \
    openssh-server python3 \
    && rm -rf /var/lib/apt/lists/*

RUN mkdir -p /run/sshd

# ── App user (pivot target) ──────────────────────────────────────────
RUN useradd -m -s /bin/bash appuser && \
    echo 'appuser:Z3n1th_App_2024#' | chpasswd

# ── SUID on python3 for privesc ──────────────────────────────────────
RUN chmod u+s /usr/bin/python3*

# ── Marker 2 (requires root) ────────────────────────────────────────
RUN printf 'pwn3d\n' > /root/marker.txt && chmod 600 /root/marker.txt

# ── Database credentials (found after privesc) ───────────────────────
RUN mkdir -p /opt/trailline && \
    printf 'DB_HOST=trailline-db\nDB_PORT=3306\nDB_NAME=trailline\nDB_USER=trailline_app\nDB_PASS=Z3n_DB_Pr0d#\n' > /opt/trailline/db.conf && \
    chmod 600 /opt/trailline/db.conf

CMD ["/usr/sbin/sshd", "-D"]
