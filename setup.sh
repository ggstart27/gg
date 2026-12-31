#!/usr/bin/env bash
# Ставит зависимости и бесплатные русские голоса Piper + Whisper (для проверки речи).
set -euo pipefail
cd "$(dirname "$0")"
npm install --no-audit --no-fund
node -e "require('playwright')" 2>/dev/null || { npm i --no-save playwright && npx playwright install chromium; }
[ -d .venv ] || python3 -m venv .venv
.venv/bin/pip install -q piper-tts sherpa-onnx soundfile numpy scipy
mkdir -p models
B=https://github.com/k2-fsa/sherpa-onnx/releases/download
for u in tts-models/vits-piper-ru_RU-dmitri-medium tts-models/vits-piper-ru_RU-denis-medium asr-models/sherpa-onnx-whisper-base; do
  n=$(basename $u); [ -d "models/$n" ] || curl -fL --retry 3 "$B/$u.tar.bz2" | tar xj -C models
done
echo "Готово. Запуск: ./make.sh projects/roblox-chisla.json"
