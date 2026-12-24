"""snd.py: голос из plan.VOICE + немного тихих звуков из plan.EVENTS → vo.wav, fx.wav. Музыки нет."""
import numpy as np,wave,subprocess
from plan import SRC,VOICE,EVENTS,N
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000; D=N/30; n=int(D*SR); rng=np.random.default_rng(5); fx=np.zeros((n+SR*2,2)); vo=np.zeros(n+SR*2)
tt=lambda d:np.arange(int(d*SR))/SR
nz=lambda d:rng.standard_normal(int(d*SR))
bp=lambda x,a,b:sosfilt(butter(2,[a,b],"band",fs=SR,output="sos"),x)
lp=lambda x,a:sosfilt(butter(2,a,"low",fs=SR,output="sos"),x)
hp=lambda x,a:sosfilt(butter(2,a,"high",fs=SR,output="sos"),x)
def put(x,t,g=1,pan=0):
    i=int(t*SR)
    if i<0: x=x[-i:];i=0
    x=x/ (abs(x).max()+1e-9)*g; fx[i:i+len(x),0]+=x*(1-max(0,pan)*.6); fx[i:i+len(x),1]+=x*(1+min(0,pan)*.6)
def sweep(d,f0,f1,pk=.6):  # filtered noise whoosh
    t=tt(d); x=nz(d); o=np.zeros_like(x); K=24
    c=np.geomspace(f0,f1,K); w=len(t)/K
    for k,f in enumerate(c): 
        e=np.clip(1-abs(np.arange(len(t))/w-k-.5)/1.2,0,1); o+=bp(x,f*.75,min(f*1.35,20000))*e
    return o*np.where(t<d*pk,(t/(d*pk))**2,((d-t)/(d*(1-pk)))**1.5)
def slam(big=1):
    d=.55;t=tt(d); f=np.cumsum(48+110*np.exp(-t*28))/SR
    x=np.sin(2*np.pi*f)*np.exp(-t*9)*big + lp(nz(d),900)*np.exp(-t*45)*1.6
    for fr,dc,a in((820,22,.13),(1370,26,.10),(2210,32,.08),(3630,40,.05)): x+=a*np.sin(2*np.pi*fr*t)*np.exp(-t*dc)
    return x
def laser(d): 
    t=tt(d); f=np.cumsum(np.geomspace(500,1900,len(t)))/SR; return (np.sin(2*np.pi*f)*.25+sweep(d,700,6000,.75)/3)*np.sin(np.pi*t/d)**.7
def pencil(d):
    t=tt(d); x=bp(nz(d),2600,7500); e=np.zeros_like(t); p=0
    while p<d: 
        l=.05+rng.random()*.06; m=(t>=p)&(t<p+l); e[m]=np.sin(np.pi*(t[m]-p)/l)**.6*(.5+.5*rng.random()); p+=l+.012
    return x*e
def pop(f=520): t=tt(.13); return np.sin(2*np.pi*np.cumsum(f*(1+1.1*np.exp(-t*50)))/SR)*np.exp(-t*34)
def click(): t=tt(.05); return hp(nz(.05),1800)*np.exp(-t*180)+.6*np.sin(2*np.pi*1900*t)*np.exp(-t*130)
def drill(d):
    t=tt(d); r=np.clip(t/.09,0,1)*np.clip((d-t)/.14,0,1); f=np.cumsum(90+210*np.clip(t/.16,0,1)-120*np.clip((t-d+.14)/.14,0,1))/SR
    x=sum(np.sin(2*np.pi*f*k+k)/k for k in range(1,14)); return (bp(x,250,5200)+.35*bp(nz(d),1500,6000)*(1+.6*np.sin(2*np.pi*f*.5)))*r
def grind(d): t=tt(d); return (bp(nz(d),2800,9500)+.3*np.sin(2*np.pi*(1450*t)))*np.clip(t/.03,0,1)*np.exp(-t*4.5)
# events
for k,t,g,*p in EVENTS: put({'laser':lambda:laser(.6),'slam':lambda:slam(1.2),'sweep':lambda:sweep(.42,350,4200,.62),'drill':lambda:drill(.45),'grind':lambda:grind(.45),'click':click,'pop':lambda:pop(460),'pencil':lambda:pencil(.4)}[k](),t,g,p[0] if p else 0)
# space
ir=np.exp(-tt(.5)*11)*nz(.5); ir=lp(ir,5000); ir/=np.sqrt((ir**2).sum())
wet=np.stack([fftconvolve(fx[:,c],ir)[:len(fx)] for c in(0,1)],1); fx=fx+.13*wet
# voice
def v(c,a,b,out):
    f=SRC[c]; off=out-a
    r=subprocess.run(["ffmpeg","-v","error","-i",f,"-vn","-ac","1","-ar",str(SR),"-af","highpass=f=85,afftdn=nr=8:nf=-60","-f","f32le","-"],capture_output=True,check=True).stdout
    x=np.frombuffer(r,np.float32).astype(float)[int(a*SR):int(b*SR)].copy()
    act=x[abs(x)>.012]; x*=.12/np.sqrt((act**2).mean()); k=int(.03*SR); x[:k]*=np.linspace(0,1,k); x[-k*2:]*=np.linspace(1,0,k*2)
    i=int((a+off)*SR); vo[i:i+len(x)]+=x
for q in VOICE: v(*q)
def wr(p,x): 
    w=wave.open(p,"wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x,-1,1)*32767).astype("<i2").tobytes()); w.close()
wr("vo.wav",np.repeat(vo[:n,None],2,1)); 
env=lp(abs(vo[:n]),6); duck=1-.42*np.clip(env/.05,0,1); f=fx[:n]*duck[:,None]; f[-int(.25*SR):]*=np.linspace(1,0,int(.25*SR))[:,None]; wr("fx.wav",f)
