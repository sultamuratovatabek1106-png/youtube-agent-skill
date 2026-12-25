#!/usr/bin/env bash
# clip.sh ПРОЕКТ имя файл.mp4 старт_с длина_с card|title|full [центр_x 0..1] — живое видео для карточки, мазка или всего кадра → web/clips/имя/
set -euo pipefail
P="${1:?}"; N="${2:?}"; F="${3:?}"; A="${4:?}"; D="${5:?}"; C="${7:-.5}"
[[ "$N" =~ ^[A-Za-z0-9_-]+$ ]] || { echo "имя клипа: латиница, цифры, - и _"; exit 1; }
case "${6:-card}" in card) S=760:520;; title) S=1080:440;; full) S=1080:1920;; *) echo "вид: card, title или full"; exit 1;; esac
O="$P/web/clips/$N"; rm -rf "$O"; mkdir -p "$O"
ffmpeg -v error -y -ss "$A" -i "$F" -an -t "$D" -vf "fps=30,scale=$S:force_original_aspect_ratio=increase:flags=lanczos,crop=$S:(iw-ow)*$C:(ih-oh)/2,eq=saturation=1.05:contrast=1.05" -q:v 2 -start_number 0 "$O/%03d.jpg"
echo "$N: кадров $(ls "$O" | wc -l)"
