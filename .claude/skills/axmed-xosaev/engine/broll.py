"""broll.py [имя …]: режет видео под слова из plan.CLIPS в p/b/имя_NNNNN.jpg"""
import sys,subprocess,glob,os
from concurrent.futures import ThreadPoolExecutor
from plan import S,CLIPS
B={k:(*v[:6],v[6] if len(v)>6 else .5,1) for k,v in CLIPS.items()}
SZ={'card':(1100,620),'full':(1188,2112),'port':(500,760)}
def go(k):
    c,s,a,b,sp,m,cx,_=B[k]; w,h=SZ[m]
    for o in glob.glob(S+f'p/b/{k}_*.jpg'): os.remove(o)
    vf=f"setpts=(PTS-STARTPTS)/{sp},fps=30,scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}:(iw-{w})*{cx}:(ih-{h})/2"
    subprocess.run(['ffmpeg','-v','error','-y','-threads','1','-ss',str(s),'-i',S+f'in/{c}','-an','-vf',vf,'-frames:v',str(b-a),'-q:v','2','-start_number',str(a),S+f'p/b/{k}_%05d.jpg'],check=True)
    n=len(glob.glob(S+f'p/b/{k}_*.jpg'))
    if n<b-a: raise SystemExit(f'{k}: клип короче, чем нужно: {n} кадров из {b-a}')
if __name__=='__main__':
    os.makedirs(S+'p/b',exist_ok=True); ks=sys.argv[1:] or list(B)
    with ThreadPoolExecutor(3) as p: list(p.map(go,ks))
    print('клипов:',len(ks))
