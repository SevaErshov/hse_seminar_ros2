#!/usr/bin/env bash
set -e
export XDG_RUNTIME_DIR=/tmp/runtime-root
mkdir -p "$XDG_RUNTIME_DIR"
chmod 700 "$XDG_RUNTIME_DIR"
Xvfb "$DISPLAY" -screen 0 1440x960x24 -nolisten tcp &
for attempt in {1..100}; do
  if xdpyinfo >/dev/null 2>&1; then break; fi
  sleep .2
done
xdpyinfo >/dev/null
openbox &
x11vnc -display "$DISPLAY" -rfbport 5900 -localhost -forever -shared -nopw -noxdamage &
websockify --web=/usr/share/novnc 6080 127.0.0.1:5900 &
wait -n
