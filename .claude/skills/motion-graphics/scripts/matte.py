"""matte.py ПРОЕКТ [процессов] — вырезает человека из src/*.jpg:
web/f/bNNNN.jpg — кадр целиком (фон), web/f/pNNNN.webp — человек с прозрачностью (ложится поверх слов и карточек).
Модель Robust Video Matting (GPL-3.0) скачивается в ~/.cache/motion-graphics при первом запуске, в репозиторий её не класть."""
import glob,os,sys,urllib.request,numpy as np,cv2
from concurrent.futures import ProcessPoolExecutor
URL='https://huggingface.co/sentientsai/rvm-mobilenetv3/resolve/main/rvm_720x1280.onnx';M=os.path.expanduser('~/.cache/motion-graphics/rvm.onnx')
P=sys.argv[1];F=sorted(glob.glob(P+'/src/*.jpg'))
def run(ab):
    import onnxruntime as o
    cv2.setNumThreads(1);a,b=ab;q=o.SessionOptions();q.intra_op_num_threads=1;s=o.InferenceSession(M,q,providers=['CPUExecutionProvider'])
    r=[np.zeros(x,np.float32) for x in((1,16,320,180),(1,20,160,90),(1,40,80,45),(1,64,40,23))]
    for f in F[max(0,a-6):a]+F[a:b]:          # 6 кадров разгона: модель помнит прошлые кадры
        I=cv2.imread(f);x=cv2.resize(I,(720,1280),interpolation=cv2.INTER_AREA)[...,::-1].astype(np.float32).transpose(2,0,1)[None]/255
        y=s.run(['pha','r1o','r2o','r3o','r4o'],dict(src=x,r1i=r[0],r2i=r[1],r3i=r[2],r4i=r[3]));r=y[1:]
        if f in F[a:b]:
            n=os.path.basename(f)[:-4];A=(cv2.resize(y[0][0,0],(I.shape[1],I.shape[0]))*255).clip(0,255).astype(np.uint8)
            cv2.imwrite(f'{P}/web/f/p{n}.webp',np.dstack([I,A]),[cv2.IMWRITE_WEBP_QUALITY,92]);cv2.imwrite(f'{P}/web/f/b{n}.jpg',I,[cv2.IMWRITE_JPEG_QUALITY,94])
    return b-a
if __name__=='__main__':
    if not os.path.exists(M):os.makedirs(os.path.dirname(M),exist_ok=True);urllib.request.urlretrieve(URL,M+'.tmp');os.replace(M+'.tmp',M)
    n=int(sys.argv[2]) if len(sys.argv)>2 else os.cpu_count();e=np.linspace(0,len(F),n+1).astype(int)
    with ProcessPoolExecutor(n) as p:print('вырезано кадров:',sum(p.map(run,zip(e[:-1],e[1:]))))
