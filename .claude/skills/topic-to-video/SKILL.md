---
name: topic-to-video
description: Делает готовое YouTube-видео (Shorts или длинное) из одной темы с помощью topic2video в этом репозитории — сценарий, озвучка, картинка, субтитры, превью, название и теги. Используй, когда просят "сделай видео на тему", "ролик из темы", "Shorts про…", "готовое видео для YouTube".
---
# Тема → готовое видео

Конвейер: `topic2video/make_video.py` (ffmpeg + Pillow + edge-tts/espeak-ng, опционально Claude API и Pexels).

## Порядок
1. Сценарий пиши сам в JSON (формат — `topic2video/examples/black-holes.json`), сохрани в `output/`.
   Поля сцены: `text` (что говорит диктор), `keywords` (англ., для стока Pexels), `headline` (2–4 слова на экран).
2. Запуск:
   `python3 topic2video/make_video.py "<тема>" --script-file output/<file>.json --format short|long --lang ru`
   Полезные флаги: `--voice ru-RU-SvetlanaNeural`, `--music track.mp3`, `--words-per-caption 2`.
3. Проверь кадры: `ffmpeg -i output/<slug>/video.mp4 -vf "select='eq(n\,60)',scale=540:-1" -frames:v 1 frame.jpg`.
4. Отдай пользователю video.mp4, thumbnail.jpg, subtitles.srt, metadata.json.

## Качество выше (по желанию пользователя, это платно)
- `PEXELS_API_KEY` — реальные стоковые видео вместо слайдов (ключ бесплатный: pexels.com/api).
- Kling / vidIQ MCP — AI-видео сцен; ElevenLabs MCP — живой голос; vidIQ — названия, превью, SEO.
- Тяжёлые альтернативы в `tools/`: MoneyPrinterTurbo (веб-интерфейс), AI-Video-Factory, ShortGPT.
