# Базовый образ с Python
FROM python:3.11-slim

# Устанавливаем рабочую директорию
WORKDIR /app

# Отключаем буферизацию вывода Python (важно для консольных приложений в Docker)
ENV PYTHONPATH=/app
ENV PYTHONUNBUFFERED=1

# Единая папка данных (volume), эталонные JSON и доп. каталоги для импорта
ENV DATA_DIR=/app/data
ENV IMPORT_DIRS=/app/im_port

# Qt6 runtime-зависимости + виртуальный экран (Xvfb) и веб-VNC (noVNC)
RUN apt-get update && apt-get install -y --no-install-recommends \
        libglib2.0-0 libfontconfig1 libxcb-cursor0 \
        libgl1 libegl1 libxkbcommon-x11-0 libxcb-icccm4 libxcb-image0 \
        libxcb-keysyms1 libxcb-randr0 libxcb-render-util0 libxcb-shape0 \
        libxcb-xinerama0 libxcb-xfixes0 libdbus-1-3 \
        xvfb x11vnc novnc websockify \
    && rm -rf /var/lib/apt/lists/*

# Создаём папки для данных и seed
RUN mkdir -p /app/data /app/seed

# Сначала зависимости — ради кэша слоёв
COPY requirements.txt .

# Устанавливаем зависимости
RUN pip install --no-cache-dir -r requirements.txt

# Код проекта (включая im_port/*.json)
COPY . .

# Эталонная БД — по отдельному пути, чтобы volume её не перекрывал
COPY seed/ /app/seed/

# Entrypoint: засеет /app/data из seed только если в /app/data пусто
COPY docker-entrypoint.sh /usr/local/bin/docker-entrypoint.sh
COPY start-gui-vnc.sh /usr/local/bin/start-gui-vnc.sh
RUN chmod +x /usr/local/bin/docker-entrypoint.sh /usr/local/bin/start-gui-vnc.sh

ENTRYPOINT ["/usr/local/bin/docker-entrypoint.sh"]

CMD ["python", "main.py"]