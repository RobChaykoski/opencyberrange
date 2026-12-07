#!/bin/sh
# Boot a throwaway Metasploitable 2 guest and inject this lab's flag.
#
# The qcow2 is read-only and QEMU uses -snapshot, so every lab session starts
# from the same clean image. The guest is placed behind QEMU user networking
# with restricted egress; only the forwarded service ports are reachable from
# the lab network.
set -eu

LAB_FLAG="${LAB_FLAG:-OCR_missing_lab_flag}"
LAB_PROFILE="${LAB_PROFILE:-root}"

SSH_OPTS="-o StrictHostKeyChecking=no \
-o UserKnownHostsFile=/dev/null \
-o HostKeyAlgorithms=+ssh-rsa \
-o PubkeyAcceptedAlgorithms=+ssh-rsa \
-o PreferredAuthentications=password \
-o PubkeyAuthentication=no \
-o ConnectTimeout=5"

echo "[target] starting Metasploitable 2 (profile=$LAB_PROFILE)"

if [ -r /dev/kvm ] && [ -w /dev/kvm ]; then
    echo "[target] KVM acceleration enabled"
    set -- -enable-kvm -cpu host -smp 1
else
    echo "[target] KVM unavailable; using TCG software emulation (slower)"
    set -- -accel tcg,thread=multi -cpu max -smp 2
fi

qemu-system-x86_64 \
    -name metasploitable2 \
    "$@" \
    -m 1024 \
    -drive file=/vm/metasploitable2.qcow2,format=qcow2,if=ide,snapshot=on \
    -netdev user,id=net0,restrict=on,hostfwd=tcp:127.0.0.1:2222-:22,hostfwd=tcp:127.0.0.1:2121-:21,hostfwd=tcp:127.0.0.1:8080-:80,hostfwd=tcp:127.0.0.1:1139-:139,hostfwd=tcp:127.0.0.1:1445-:445,hostfwd=tcp:127.0.0.1:13306-:3306,hostfwd=tcp:127.0.0.1:15432-:5432,hostfwd=tcp:127.0.0.1:16200-:6200,hostfwd=tcp:127.0.0.1:18180-:8180,hostfwd=tcp:127.0.0.1:11099-:1099 \
    -device e1000,netdev=net0 \
    -display none \
    -serial file:/tmp/console.log \
    -monitor unix:/tmp/monitor.sock,server,nowait &
QEMU_PID=$!

# QEMU's slirp host forwarding is reliable on loopback but not on a container
# interface in this QEMU version. socat exposes the guest ports on the lab
# network while QEMU keeps its forwards on 127.0.0.1.
SOCAT_PIDS=""
forward_port() {
    socat TCP-LISTEN:"$1",fork,reuseaddr TCP:127.0.0.1:"$2" &
    SOCAT_PIDS="$SOCAT_PIDS $!"
}
forward_port 22 2222
forward_port 21 2121
forward_port 80 8080
forward_port 139 1139
forward_port 445 1445
forward_port 3306 13306
forward_port 5432 15432
forward_port 6200 16200
forward_port 8180 18180
forward_port 1099 11099

cleanup() {
    for pid in $SOCAT_PIDS; do
        kill "$pid" 2>/dev/null || true
    done
    kill "$QEMU_PID" 2>/dev/null || true
    wait "$QEMU_PID" 2>/dev/null || true
}
trap cleanup TERM INT

ready=0
for _ in $(seq 1 300); do
    if sshpass -p msfadmin ssh $SSH_OPTS msfadmin@127.0.0.1 true 2>/dev/null; then
        ready=1
        break
    fi
    sleep 2
done

if [ "$ready" -ne 1 ]; then
    echo "[target] guest SSH did not become ready; leaving QEMU running for inspection" >&2
    wait "$QEMU_PID"
    exit 1
fi

printf '%s\n' "$LAB_FLAG" > /tmp/msf_flag

cat > /tmp/msf_setup.sh <<'EOF'
#!/bin/sh
set -eu
PROFILE="${1:-root}"
FLAG=$(cat /tmp/msf_flag)
umask 077

if [ "$PROFILE" = "mysql" ]; then
    # Remote clients (the learner's scanner and the tester) must be able to
    # finish the MySQL handshake. This guest otherwise reverse-resolves the
    # client and blocks a host after a handful of aborted connects, which a
    # port scan produces almost immediately.
    printf '\n[mysqld]\nskip-name-resolve\nmax_connect_errors=100000\n' >> /etc/mysql/my.cnf
    service mysql restart >/dev/null 2>&1 || /etc/init.d/mysql restart >/dev/null 2>&1 || true
    for _ in 1 2 3 4 5 6 7 8 9 10; do
        mysqladmin ping -u root >/dev/null 2>&1 && break
        sleep 1
    done
