# Ролик «Кто убил Великую армию?»
Мультфильм 1920×1080, 30 к/с, 7:58. Картинка, музыка и эффекты создаются кодом, голос лежит в `voice/`.

Нужны `ffmpeg`, `pycairo`, `numpy`, `pillow` и шрифт Inter Display.

1. `python3 sheet.py <папка>`: контрольные листы, 2 кадра на сцену
2. `python3 render.py`: видео по частям в `out/`
3. `python3 sound.py`: `out/mix.wav`
4. `python3 srt.py` и `python3 thumbs.py`: субтитры и превью
5. склейка: `ffmpeg -f concat -safe 0 -i out/list.txt -i out/mix.wav -map 0:v -map 1:a -c:v copy -af loudnorm=I=-14:TP=-1.5 -ar 48000 -c:a aac -b:a 256k out/final.mp4`
