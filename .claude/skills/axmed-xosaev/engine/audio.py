"""audio.py: голос из кусков SEG + тихие звуки стиля (титры, карточки, врезки, вспышка, клик) → p/voice.wav, p/fx.wav. Музыки нет."""
from plan import *
from broll import B
import numpy as np,subprocess
from scipy.signal import butter,sosfilt,sosfiltfilt
from scipy.io import wavfile
SR=48000; rng=np.random.default_rng(7); n=round(TOTAL/30*SR); v=np.zeros(n)
gain={}
raw={}
os.makedirs(S+'p',exist_ok=True)
for c,p in SRC.items():
    raw[c]=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-vn','-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32).astype(float)
def rms(x): w=x.reshape(-1,480) if len(x)%480==0 else x[:len(x)//480*480].reshape(-1,480); r=np.sqrt((w**2).mean(1)); return np.sqrt((r[r>np.percentile(r,95)*.1]**2).mean())
for c in raw:
    if not any(q[1]==c and q[0] not in MUTE for q in L): continue
    seg=np.concatenate([raw[c][int(a*SR):int(a*SR)+(f1-f0)*1600] for nn,cc,a,f0,f1 in L if cc==c and nn not in MUTE]); gain[c]=.09/rms(seg)
for nn,c,a,f0,f1 in L:
    if nn in MUTE: continue
    s=int(a*SR); x=raw[c][s:s+(f1-f0)*1600]*gain[c]; k=int(.012*SR); x=x.copy()
    prev=[q for q in L if q[4]==f0 and q[1]==c and abs(q[2]+(q[4]-q[3])/30-a)<.01]; nx=[q for q in L if q[3]==f1 and q[1]==c and abs(a+(f1-f0)/30-q[2])<.01]
    if not prev: x[:k]*=np.linspace(0,1,k)
    if not nx: x[-k:]*=np.linspace(1,0,k)
    v[f0*1600:f0*1600+len(x)]+=x
wavfile.write(S+'p/voice.wav',SR,(np.clip(v,-1,1)*32767).astype(np.int16))
fx=np.zeros((n,2))
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
def add(f,x,db,pan=0.):
    i=max(0,int(f*1600)); x=x/np.abs(x).max()*10**(db/20); m=min(len(x),n-i)
    if m>0: fx[i:i+m,0]+=x[:m]*(1-max(pan,0)); fx[i:i+m,1]+=x[:m]*(1+min(pan,0))
t_=lambda d:np.arange(int(d*SR))/SR
def whoosh(d=.45,lo=300,hi=3500,pk=.55):
    t=t_(d); x=rng.normal(size=len(t)); o=np.zeros(len(t)); K=8
    for i in range(K):
        fc=lo*(hi/lo)**(i/(K-1)); w=np.exp(-((t/d-pk*(.5+.5*i/(K-1)))/.2)**2); o+=bp(x,fc*.75,fc*1.3)*w
    return o*np.sin(np.pi*t/d)**.7
def pop(f=420,d=.12): t=t_(d); return np.sin(2*np.pi*(f*t+f*.6*(1-np.exp(-t*50))/50))*np.exp(-t*38)*(1-np.exp(-t*1500))
def thud(d=.5): t=t_(d); return np.sin(2*np.pi*(48*t+70*(1-np.exp(-t*28))/28))*np.exp(-t*9)*(1-np.exp(-t*900))+.12*bp(rng.normal(size=len(t)),200,1800)*np.exp(-t*40)
def tick(): t=t_(.03); return bp(rng.normal(size=len(t)),2500,7000)*np.exp(-t*260)
def shutter():
    x=np.zeros(int(.28*SR)); 
    for s,a in((0,1),(.075,.75)): t=t_(.06); y=bp(rng.normal(size=len(t)),1200,8000)*np.exp(-t*90)*a; i=int(s*SR); x[i:i+len(y)]+=y
    return x
def ding(f=1320): t=t_(.9); return (np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*f*2.01*t)*np.exp(-t*6))*np.exp(-t*6)*(1-np.exp(-t*800))
def scratch(): t=t_(.22); return bp(rng.normal(size=len(t)),900,5000)*np.sin(np.pi*t/.22)**.5*(1+.4*np.sin(2*np.pi*55*t))
def click(): t=t_(.05); return bp(rng.normal(size=len(t)),1500,6000)*np.exp(-t*180)
for t in TIT:
    if t.get('plate') is not None: add(t['plate']-2,whoosh(.35),-27)
    for f,w in t['w']: add(f-.5,thud(.4),-25); 
    if t.get('roll'):
        _,_,a,b=t['roll']; q=0
        for k in range(14): add(a+(b-a)*(k/14)**1.6,tick(),-33)
        add(b,ding(1175),-34)
    if t.get('strike'): add(t['strike']-1,scratch(),-24); add(t['strike'],thud(),-23)
for c in CARDS:
    a=c['a']
    if a>0: add(a-3,whoosh(.32,400,3000),-26); add(a+1,pop(330 if not c.get('stack') else 300+60*sum(q.get('stack')==c['stack'] and q['a']<a for q in CARDS)),-27)
for k,v in B.items():
    if v[5]=='full': add(v[2]-4,whoosh(.3,300,2600,.6),-26)
for P in PAIRS:
    add(P['a']-2,whoosh(.45),-26,-.4); add(P['a']-2,whoosh(.45),-26,.4)
    if P.get('squeeze'): add(P['squeeze']+1,thud(.45),-23)
for l in LEAKS: add(l-9,whoosh(.65,200,2200),-24)
if FLASH is not None: add(FLASH-1,shutter(),-20); add(FLASH,thud(.6),-20)
if LOGO: add(LOGO['a']+1,pop(300),-25)
if PROFILE: add(PROFILE['a']-2,whoosh(.35),-27); add(PROFILE['a']+2,pop(380),-27); add(PROFILE['click'],click(),-22); add(PROFILE['click']+2,ding(1568),-30)
for f,k,db in SOUNDS: add(f,dict(pop=pop,thud=thud,click=click,whoosh=whoosh,ding=ding,scratch=scratch)[k](),db)
fx[-7200:]*=np.linspace(1,0,7200)[:,None]
wavfile.write(S+'p/fx.wav',SR,(np.clip(fx,-1,1)*32767).astype(np.int16)); print('эффекты, пик дБ:',round(20*np.log10(np.abs(fx).max()+1e-9),1))
