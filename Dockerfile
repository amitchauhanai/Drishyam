FROM condaforge/miniforge3:25.3.1-0

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    HOME=/home/drishyam \
    DISPLAY=:0 \
    QTWEBENGINE_CHROMIUM_FLAGS=--disable-gpu \
    XDG_RUNTIME_DIR=/tmp/runtime-drishyam \
    YOLO_CONFIG_DIR=/home/drishyam/.config/Ultralytics \
    PATH=/opt/conda/envs/drishyam/bin:$PATH

RUN apt-get update && apt-get install -y --no-install-recommends \
        libasound2t64 \
        libdbus-1-3 \
        libegl1 \
        libfontconfig1 \
        libfreetype6 \
        libgl1 \
        libglib2.0-0 \
        libnss3 \
        libsm6 \
        libx11-xcb1 \
        libxcb-cursor0 \
        libxcb-icccm4 \
        libxcb-image0 \
        libxcb-keysyms1 \
        libxcb-randr0 \
        libxcb-render-util0 \
        libxcb-shape0 \
        libxcb-shm0 \
        libxcb-sync1 \
        libxcb-util1 \
        libxcb-xfixes0 \
        libxcb-xinerama0 \
        libxcb-xkb1 \
        libxext6 \
        libxi6 \
        libxkbcommon0 \
        libxkbcommon-x11-0 \
        libxrender1 \
        novnc \
        websockify \
        x11-utils \
        x11vnc \
        xvfb \
    && rm -rf /var/lib/apt/lists/*

RUN useradd --create-home --uid 10001 drishyam \
    && mkdir -p /tmp/runtime-drishyam /home/drishyam/.cache/drishyam /home/drishyam/.config/Ultralytics \
    && chmod 700 /tmp/runtime-drishyam \
    && chown -R drishyam:drishyam /tmp/runtime-drishyam /home/drishyam

WORKDIR /app

COPY environment.yml ./
RUN conda env create --file environment.yml \
    && conda clean --all --yes

COPY main.py docker-entrypoint.sh ./
RUN printf '%s\n' '{"name":"novnc","version":"1.3.0"}' \
    > /usr/share/novnc/package.json

USER drishyam

EXPOSE 6080
VOLUME ["/home/drishyam/.cache/drishyam"]

CMD ["sh", "/app/docker-entrypoint.sh"]
