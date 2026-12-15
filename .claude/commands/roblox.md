---
description: Блочная 3D-история «В моём мире…» (стиль Roblox) → готовый YouTube Shorts
argument-hint: <идея, напр. "у каждого над головой видно, сколько раз он соврал">
---
Сделай Shorts-историю «В моём мире…» по идее: $ARGUMENTS
(если идеи нет — придумай 3 сильные идеи, выбери лучшую и скажи какую).

1. Напиши историю сам в `output/<slug>.json` строго по формату `blocky/stories/liars.json`:
   - 9–11 сцен, озвучка 40–60 с, первая фраза начинается с «В моём мире…», от первого лица;
   - поворот или клиффхэнгер в конце («часть 2?»), простой разговорный язык;
   - на каждую сцену — картинка полями движка: setting (town|city|park|room), time (day|sunset|night),
     camera (wide|orbit|push|closeup|follow|top|low), focus, actors[] (shirt, pants, hair, hat, face,
     action, label над головой, labelColor, x, z, dir, speed), props[] (coin|crate|car|sign|portal);
   - герой во всех сценах в одной одежде; крупные планы (closeup/push) на ключевых моментах;
   - чередуй камеры и место/время суток, чтобы кадр менялся каждые 3–5 секунд.
2. Сначала быстрый черновик: `python3 blocky/make_story.py output/<slug>.json --preview`,
   посмотри 5–6 кадров (ffmpeg tile) — персонажи в кадре, подписи читаются, субтитры не закрывают лица.
   Поправь JSON, если нужно.
3. Финал: `python3 blocky/make_story.py output/<slug>.json` (1080×1920, ~10 мин рендера на минуту видео).
4. Отдай video.mp4, thumbnail.jpg, subtitles.srt, metadata.json (название, описание, теги).

Не используй логотипы, названия и персонажей Roblox — только свой блочный стиль.
Платные сервисы (Nixly, ElevenLabs, vidIQ) — только с согласия пользователя.
