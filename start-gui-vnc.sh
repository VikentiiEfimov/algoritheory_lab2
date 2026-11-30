#!/bin/bash
set -e

export DISPLAY=:99
export QT_X11_NO_MITSHM=1

# 1. Запускаем виртуальный экран с разрешением 1280x800
Xvfb :99 -screen 0 1280x800x24 &
sleep 1

# 2. Запускаем VNC-сервер без пароля, привязанный к виртуальному экрану
x11vnc -display :99 -nopw -forever -shared -rfbport 5900 &

# 3. Запускаем веб-клиент noVNC на порту 8080
websockify --web=/usr/share/novnc/ 8080 localhost:5900 &

# 4. Запускаем ваше приложение PySide6
exec python main_gui.py
