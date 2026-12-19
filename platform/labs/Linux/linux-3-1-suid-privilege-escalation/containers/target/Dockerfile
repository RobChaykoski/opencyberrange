FROM ubuntu:22.04@sha256:b000e69a50ff940390233025e7a337fb8469b509e2334fa4d018ac30f3e18cdb

ENV DEBIAN_FRONTEND=noninteractive
ENV TZ=UTC

RUN apt-get update && apt-get install -y --no-install-recommends \
    openssh-server \
    findutils \
    sudo \
    vim \
    nano \
    curl \
    net-tools \
    procps \
    cron \
    gcc \
    make \
    && rm -rf /var/lib/apt/lists/*

# ── Developer user (student SSH access) ──────────────────────────────
RUN useradd -m -s /bin/bash developer && \
    echo 'developer:M3r1d1an_D3v#' | chpasswd

# ── SSH setup ────────────────────────────────────────────────────────
RUN mkdir -p /run/sshd

# ── Realistic development environment ───────────────────────────────
# Fake project files to make it look like a real build server
RUN mkdir -p /opt/trailline/projects/analytics-engine/src && \
    echo '#!/bin/bash\n# Build script for Trailline Analytics Engine v4.2\necho "Building..."' \
        > /opt/trailline/projects/analytics-engine/build.sh && \
    echo 'DB_HOST=prod-db.trailline.local\nDB_PORT=5432\nAPP_ENV=staging' \
        > /opt/trailline/projects/analytics-engine/.env && \
    echo 'package main\n\nimport "fmt"\n\nfunc main() {\n\tfmt.Println("Trailline Analytics Engine")\n}' \
        > /opt/trailline/projects/analytics-engine/src/main.go && \
    chown -R developer:developer /opt/trailline/projects

# Developer notes (flavor text)
RUN echo 'Trailline Build Server (trailline-build01)\n\
Last patched: 2024-08-22\n\
Contact: riley.park@trailline-data.com\n\
Note: Development tools installed per ticket IT-2847' > /etc/motd

# ── SUID misconfiguration (the vulnerability) ───────────────────────
# "find" with SUID bit. installed per developer request, never audited
RUN chmod u+s /usr/bin/find

# Create a decoy SUID binary that looks interesting but isn't exploitable
RUN echo '#!/bin/bash\necho "Trailline System Status"\necho "Uptime: $(uptime -p)"\necho "Disk: $(df -h / | tail -1)"' \
        > /usr/local/bin/statuscheck && \
    chmod 4755 /usr/local/bin/statuscheck

# ── Flag ─────────────────────────────────────────────────────────────
RUN echo 'OCR{su1d_pr1v3sc_r00t3d}' > /root/flag.txt && \
    chmod 600 /root/flag.txt

# ── Additional realism ──────────────────────────────────────────────
# Some red herrings for enumeration practice
RUN echo 'developer ALL=(ALL) NOPASSWD: /usr/local/bin/statuscheck' >> /etc/sudoers && \
    echo '#!/bin/bash\n# Nightly backup - runs as root via cron\ntar czf /tmp/backup.tar.gz /opt/trailline/projects/ 2>/dev/null' \
        > /opt/trailline/backup.sh && \
    chmod 755 /opt/trailline/backup.sh && \
    echo '0 2 * * * root /opt/trailline/backup.sh' > /etc/cron.d/trailline-backup

COPY start.sh /start.sh
RUN chmod +x /start.sh


CMD ["/start.sh"]
