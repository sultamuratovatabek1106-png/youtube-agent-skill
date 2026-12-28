# python ver.py <file.mp4> [step] : frozen frames, biggest jumps, contact sheet ver.png of the FINAL file
import cv2,numpy as np,sys
fn=sys.argv[1]; step=int(sys.argv[2]) if len(sys.argv)>2 else 25
c=cv2.VideoCapture(fn); p=None; i=0; d=[]; T=[]
while 1:
    ok,f=c.read()
    if not ok: break
    g=cv2.resize(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),(270,480),interpolation=cv2.INTER_AREA).astype(float)
    if p is not None: d.append(abs(g-p).mean())
    p=g
    if i%step==0: T.append(cv2.resize(f,(250,444),interpolation=cv2.INTER_AREA))
    i+=1
d=np.array(d); s=np.where(d<.02)[0]; print('frames',i,'still',len(s),s[:20],'jumps',[(int(k)+1,round(float(d[k]),1)) for k in np.argsort(d)[::-1][:10]])
while len(T)%12: T.append(T[-1]*0)
cv2.imwrite('ver.png',np.vstack([np.hstack(T[k:k+12]) for k in range(0,len(T),12)]))
