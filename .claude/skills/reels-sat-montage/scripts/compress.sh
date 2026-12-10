#!/usr/bin/env bash
# Two-pass x264 to fit the artifact download page (32 MiB per file).  compress.sh IN.mp4 OUT.mp4
set -euo pipefail
IN="$1"; OUT="$2"
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$IN")
KB=$(python3 -c "print(min(6000, int(29.5*8*1024*1024/$DUR/1000) - 200))")   # ~29.5 MiB incl. 192k audio
T=$(mktemp -d)
ffmpeg -v error -y -i "$IN" -c:v libx264 -preset slow -b:v ${KB}k -pass 1 -passlogfile "$T/p" -an -f mp4 /dev/null
ffmpeg -v error -y -i "$IN" -c:v libx264 -preset slow -b:v ${KB}k -pass 2 -passlogfile "$T/p" -profile:v high -pix_fmt yuv420p -c:a copy -movflags +faststart "$OUT"
rm -rf "$T"; ls -l "$OUT"
