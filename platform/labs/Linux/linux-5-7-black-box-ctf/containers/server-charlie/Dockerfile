FROM ubuntu:22.04@sha256:b000e69a50ff940390233025e7a337fb8469b509e2334fa4d018ac30f3e18cdb

ENV DEBIAN_FRONTEND=noninteractive
ENV TZ=UTC

RUN apt-get update && apt-get install -y \
    openssh-server \
    findutils \
    && rm -rf /var/lib/apt/lists/* \
    && mkdir -p /run/sshd

# Create operator user
RUN useradd -m -s /bin/bash -g operator operator && \
    echo "operator:T1t4n_0ps_2024#" | chpasswd

# Operator readme
RUN echo "Standard operator account for Trailline infrastructure monitoring" > /home/operator/readme.txt && \
    chown operator:operator /home/operator/readme.txt

# Root flag (token 3)
RUN echo "b0x" > /root/flag.txt && \
    chmod 600 /root/flag.txt

# Credentials for server-delta (accessible after privesc)
RUN mkdir -p /opt/trailline && \
    echo "=== Trailline. Service Credentials ===" > /opt/trailline/credentials.txt && \
    echo "" >> /opt/trailline/credentials.txt && \
    echo "Delta Workstation (Forensics Analyst):" >> /opt/trailline/credentials.txt && \
    echo "  Host: server-delta" >> /opt/trailline/credentials.txt && \
    echo "  User: analyst" >> /opt/trailline/credentials.txt && \
    echo "  Pass: T1t4n_4n4lyst#" >> /opt/trailline/credentials.txt && \
    echo "" >> /opt/trailline/credentials.txt && \
    echo "Note: Evidence analysis workstation. restricted access" >> /opt/trailline/credentials.txt && \
    chmod 600 /opt/trailline/credentials.txt

# Set SUID on find
RUN chmod u+s /usr/bin/find

# SSH config
RUN sed -i 's/#PermitRootLogin.*/PermitRootLogin no/' /etc/ssh/sshd_config && \
    sed -i 's/#PasswordAuthentication.*/PasswordAuthentication yes/' /etc/ssh/sshd_config && \
    echo "PasswordAuthentication yes" >> /etc/ssh/sshd_config


CMD ["/bin/bash", "-c", "ssh-keygen -A && /usr/sbin/sshd -D"]
