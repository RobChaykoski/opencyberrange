#!/bin/bash
# Trailline: Web Server startup

/usr/sbin/sshd
nginx

echo "[webserver] Trailline web server online"
exec sleep infinity
