"""prep.py: куски речи из plan.SEG → p/src (кадры), p/al (маска человека), p/fg (чистый передний план). Запускать заново после правки SEG.
Модель Robust Video Matting (GPL-3.0) скачивается в ~/.cache/motion-graphics при первом запуске, в репозиторий её не класть."""
import os,shutil,subprocess,urllib.request,numpy as np,cv2
from concurrent.futures import ProcessPoolExecutor
from plan import *
URL='https://huggingface.co/sentientsai/rvm-mobilenetv3/resolve/main/rvm_720x1280.onnx'; M=os.path.expanduser('~/.cache/motion-graphics/rvm.onnx')
def cut(x):
    n,c,a,f0,f1=x
    subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{a:.3f}','-i',SRC[c],'-vf','fps=30,scale=1080:1920:flags=lanczos:force_original_aspect_ratio=increase,crop=1080:1920,format=yuvj444p','-frames:v',str(f1-f0),'-q:v','1','-qmin','1','-start_number',str(f0),S+'p/src/%05d.jpg'],check=True)
def matte(x):
    import onnxruntime as o
    cv2.setNumThreads(1); n,c,a,f0,f1=x; q=o.SessionOptions(); q.intra_op_num_threads=1; s=o.InferenceSession(M,q,providers=['CPUExecutionProvider'])
    r=[np.zeros(z,np.float32) for z in((1,16,320,180),(1,20,160,90),(1,40,80,45),(1,64,40,23))]
    for f in [f0]*4+list(range(f0,f1)):
        i=cv2.resize(cv2.imread(S+f'p/src/{f:05d}.jpg'),(720,1280),interpolation=cv2.INTER_AREA)[:,:,::-1].astype(np.float32).transpose(2,0,1)[None]/255
        y=s.run(['pha','fgr','r1o','r2o','r3o','r4o'],dict(src=i,r1i=r[0],r2i=r[1],r3i=r[2],r4i=r[3])); r=y[2:]
        cv2.imwrite(S+f'p/al/{f:05d}.png',(np.clip(y[0][0,0],0,1)*255+.5).astype(np.uint8))
        cv2.imwrite(S+f'p/fg/{f:05d}.jpg',(np.clip(y[1][0].transpose(1,2,0)[:,:,::-1],0,1)*255+.5).astype(np.uint8),[1,96])
    return n
if __name__=='__main__':
    for d in('src','al','fg'): shutil.rmtree(S+'p/'+d,ignore_errors=True); os.makedirs(S+'p/'+d)
    if not os.path.exists(M): os.makedirs(os.path.dirname(M),exist_ok=True); urllib.request.urlretrieve(URL,M+'.tmp'); os.replace(M+'.tmp',M)
    with ProcessPoolExecutor(os.cpu_count()) as p:
        list(p.map(cut,L)); k=len(os.listdir(S+'p/src'))
        if k!=N: raise SystemExit(f'кадров {k}, а по SEG должно быть {N}: проверьте концы кусков')
        for n in p.map(matte,L): print('готов кусок',n,flush=True)
    open(S+'p/done','w').close(); print('кадров:',N,'секунд:',round(N/30,1))