fi

case "$PROFILE" in
    web)
        # The flag is not at a guessable path. It sits under a directory that
        # robots.txt discloses, so the learner has to enumerate the web root
        # before it can be read. `curl http://target/flag.txt` no longer solves
        # the exercise.
        install -d -m 0755 /var/www/scan-evidence
        install -m 0644 /tmp/msf_flag /var/www/scan-evidence/evidence.txt
        cat > /var/www/robots.txt <<'ROBOTS'
User-agent: *
Disallow: /scan-evidence/
ROBOTS
        chmod 0644 /var/www/robots.txt
        ;;
    ssh)
        install -m 0644 -o msfadmin -g msfadmin /tmp/msf_flag /home/msfadmin/flag.txt
        ;;
    mysql)
        mysql -u root <<SQL
DROP DATABASE IF EXISTS msf_lab;
CREATE DATABASE msf_lab;
USE msf_lab;
CREATE TABLE flags (id INT PRIMARY KEY, flag VARCHAR(255));
INSERT INTO flags VALUES (1, '$FLAG');
SQL
        ;;
    pivot)
        install -d -m 0755 /root/pivot
        install -m 0644 /tmp/msf_flag /root/pivot/flag.txt
        pkill -f '/root/pivot/server.py' 2>/dev/null || true
        nohup python -c "import BaseHTTPServer,SimpleHTTPServer,os; os.chdir('/root/pivot'); BaseHTTPServer.HTTPServer(('127.0.0.1',9000),SimpleHTTPServer.SimpleHTTPRequestHandler).serve_forever()" >/tmp/pivot.log 2>&1 &
        ;;
    *)
        install -m 0600 /tmp/msf_flag /root/flag.txt
        ;;
esac

# Verify the flag landed where this profile promises. A profile that silently
# fails leaves a lab nobody can solve, so stop here and fail the container.
case "$PROFILE" in
    web)
        grep -qxF "$FLAG" /var/www/scan-evidence/evidence.txt
        grep -qxF "Disallow: /scan-evidence/" /var/www/robots.txt
        ;;
    ssh)
        grep -qxF "$FLAG" /home/msfadmin/flag.txt
        ;;
    mysql)
        found=$(mysql -u root -N -B -e 'SELECT flag FROM msf_lab.flags WHERE id=1')
        [ "$found" = "$FLAG" ]
        ;;
    pivot)
        served=""
        for _ in 1 2 3 4 5 6 7 8 9 10; do
            served=$(wget -qO- http://127.0.0.1:9000/flag.txt 2>/dev/null || true)
            [ "$served" = "$FLAG" ] && break
            sleep 1
        done
        [ "$served" = "$FLAG" ]
        ;;
    *)
        grep -qxF "$FLAG" /root/flag.txt
        ;;
esac

# The profile's service can come up after sshd. socat accepts a forwarded port
# as soon as QEMU starts, so a port probe from the lab network is not a
# readiness signal; this marker is. Wait for every fixed service the exercises
# use, plus the default web page, before declaring the lab ready. The guest's
# bash is built without /dev/tcp redirection, so the check uses nc.
i=0
ready=0
while [ "$i" -lt 240 ]; do
    ready=1
    for port in 21 22 80 139 445 1099 3306; do
        nc -z -w 2 127.0.0.1 "$port" >/dev/null 2>&1 || { ready=0; break; }
    done
    if [ "$ready" -eq 1 ]; then
        wget -qO- http://127.0.0.1/ >/dev/null 2>&1 || ready=0
    fi
    [ "$ready" -eq 1 ] && break
    i=$((i + 1))
    sleep 2
done
[ "$ready" -eq 1 ]
rm -f /tmp/msf_flag
EOF

sshpass -p msfadmin ssh $SSH_OPTS msfadmin@127.0.0.1 "cat > /tmp/msf_flag" < /tmp/msf_flag
sshpass -p msfadmin ssh $SSH_OPTS msfadmin@127.0.0.1 "cat > /tmp/msf_setup.sh" < /tmp/msf_setup.sh
if ! sshpass -p msfadmin ssh $SSH_OPTS msfadmin@127.0.0.1 \
    "echo msfadmin | sudo -S sh /tmp/msf_setup.sh '$LAB_PROFILE'" > /tmp/msf_setup.log 2>&1; then
    cat /tmp/msf_setup.log >&2
    echo "[target] flag injection failed for profile=$LAB_PROFILE; refusing to start a lab that cannot be solved" >&2
    cleanup
    exit 1
fi

echo "[target] flag injected and verified for profile=$LAB_PROFILE"
: > /tmp/ocr_target_ready
wait "$QEMU_PID"
