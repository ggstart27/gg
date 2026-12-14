---
description: Сделать готовое видео для YouTube из одной темы
argument-hint: <тема> [short|long]
---
Сделай готовое видео на тему: $ARGUMENTS

1. Напиши сценарий сам (ты и есть Claude — API-ключ не нужен) и сохрани его в
   `output/<slug>.json` по формату `topic2video/examples/black-holes.json`:
   title, thumbnail_text, description, tags, scenes[{text, keywords (англ.), headline (2–4 слова)}].
   Shorts: 6–8 сцен до 60 секунд. Long: 15–25 сцен. Первая сцена — крючок, последняя — призыв подписаться.
   Только проверенные факты.
2. Запусти `python3 topic2video/make_video.py "<тема>" --script-file output/<slug>.json --format short`
   (или `--format long`, если пользователь попросил длинное видео).
3. Посмотри 2–3 кадра (ffmpeg → jpg) и превью — проверь, что текст читается.
4. Сообщи путь к video.mp4, thumbnail.jpg, subtitles.srt и metadata.json, покажи название и теги.

Если у пользователя подключены vidIQ, Kling или ElevenLabs (MCP), предложи — но не запускай без согласия,
это платно — улучшить ролик: AI-видео вместо слайдов (Kling / vidiq_generate_video),
живой голос (ElevenLabs), название и превью с оценкой (vidiq_generate_titles, vidiq_score_thumbnail).
