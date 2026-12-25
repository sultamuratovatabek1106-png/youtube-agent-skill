#!/usr/bin/env bash
# new.sh ПАПКА [видео] — новый проект: копия движка, кадры видео, звук. Папку создавать вне репозитория.
set -euo pipefail
S="$(cd "$(dirname "$0")/.." && pwd)"; P="${1:?укажите папку проекта}"
[ -e "$P/web/scenes.js" ] && { echo "уже есть проект: $P (не перезаписываю)"; exit 1; }
mkdir -p "$P/web/f" "$P/web/clips"; cp -r "$S/engine/." "$P/web/"
if [ -n "${2:-}" ]; then
  mkdir -p "$P/src"; cp "$2" "$P/source.mp4"
  ffmpeg -v error -y -i "$2" -vf "fps=30,scale=1080:1920:flags=lanczos:force_original_aspect_ratio=increase,crop=1080:1920" -q:v 2 "$P/src/%04d.jpg"
  echo "кадров: $(ls "$P/src" | wc -l)"
fi
echo "проект: $P"
