"""prep.py [имя клипа …]: клипы из plan.SRC → src/ (кадры), для plan.MAN ещё mat/ (маска и чистый человек) и track.json (где голова).
Модель Robust Video Matting (GPL-3.0) скачивается в ~/.cache/motion-graphics при первом запуске, в репозиторий её не класть."""
import cv2,glob,json,os,shutil,subprocess,sys,urllib.request,numpy as np
from concurrent.futures import ProcessPoolExecutor
from plan import SRC,MAN
URL='https://huggingface.co/sentientsai/rvm-mobilenetv3/resolve/main/rvm_720x1280.onnx'; M=os.path.expanduser('~/.cache/motion-graphics/rvm.onnx')
def cut(c):
    shutil.rmtree(f'src/{c}',ignore_errors=True); os.makedirs(f'src/{c}')
    subprocess.run(['ffmpeg','-v','error','-y','-i',SRC[c],'-an','-vf','fps=30,scale=1080:1920:flags=lanczos:force_original_aspect_ratio=increase,crop=1080:1920','-q:v','1','-qmin','1',f'src/{c}/%04d.jpg'],check=True)
def matte(q):
    import onnxruntime as o
    c,a,b=q; cv2.setNumThreads(1); so=o.SessionOptions(); so.intra_op_num_threads=1; s=o.InferenceSession(M,so,providers=['CPUExecutionProvider'])
    r=[np.zeros(z,np.float32) for z in((1,16,320,180),(1,20,160,90),(1,40,80,45),(1,64,40,23))]
    for i in [a]*4+list(range(max(1,a-6),b)):          # разгон: модель помнит прошлые кадры
        x=cv2.resize(cv2.imread(f'src/{c}/{i:04d}.jpg'),(720,1280),interpolation=cv2.INTER_AREA)[:,:,::-1].astype(np.float32).transpose(2,0,1)[None]/255
        y=s.run(['pha','fgr','r1o','r2o','r3o','r4o'],dict(src=x,r1i=r[0],r2i=r[1],r3i=r[2],r4i=r[3])); r=y[2:]
        if i<a: continue
        big=lambda m:cv2.resize(m,(1080,1920),interpolation=cv2.INTER_CUBIC)
        cv2.imwrite(f'mat/{c}/{i:04d}a.png',(big(y[0][0,0])*255).clip(0,255).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,1]); cv2.imwrite(f'mat/{c}/{i:04d}f.jpg',(big(y[1][0].transpose(1,2,0)[:,:,::-1])*255).clip(0,255).astype(np.uint8),[1,97])
def one(f):                                            # верх головы, середина, ширина
    a=cv2.imread(f,0)>128; rows=np.where(a.sum(1)>12)[0]
    if len(rows)==0: return (np.nan,)*3
    top=rows[0]; W=100
    for _ in range(6): w=np.median(a[top+int(.45*W):top+int(.85*W)+2].sum(1)); W=w if w>20 else W
    return float(top),float(np.median(np.where(a[top:top+int(W)])[1])),float(W)
def smooth(R):
    t=np.arange(len(R)); o=[]
    for y in R.T:
        k=~np.isnan(y)
        if not k.any(): raise SystemExit('человек в клипе не найден: уберите клип из MAN')
        y=np.interp(t,t[k],y[k]); y=np.array([np.median(y[max(0,i-7):i+8]) for i in t]); h=np.hanning(47); o.append(np.convolve(np.pad(y,23,mode='edge'),h/h.sum(),'valid'))
    return np.stack(o,1)
if __name__=='__main__':
    cs=sys.argv[1:] or list(SRC); men=[c for c in cs if c in MAN]
    if men and not os.path.exists(M): os.makedirs(os.path.dirname(M),exist_ok=True); urllib.request.urlretrieve(URL,M+'.tmp'); os.replace(M+'.tmp',M)
    TR=json.load(open('track.json')) if os.path.exists('track.json') else {}
    with ProcessPoolExecutor(os.cpu_count()) as p:
        list(p.map(cut,cs)); J=[]
        for c in men:
            shutil.rmtree(f'mat/{c}',ignore_errors=True); os.makedirs(f'mat/{c}'); n=len(os.listdir(f'src/{c}')); J+=[(c,i,min(n+1,i+90)) for i in range(1,n+1,90)]
        list(p.map(matte,J))
        for c in men: TR[c]=smooth(np.array(list(p.map(one,sorted(glob.glob(f'mat/{c}/*a.png')),chunksize=16)))).round(2).tolist(); print(c,'кадров',len(TR[c]),'ширина головы',round(np.median([x[2] for x in TR[c]])))
    json.dump(TR,open('track.json','w'))
