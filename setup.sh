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
# Живые голоса: Qwen3-TTS (создание голоса по описанию + клонирование) и Whisper turbo. Около 9 ГБ, нужно 12+ ГБ памяти.
if [ "${1:-}" = live ]; then
  [ -d .venv-live ] || python3 -m venv .venv-live
  .venv-live/bin/pip install -q qwen-tts faster-whisper soundfile scipy "huggingface_hub[cli]"
  H=.venv-live/bin/hf
  $H download Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign --local-dir models/qwen-vd
  $H download Qwen/Qwen3-TTS-12Hz-1.7B-Base --local-dir models/qwen-base
  $H download mobiuslabsgmbh/faster-whisper-large-v3-turbo --local-dir models/fw-turbo
fi
echo "Готово. Запуск: ./make.sh projects/gorod-privet.json"
