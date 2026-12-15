#!/usr/bin/env bash
# Установка: подмодули с GitHub + зависимости собственного конвейера.
set -euo pipefail
cd "$(dirname "$0")/.."

echo "==> Скачиваю инструменты с GitHub (подмодули в tools/)"
if [ "${1:-}" = "--all" ]; then
  git submodule update --init --depth 1
else
  # По умолчанию — всё, кроме тяжёлого stickman-video-director (~1 ГБ).
  for p in $(git config -f .gitmodules --get-regexp path | awk '{print $2}'); do
    [ "$p" = "tools/stickman-video-director" ] && continue
    git submodule update --init --depth 1 "$p"
  done
  echo "    (stickman-video-director пропущен; полная установка: scripts/setup.sh --all)"
fi

echo "==> 3D-движок блочных историй (three.js)"
(cd blocky && npm install --no-audit --no-fund)
if ! (cd blocky && node -e "require('playwright')" 2>/dev/null); then
  (cd blocky && npm install --no-save --no-audit --no-fund playwright && npx playwright install chromium)
fi

echo "==> Python-зависимости topic2video"
python3 -m pip install -r topic2video/requirements.txt

command -v ffmpeg >/dev/null || echo "!! Установите ffmpeg: https://ffmpeg.org/download.html"
echo "Готово. Запуск: python3 topic2video/make_video.py \"Ваша тема\""
