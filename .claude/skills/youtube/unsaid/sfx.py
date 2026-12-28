# Sound library of the UNSAID shorts: every sound is synthesised here. P(kind, frame, gain_dB, pan, sound) puts one event.
import json,wave
import numpy as np
from scipy.signal import lfilter
SR=48000;N=425;ev=[];rng=np.random.default_rng(7);n0=int(N/30*SR);A=np.zeros((n0+SR,2))
T=lambda n:np.arange(int(n))/SR
env=lambda n,a,d:np.minimum(1,T(n)/max(a,1e-4))*np.exp(-T(n)/d)
def lp(x,fc): a=1-np.exp(-2*np.pi*fc/SR); return lfilter([a],[1,a-1],x)
bp=lambda x,lo,hi:lp(x,hi)-lp(x,lo)
nz=lambda n:rng.standard_normal(int(n))
def boom(f0,f1,fr,tail):
    n=int(SR*(tail+.1));x=T(n);ph=2*np.pi*np.cumsum(np.maximum(f1,f0*np.exp(np.log(f1/f0)/(fr/30)*x)))/SR
    return np.tanh(1.4*(np.sin(ph)*env(n,.001,tail)+.25*np.sin(2*ph)*env(n,.001,tail*.4)+bp(nz(n),800,4000)*env(n,.0005,.006)*.6))*.8
def cloth(fr): n=int(SR*fr/30); return bp(nz(n),900,6000)*np.sin(np.pi*np.linspace(0,1,n))**2*.7
def click(): n=int(SR*.08); return bp(nz(n),1500,9000)*env(n,.0002,.012)+np.sin(2*np.pi*2200*T(n))*env(n,.0002,.02)*.5+np.sin(2*np.pi*180*T(n))*env(n,.001,.025)*.6
def tap(): n=int(SR*.03); return (bp(nz(n),2500,8000)*env(n,.0002,.004)+np.sin(2*np.pi*1400*T(n))*env(n,.0002,.006)*.4)*.8
def bell(f,d): x=T(SR*.9); return sum(a*np.sin(2*np.pi*f*r*x)*np.exp(-x/(d*q)) for r,a,q in[(1,.6,1),(2.01,.22,.6),(3.98,.10,.3)])*np.minimum(1,x/.002)
def ding(): a=bell(1318.5,.22);b=bell(1975.5,.38);k=int(.075*SR);o=np.zeros(len(a)+k);o[:len(a)]+=a*.7;o[k:]+=b;return o*.8
def blip(): n=int(SR*.09); return np.sin(2*np.pi*2700*T(n))*np.sin(np.pi*np.linspace(0,1,n))**1.2*.45
def fly(fr,up=True): n=int(SR*fr/30);x=np.linspace(0,1,n);f=(420+520*x) if up else (940-420*x); return bp(nz(n),700,5200)*np.sin(np.pi*x)**1.4*.55+np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*x)**2*.10
def step(): n=int(SR*.16);x=T(n); return np.sin(2*np.pi*np.cumsum(70+70*np.exp(-x/.015))/SR)*env(n,.001,.045)+bp(nz(n),300,2600)*env(n,.001,.018)*.7
def creak(fr): n=int(SR*fr/30);x=np.linspace(0,1,n);g=(np.mod(np.cumsum(38+26*np.sin(np.pi*x))/SR,1)<.12)*1.0; return bp(g*nz(n)*.6+np.diff(g,prepend=0),500,2600)*np.sin(np.pi*x)**.7*1.1
def lampc(): a=click();n=int(SR*.12);c=np.zeros(n);c[:len(a)]+=a;k=int(.028*SR);c[k:k+len(a)]+=a[:n-k]*.45;return c
def P(kind,f,g,pan,s):
    i=int(round(f/30*SR));m=min(len(s),len(A)-i);v=10**(g/20)*1.414
    A[i:i+m,0]+=s[:m]*v*np.cos((pan+1)*np.pi/4);A[i:i+m,1]+=s[:m]*v*np.sin((pan+1)*np.pi/4);ev.append(dict(t_sec=round(f/30,4),kind=kind,gain=g,pan=pan))
