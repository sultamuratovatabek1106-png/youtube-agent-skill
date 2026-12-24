#!/usr/bin/env bash
# build.sh готово.mp4 — собрать ролик: клипы, кадры в 4 потока, звук, проверка. После остановки запусти снова: готовые куски останутся.
# Правил plan.py или render.py: куски пересчитаются все. Куски 60 кадров.
set -euo pipefail
O="$(realpath -m "${1:?имя готового файла}")"; cd "$(dirname "$0")"
[ -f p/done ] || { echo "сначала python3 prep.py"; exit 1; }
read -r N FPSN < <(python3 -c "from plan import *;print(TOTAL,N)")
[ "$(ls p/src | wc -l)" = "$FPSN" ] || { echo "SEG изменился: запустите python3 prep.py ещё раз"; exit 1; }
K=$(cat plan.py render.py broll.py p/done | md5sum | cut -c1-12)$(stat -c %Y p/done); [ "$(cat out/key 2>/dev/null || true)" = "$K" ] || { rm -rf out; mkdir -p out; python3 broll.py; echo "$K" > out/key; }
python3 render.py track
for ((a=0;a<N;a+=60)); do b=$((a+60)); [ $b -gt "$N" ] && b=$N; [ -f "$(printf out/c_%05d.mp4 $a)" ] || echo "$a $b"; done | xargs -r -P "$(nproc)" -L1 python3 render.py
python3 audio.py
ffmpeg -v error -y -i p/voice.wav -af "highpass=f=75,equalizer=f=220:t=q:w=1:g=-1.5,equalizer=f=3500:t=q:w=1.2:g=2,acompressor=threshold=-22dB:ratio=2.5:attack=8:release=140:makeup=1.5,alimiter=limit=0.85" -ac 2 p/v1.wav
I=$(ffmpeg -hide_banner -i p/v1.wav -af loudnorm=print_format=json -f null - 2>&1 | grep input_i | grep -oE '\-?[0-9.]+' || echo -15); G=$(python3 -c "print(max(-20,min(30,-15-($I))))")
ffmpeg -v error -y -i p/v1.wav -i p/fx.wav -filter_complex "[0]volume=${G}dB[a];[a][1]amix=inputs=2:normalize=0,alimiter=limit=0.84:level=0" -ar 48000 p/mix.wav
ls "$PWD"/out/c_*.mp4 | sort | sed "s/.*/file '&'/" > out/list.txt
ffmpeg -v error -y -f concat -safe 0 -i out/list.txt -i p/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart "$O"
ffprobe -v error -count_frames -select_streams v -show_entries stream=width,height,nb_read_frames -of csv=p=0 "$O"; echo "должно быть кадров: $N"
ffmpeg -hide_banner -nostats -i "$O" -af ebur128=peak=true:framelog=quiet -f null - 2>&1 | grep -E "I:|Peak:"
