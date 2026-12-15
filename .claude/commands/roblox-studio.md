---
description: История «В моём мире…» в НАСТОЯЩЕМ Roblox Studio (через Roblox Studio MCP) → готовый Shorts
argument-hint: <идея или путь к истории .json>
---
Сделай Shorts-историю «В моём мире…» в настоящем Roblox Studio: $ARGUMENTS

0. Проверь, что подключены инструменты Roblox Studio (execute_luau / run_code, start_stop_play,
   get_console_output). Если нет — остановись и покажи шаги из README, раздел «Настоящий Roblox Studio»
   (`/plugin` → Roblox Studio, затем в Studio: Assistant → … → Settings → MCP Servers →
   Enable Studio as MCP server).
1. Если дан путь к .json — используй его. Иначе напиши новую историю в `output/<slug>.json` по формату
   `blocky/stories/liars.json` (правила те же, что в /roblox). Если пользователь хочет, чтобы в кадре были
   настоящие аватары — у актёров можно указать `username` (ник в Roblox) или `userId`.
   Покажи сценарий и дождись «ок».
2. `python3 roblox/make_roblox.py <story.json>` — получишь папку с install.luau, voice.wav, captions.ass.
3. Выполни содержимое `install.luau` в Studio (execute_luau / run_code), затем проверь консоль
   (get_console_output): должно быть «[Story] скрипты установлены». Исправь ошибки Luau, если есть.
4. Попроси пользователя: включить запись (OBS или Esc → Record в Roblox), при желании Test → Device →
   телефон в портретной ориентации; затем запусти Play (start_stop_play). История идёт сама:
   зелёный экран (метка) → сцены → чёрный экран. Остановить Play после «[Story] конец истории».
5. Когда пользователь даст файл записи: `python3 roblox/finish.py <запись> <папка из шага 2>`
   — обрежет по зелёной метке, сделает 9:16, наложит озвучку и субтитры.
6. Отдай video.mp4, thumbnail.jpg, metadata.json.

Чужие ролики не копируем один в один: тот же формат и стиль, но своя история.
