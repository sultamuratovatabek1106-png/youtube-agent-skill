#!/usr/bin/env bash
# new.sh ПАПКА [видео] — проект motion-graphics с надстройкой стиля «Ахмед Хосаев». Папку создавать вне репозитория.
set -euo pipefail
X="$(cd "$(dirname "$0")/.." && pwd)"; M="$X/../motion-graphics"; P="${1:?укажите папку проекта}"
[ -f "$M/engine/mg.js" ] || { echo "нет соседнего скилла motion-graphics: $M"; exit 1; }
"$M/scripts/new.sh" "$@"
cp "$X/engine/xosaev.js" "$X/engine/scenes.js" "$P/web/"
sed -i 's#<script src=pro.js></script>#&<script src=xosaev.js></script>#' "$P/web/index.html"
grep -q xosaev.js "$P/web/index.html" || { echo "не подключился xosaev.js"; exit 1; }
