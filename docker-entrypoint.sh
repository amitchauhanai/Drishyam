#!/bin/sh
set -eu

Xvfb :0 -screen 0 1440x900x24 -nolisten tcp &

until xdpyinfo -display :0 >/dev/null 2>&1; do
    sleep 0.1
done

x11vnc -display :0 -desktop Drishyam -forever -shared -nopw \
    -listen 127.0.0.1 -rfbport 5900 &
websockify --web=/usr/share/novnc 6080 127.0.0.1:5900 &

exec python /app/main.py
