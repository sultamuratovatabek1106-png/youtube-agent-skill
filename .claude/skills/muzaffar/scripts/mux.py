"""mux.py ПРОЕКТ готово.mp4 — складывает подкадры fx/ (размытие движения), ровняет голос до −15 LUFS, подмешивает тихие эффекты."""
import cv2,json,os,re,subprocess,sys,numpy as np
from concurrent.futures import ProcessPoolExecutor
P,OUT=sys.argv[1:3];d=json.load(open(P+'/plan.json'));N,S,D=d['frames'],d['sub'],d['dur']
def f(i):
    cv2.setNumThreads(1);a=sum(cv2.imread(f'{P}/fx/{i}_{k}.jpg').astype(np.uint16) for k in range(S));return ((a+S//2)//S).astype(np.uint8).tobytes()
def voice():
    s=P+'/source.mp4'
    if not os.path.exists(s) or not subprocess.run(['ffprobe','-v','error','-select_streams','a','-show_entries','stream=index','-of','csv=p=0',s],capture_output=True,text=True).stdout.strip():return None
    m=re.findall(r'I:\s+(-?[\d.]+) LUFS',subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',s,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr)
    return max(-12,min(18,-15-float(m[-1]))) if m and float(m[-1])>-60 else 0
if __name__=='__main__':
    miss=[i for i in range(N) if any(not os.path.exists(f'{P}/fx/{i}_{k}.jpg') for k in range(S))]
    if miss:sys.exit(f'не хватает кадров: {miss[:20]} (всего {len(miss)})')
    g=voice();v='scale=out_color_matrix=bt709:out_range=tv,format=yuv420p';lim='alimiter=limit=0.84:level=false'
    if g is None:inp=['-i',P+'/sfx.wav'];fc=f'[1:a]volume=0.72,{lim}[o]'
    else:inp=['-i',P+'/source.mp4','-i',P+'/sfx.wav'];fc=f'[1:a]aresample=48000,volume={g:.2f}dB,afade=t=in:d=0.03,apad=whole_dur={D+.1:.3f}[a];[2:a]volume=0.72[b];[a][b]amix=2:duration=first:normalize=0,{lim}[o]'
    c=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r',str(d['fps']),'-i','-',*inp,'-filter_complex',fc,'-map','0:v','-map','[o]','-t',f'{D:.3f}','-vf',v,'-c:v','libx264','-preset','fast','-crf','19','-profile:v','high','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-movflags','+faststart',OUT]
    p=subprocess.Popen(c,stdin=subprocess.PIPE)
    with ProcessPoolExecutor() as e:
        for b in e.map(f,range(N),chunksize=6):p.stdin.write(b)
    p.stdin.close();sys.exit(p.wait())
