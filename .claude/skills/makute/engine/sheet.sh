#!/usr/bin/env bash
# sheet.sh лист.jpg 0.5 1.6 3.2 … — нарисовать кадры на этих секундах и сложить в один лист
set -euo pipefail
O="$(realpath -m "$1")"; shift; cd "$(dirname "$0")"; L=$(python3 -c "import sys;print(','.join(str(round(float(x)*30)) for x in sys.argv[1:]))" "$@")
node ovr.js "$L"; python3 comp.py s "$L" "$O"
