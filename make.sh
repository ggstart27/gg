#!/usr/bin/env bash
# ./make.sh projects/<имя>.json  -> out/<id>.mp4 (1080x1920, 30 fps, готово для Shorts)
set -euo pipefail
cd "$(dirname "$0")"
P=$1; PY=.venv/bin/python; ID=$($PY -c 'import json,sys;print(json.load(open(sys.argv[1]))["id"])' "$P"); D=build/$ID; mkdir -p out
if grep -q '"tts": "live"' "$P"; then
  .venv-live/bin/python -W ignore tools/voice_live.py "$P"; MIX=tools/mix_live.py   # живой голос Qwen3-TTS
else
  $PY -W ignore tools/voice.py "$P"; MIX=tools/mix.py
fi
$PY $MIX "$P" & M=$!
node tools/render.mjs "$P" --jobs "${JOBS:-4}"
wait $M
ffmpeg -y -v error -i "$D/video.mp4" -i "$D/mix.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart -shortest "out/$ID.mp4"
$PY tools/qa.py "out/$ID.mp4"
