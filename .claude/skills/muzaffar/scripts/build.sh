#!/usr/bin/env bash
# build.sh ПРОЕКТ готово.mp4 [процессов] — кадры, размытие, звук, сборка, проверка. После остановки запусти снова: продолжит.
# После правок в web/ кадры снимаются заново сами. FRESH=1 — снять всё заново принудительно.
set -euo pipefail
S="$(cd "$(dirname "$0")" && pwd)"; P="$(cd "$1" && pwd)"; OUT="$2"; J="${3:-$(nproc)}"
export NODE_PATH="${NODE_PATH:-$(npm root -g)}"
sum="$(find "$P/web" -type f -print0 | sort -z | xargs -0 sha256sum | sha256sum | cut -c1-16)"
if [ -n "${FRESH:-}" ] || [ "$(cat "$P/fx.sum" 2>/dev/null)" != "$sum" ]; then rm -rf "$P/fx"; fi
echo "$sum" > "$P/fx.sum"
node "$S/shoot.js" "$P" plan
pids=(); for ((k=0;k<J;k++)); do node "$S/shoot.js" "$P" part "$k" "$J" & pids+=($!); done
for p in "${pids[@]}"; do wait "$p"; done
python3 "$S/sfx.py" "$P"; python3 "$S/mux.py" "$P" "$OUT"
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration -of compact=p=0 "$OUT"
ffmpeg -hide_banner -nostats -i "$OUT" -af ebur128=peak=true -f null - 2>&1 | grep -E "^ +(I|Peak):" || true
