#!/usr/bin/env bash
# sheet.sh лист.jpg 20 128 400 … — нарисовать эти кадры и сложить в один лист, чтобы проверить до сборки
set -euo pipefail
O="$(realpath -m "$1")"; shift; cd "$(dirname "$0")"; python3 render.py p "$@"
python3 - "$O" "$@" <<'P'
import cv2,sys,numpy as np
v=[cv2.resize(cv2.imread(f'prev/{int(f):05d}.jpg'),(480,853),interpolation=cv2.INTER_AREA) for f in sys.argv[2:]]
while len(v)%4: v.append(v[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(v[i:i+4]) for i in range(0,len(v),4)]),[1,90])
P
