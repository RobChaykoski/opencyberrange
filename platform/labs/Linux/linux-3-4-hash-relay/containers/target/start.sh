#!/bin/bash
# Trailline: Server startup

# Start SSH
/usr/sbin/sshd

echo "[target] Trailline server online. SSH running"

# Keep container alive
exec sleep infinity
