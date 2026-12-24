#!/usr/bin/env bash
# build.sh ПРОЕКТ out.mp4 [процессов] — кадры, размытие, звук, сборка, проверка. Повторный запуск продолжает с места остановки.
# FRESH=1 — снять всё заново (нужно после любой правки scenes.js / mg.js / картинок).
set -euo pipefail
S="$(cd "$(dirname "$0")" && pwd)"; P="$(cd "$1" && pwd)"; OUT="$2"; J="${3:-$(nproc)}"
export NODE_PATH="${NODE_PATH:-$(npm root -g)}"
sum="$(find "$P/web" -type f -print0 | sort -z | xargs -0 sha256sum | sha256sum | cut -c1-16)"
if [ -n "${FRESH:-}" ] || [ "$(cat "$P/fx.sum" 2>/dev/null)" != "$sum" ]; then rm -rf "$P/fx" "$P/av"; fi
echo "$sum" > "$P/fx.sum"
node "$S/shoot.js" "$P" plan
pids=(); for ((k=0;k<J;k++)); do node "$S/shoot.js" "$P" part "$k" "$J" & pids+=($!); done
for p in "${pids[@]}"; do wait "$p"; done
python3 "$S/avg.py" "$P"; python3 "$S/sfx.py" "$P"
D="$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['dur'])" "$P/plan.json")"; F="$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['fps'])" "$P/plan.json")"
if [ -f "$P/source.mp4" ] && ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 "$P/source.mp4" | grep -q .; then
  # голос главный: звуки сами приседают под речь
  ffmpeg -v error -y -i "$P/source.mp4" -i "$P/sfx.wav" -filter_complex "[0:a]aresample=44100,apad,asplit[a][k];[1:a]volume=0.95[s];[s][k]sidechaincompress=threshold=0.06:ratio=2.2:attack=8:release=140[b];[a][b]amix=2:duration=first:normalize=0,alimiter=limit=0.84:level=false[o]" -map "[o]" -t "$D" "$P/mix.wav"
else
  ffmpeg -v error -y -i "$P/sfx.wav" -af "alimiter=limit=0.84:level=false" -t "$D" "$P/mix.wav"
fi
ffmpeg -v error -y -framerate "$F" -i "$P/av/%04d.png" -i "$P/mix.wav" -vf "unsharp=5:5:0.35:3:3:0,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset fast -crf 18 -profile:v high -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart -t "$D" "$OUT"
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration -of compact=p=0 "$OUT"
ffmpeg -hide_banner -nostats -i "$OUT" -af ebur128=peak=true -f null - 2>&1 | grep -E "^ +(I|Peak):" || true
