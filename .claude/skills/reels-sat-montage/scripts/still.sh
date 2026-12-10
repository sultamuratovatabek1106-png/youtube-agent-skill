#!/usr/bin/env bash
# Preview single frames before the full render:  still.sh STORY.py SOURCE.mov OUTDIR [dark|light] T1 T2 ...
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; SKILL="$(dirname "$HERE")"
STORY_FILE="$(readlink -f "$1")"; SRC="$(readlink -f "$2")"; OD="$(readlink -m "$3")"; LOOK="$4"; shift 4
mkdir -p "$OD"
export PYTHONPATH="$(dirname "$STORY_FILE")${PYTHONPATH:+:$PYTHONPATH}"
export STORY="$(basename "$STORY_FILE" .py)" GRADE="$SKILL/grades/$LOOK.txt"
for t in "$@"; do python3 "$HERE/render.py" --still "$t" "$OD/still_$t.png" "$SRC" 2>/dev/null & done; wait
python3 - "$OD" "$@" <<'PY'
import sys; from PIL import Image
od, ts = sys.argv[1], sys.argv[2:]
n = len(ts); cols = min(n, 5); rows = (n + cols - 1) // cols
g = Image.new('RGB', (324 * cols, 576 * rows))
for i, t in enumerate(ts): g.paste(Image.open(f'{od}/still_{t}.png').resize((324, 576)), ((i % cols) * 324, (i // cols) * 576))
g.save(f'{od}/contact.jpg', quality=85); print(f'{od}/contact.jpg')
PY
