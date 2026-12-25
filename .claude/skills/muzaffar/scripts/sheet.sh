#!/usr/bin/env bash
# sheet.sh ПРОЕКТ out.png 0.5,1.2,2 [колонок] [ширина] — лист кадров для просмотра
set -euo pipefail
S="$(cd "$(dirname "$0")" && pwd)"; D="$(mktemp -d)"; trap 'rm -rf "$D"' EXIT
NODE_PATH="${NODE_PATH:-$(npm root -g)}" node "$S/shoot.js" "$1" still "$D" "$3"
python3 - "$2" "${4:-6}" "$D" "${5:-300}" <<'P'
import cv2,glob,os,sys,numpy as np
out,c,d,W=sys.argv[1],int(sys.argv[2]),sys.argv[3],int(sys.argv[4]);n=lambda f:float(os.path.basename(f)[:-4]);I=[]
for f in sorted(glob.glob(d+'/*.jpg'),key=n):
    x=cv2.resize(cv2.imread(f),(W,W*16//9),interpolation=cv2.INTER_AREA);cv2.putText(x,f'{n(f):.2f}',(6,20),0,.6,(0,255,255),2);I.append(x)
while len(I)%c:I.append(I[0]*0)
cv2.imwrite(out,np.vstack([np.hstack(I[i:i+c]) for i in range(0,len(I),c)]))
P
