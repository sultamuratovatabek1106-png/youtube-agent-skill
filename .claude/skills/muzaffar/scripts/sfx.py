"""sfx.py ПРОЕКТ — синтезирует звуки по cues.json в sfx.wav. Чужие сэмплы не нужны.
Свои звуки: BO.cue(время, вид, громкость, {…}). Виды: roll валик {d}, whoosh пролёт {d,lo,hi}, pop хлопок {f,d}, grains крошки {d,n}, tick щелчок."""
import json,sys,wave,numpy as np
from scipy.signal import butter,sosfilt
P=sys.argv[1];J=json.load(open(P+'/cues.json'));R=48000;n=int(round(R*J['dur']));G=np.random.default_rng(7)
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=R,output='sos'),x)
T=lambda d:np.arange(int(R*d))/R
nz=lambda d:G.normal(0,1,int(R*d))
nm=lambda x:x/(np.abs(x).max()+1e-9)
def roll(d=.55):t=T(d);x=bp(nz(d),250,2600)*(.55+.45*np.sin(2*np.pi*23*t+3*np.sin(9*t)))+.35*bp(nz(d),60,240);return nm(x*np.clip(t/.05,0,1)*np.clip((d-t)/.12,0,1))
def whoosh(d=.72,lo=300,hi=4200):t=T(d);x=nz(d);k=np.sin(np.pi*t/d);return nm((bp(x,lo,lo*3)*(1-k*.6)+bp(x,hi/2,hi*1.6)*k*.8)*k**1.6)
def pop(f=420,d=.12):t=T(d);return nm(np.sin(2*np.pi*(f*t+f*.02*np.exp(-t*60)))*np.exp(-t*38)+.2*bp(nz(d),1500,6000)*np.exp(-t*120))
def grains(d=1.05,n=90):
    x=np.zeros(int(R*d)+4000)
    for _ in range(n):i=int(G.random()*R*d);g=bp(nz(.03),800,5600)*np.exp(-T(.03)*155);x[i:i+len(g)]+=g*(.3+.7*G.random())
    return nm(x)
K=dict(roll=roll,whoosh=whoosh,pop=pop,grains=grains,tick=lambda:pop(1500,.05));o=np.zeros(n+R*3)
for c in J['cues']:
    if c['k'] not in K:sys.exit(f"неизвестный звук: {c['k']}; есть: {', '.join(K)}")
    x=K[c['k']](**{k:v for k,v in c.items() if k not in('t','k','g')})*c['g'];i=int(c['t']*R)
    if i<0:x=x[-i:];i=0
    if i<n:o[i:i+len(x)]+=x
with wave.open(P+'/sfx.wav','wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(R);w.writeframes((np.clip(o[:n],-1,1)*32767).astype('<i2').tobytes())
print(f"звуков {len(J['cues'])}, пик {np.abs(o[:n]).max():.2f}")