def ringt(d=1.):
    n=int(SR*.75);o=np.zeros(n);x=T(n)
    for j,fq in enumerate((1318.5,1661.2,1975.5)):
        k=int(j*.075*SR);y=x[:n-k];o[k:]+=(np.sin(2*np.pi*fq*y)+.3*np.sin(2*np.pi*3.93*fq*y)*np.exp(-y/.03))*np.minimum(1,y/.002)*np.exp(-y/(.13+.10*(j==2)))
    return lp(o,5200)*np.minimum(1,(x[-1]-x)/.1)*.4
def buzz(fr=9): n=int(SR*fr/30);x=T(n);q=np.sign(np.sin(2*np.pi*158*x)); return (lp(q*.5,900)+bp(nz(n),200,900)*.35*(q>0))*np.minimum(1,x/.012)*np.clip((x[-1]-x)/.03,0,1)*.6
def warm(notes,d=.45,sp=.05):
    n=int(SR*2.6);o=np.zeros(n);x=T(n)
    for j,fq in enumerate(notes):
        k=int(j*sp*SR);y=x[:n-k];o[k:]+=(np.sin(2*np.pi*fq*y)+.25*np.sin(2*np.pi*2.0*fq*y)*np.exp(-y/(d*.4)))*np.minimum(1,y/.004)*np.exp(-y/d)
    return o*np.minimum(1,(x[-1]-x)/.3)*.30
def whoosh(fr): n=int(SR*fr/30);x=np.linspace(0,1,n); return bp(nz(n),350,3200)*np.sin(np.pi*x**.8)**2*.9
def tick(p=1.): n=int(SR*.035); return (bp(nz(n),1800,6000)*env(n,.0002,.004)+np.sin(2*np.pi*2100*p*T(n))*env(n,.0002,.008)*.5)*.7
def soft(): return boom(120,58,6,.10)*.7
def put(): return tap_()+boom(210,95,3,.05)[:int(SR*.1)]*.5
def tap_(): n=int(SR*.1);o=np.zeros(n);q=click();o[:len(q)]=q*.8;return o
def star(notes,d=.45,sp=.05):
    n=int(SR*(1.9 if d>.6 else 1.1));o=np.zeros(n);x=T(n)
    for j,f in enumerate(notes):
        k=int(j*sp*SR);y=x[:n-k]; o[k:]+=(np.sin(2*np.pi*f*y)+.28*np.sin(2*np.pi*2.76*f*y)*np.exp(-y/(d*.35))+.12*np.sin(2*np.pi*5.4*f*y)*np.exp(-y/(d*.12)))*np.minimum(1,y/.003)*np.exp(-y/d)
    return o*np.minimum(1,(x[-1]-x)/.15)*.32
def pencil(): n=int(SR*.2);x=np.linspace(0,1,n); return bp(nz(n),2600,7500)*np.sin(np.pi*x)**.5*(.7+.3*np.sin(2*np.pi*70*T(n)))*.35
def creakd(fr): n=int(SR*fr/30);x=np.linspace(0,1,n);ph=np.cumsum(55+45*np.sin(np.pi*x)**2+8*np.sin(2*np.pi*3*x))/SR; g=(np.mod(ph,1)<.1)*1.; return bp(g*nz(n)*.5+np.diff(g,prepend=0),450,2400)*np.sin(np.pi*x)**.6
def zipr(): n=int(SR*.16);x=np.linspace(0,1,n); return bp(nz(n)*(np.mod(np.cumsum(90+110*x)/SR,1)<.35),1500,7000)*np.sin(np.pi*x)**.5*.5
def finish():
    o=A[:n0];o=o/np.abs(o).max()*.89
    o[-int(.4*SR):]*=np.cos(np.linspace(0,np.pi/2,int(.4*SR)))[:,None]
    w=wave.open('out/stem.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((o*32767).astype(np.int16).tobytes());w.close()
    json.dump(dict(fps=30,duration_sec=N/30,sfx=ev),open('timeline.json','w'));
