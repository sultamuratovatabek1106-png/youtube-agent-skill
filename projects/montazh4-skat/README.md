# Монтаж4 — SKAT, натяжные потолки, −25% (16.12–16.01)

Исходник: релиз «00:05» (тег `Монтаж4`), один файл 720×1280, 62,8 с. Видео в репозиторий не кладём.

## Что сделано (версия 1)
- Вырезано: 0–6,4 с (молча смотрит в телефон) и первый дубль «Eń quwanarlısı…» (21,9–28,35 с исходника);
  второй дубль, полный («…hám de sapalı xızmet bar»), оставлен. Итог 49,5 с + заставка 3,5 с.
- Камера (`plan.json → shots`): приближения по локациям, zoom-blur переходы на смене локаций, плавные наезды.
- Цвет: насыщенность ×1,06, контраст ×1,07, тёплый оттенок, свечение огоньков, виньетка, затемнение низа, зерно.
- Субтитры «минимализм-люкс»: Montserrat 500 / 56 px, разрядка 0,03 em, караоке (будущие слова 38 %);
  ключевые слова — Cormorant Garamond Italic 600 / 86 px. Только белый.
- Карточки: «25%», «1 000 000 som», «16.12 — 16.01» — Cormorant (ровные цифры `lnum`), волосяная линия, блик.
- Заставка lux: SKAT / NATYAJNOY POTOLOK / SHEGIRME 25% / 16.12 — 16.01. **Номер пустой** — `plan.json → endcard.phone`.
- Звук: голос (шумодав, EQ, де-эссер, компрессор), подложка Mixkit «Christmas Jazz» (id 503) −28 LUFS под голосом
  с сайдчейном, подъём на заставке; мягкие whoosh на переходах, chime/sparkle на карточках. Итог −14 LUFS, TP −1,5.

## Как пересобрать (например, когда придёт номер)
```bash
# up.mp4 и voice.wav: см. сегменты в segs.json (scale 1080x1920 lanczos + unsharp; голосовая цепочка — в README выше)
# вписать номер: plan.json -> endcard.phone
python3 sfx.py sfx
python3 render.py plan.json video_noaudio.mp4      # ~4 мин, шрифты в ../fonts (google/fonts)
curl -sSfL -o 503.mp3 https://assets.mixkit.co/music/503/503.mp3
python3 mix.py 503.mp3 0.45 0                       # -> mix.wav
ffmpeg -i video_noaudio.mp4 -i mix.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 23 -c:a aac -b:a 192k out.mp4
```
