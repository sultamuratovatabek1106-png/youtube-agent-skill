#!/usr/bin/env bash
# new.sh ПАПКА видео1.mp4 [видео2.mp4 …] — новый проект в стиле Makute (чертёж). Папку создавать вне репозитория.
set -euo pipefail
X="$(cd "$(dirname "$0")/.." && pwd)"; P="${1:?укажите папку проекта}"; shift
[ -e "$P/plan.py" ] && { echo "уже есть проект: $P (не перезаписываю)"; exit 1; }
mkdir -p "$P/in"; cp -r "$X/engine/." "$P/"; i=0
for v in "$@"; do i=$((i+1)); cp "$v" "$P/in/$i.mp4"; echo "исходник $i: $(ffprobe -v error -select_streams v -show_entries stream=width,height,r_frame_rate:format=duration -of csv=p=0 "$v" | tr '\n' ' ')"; done
echo "проект: $P"
