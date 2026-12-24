#!/usr/bin/env bash
# build.sh готово.mp4 — надписи, кадры в 4 потока, звук, проверка. После остановки запусти снова: готовые куски останутся.
# Любая правка plan.py, scenes.js или кода пересчитывает всё заново.
set -euo pipefail
O="$(realpath -m "${1:?имя готового файла}")"; cd "$(dirname "$0")"
[ -f track.json ] || { echo "сначала python3 prep.py"; exit 1; }
N=$(python3 plan.py); K=$(cat plan.py scenes.js ov.html comp.py track.json | md5sum | cut -c1-12)
[ "$(cat out/key 2>/dev/null || true)" = "$K" ] || { rm -rf out ov; mkdir -p out; node ovr.js all "$N"; echo "$K" > out/key; }
for ((a=0;a<N;a+=60)); do b=$((a+60)); [ $b -gt "$N" ] && b=$N; [ -f "$(printf out/%05d.mp4 $a)" ] || echo "r $a $b"; done | xargs -r -P "$(nproc)" -L1 python3 comp.py
python3 snd.py
ffmpeg -v error -y -i vo.wav -i fx.wav -filter_complex "[0]equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3500:t=q:w=1.1:g=2.5,acompressor=threshold=-20dB:ratio=3:attack=6:release=90:makeup=2,volume=2dB[v];[v][1]amix=2:normalize=0,loudnorm=I=-14.5:TP=-1.3:LRA=9,aresample=48000" -c:a pcm_s16le mix.wav
ls "$PWD"/out/*.mp4 | sort | sed "s/.*/file '&'/" > out/list.txt
ffmpeg -v error -y -f concat -safe 0 -i out/list.txt -i mix.wav -map 0:v -map 1:a -c:v libx264 -preset fast -crf 17 -maxrate 16M -bufsize 24M -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 256k -movflags +faststart "$O"
ffprobe -v error -count_frames -select_streams v -show_entries stream=width,height,nb_read_frames -of csv=p=0 "$O"; echo "должно быть кадров: $N"
ffmpeg -hide_banner -nostats -i "$O" -af ebur128=peak=true:framelog=quiet -f null - 2>&1 | grep -E "I:|Peak:"
