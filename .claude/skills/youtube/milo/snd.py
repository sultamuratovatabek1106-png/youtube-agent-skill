import numpy as np,scipy.io.wavfile as wf,scipy.signal as ss,json,ast,re
from film import CUT,VO,V,env
SR=48000; DUR=CUT[-1]; N=int(DUR*SR); rg=np.random.default_rng(5)
B={k:np.zeros((N+SR*4,2)) for k in('voice','sfx','mus','verb')}
def T(d): return np.arange(int(d*SR))/SR
def put(b,t,x,g=1.,pan=0.,rev=0.):
    n=int(t*SR); x=np.asarray(x); l,r=np.cos((pan+1)*np.pi/4)*1.414*g,np.sin((pan+1)*np.pi/4)*1.414*g
    e=min(len(x),len(B[b])-n)
    if e<=0:return
    B[b][n:n+e,0]+=x[:e]*l; B[b][n:n+e,1]+=x[:e]*r
    if rev: B['verb'][n:n+e]+=x[:e,None]*g*rev
def nz(n): return rg.standard_normal(n)
def bp(x,a,b,o=2): return ss.sosfilt(ss.butter(o,[a,b],'band',fs=SR,output='sos'),x)
def lp(x,a,o=2): return ss.sosfilt(ss.butter(o,a,fs=SR,output='sos'),x)
def ed(x,a=.002,r=.02):
    n,m=int(a*SR),int(r*SR); x=x.copy(); x[:n]*=np.linspace(0,1,n); x[-m:]*=np.linspace(1,0,m); return x
def f(m): return 440*2**((m-69)/12)
def bell(m,d=.5,g=1): x=T(d*2.2); q=f(m); return ed((np.sin(2*np.pi*q*x)+.35*np.sin(2*np.pi*2*q*x)*np.exp(-x/(d*.4))+.12*np.sin(2*np.pi*5.4*q*x)*np.exp(-x/(d*.1)))*np.exp(-x/d))*.4*g
def piano(m,d=1.6,v=1.): 
    x=T(d*1.6); q=f(m); o=sum(np.sin(2*np.pi*q*k*(1+.0004*k*k)*x)*np.exp(-x*(1.1+.7*k)/d)/k**1.5 for k in range(1,8)); return ed(o*np.minimum(1,x/.004),.001,.1)*.4*v
def pluck(m,d=.9):
    p=int(SR/f(m)); n=int(d*SR); b=lp(nz(p),5200); y=np.zeros(n); y[:p]=b
    a=np.zeros(p+2); a[0]=1; a[p]=-.4965; a[p+1]=-.4965; x=np.zeros(n); x[:p]=b; return ed(ss.lfilter([1],a,x),.001,.08)*.35
def whoosh(d=.32,a=400,b=3600): n=int(d*SR); u=np.linspace(0,1,n); return bp(nz(n),a,b)*np.sin(np.pi*u**.7)**2*.5
def thud(d=.4,a=130,b=42): x=T(d); ph=2*np.pi*np.cumsum(b+(a-b)*np.exp(-x*22))/SR; return ed(np.sin(ph)*np.exp(-x/(d*.28)))*.9
def crash(d=.9,lo=300,hi=7000): x=T(d); return ed(bp(nz(len(x)),lo,hi)*(np.exp(-x/.05)+.35*np.exp(-x/.22)))*.6
def metal(d=1.): x=T(d); return ed(sum(np.sin(2*np.pi*q*x+i)*np.exp(-x/(.10+.3/(i+1))) for i,q in enumerate((211,347,523,811,1277,1933,2741)))*.16)
def click(q=2400,d=.03): x=T(d); return ed(np.sin(2*np.pi*q*x)*np.exp(-x/.006)+bp(nz(len(x)),1500,7000)*np.exp(-x/.004)*.6,.0005,.005)*.5
def pop_(q=520): x=T(.12); return ed(np.sin(2*np.pi*np.cumsum(q*(1+1.4*x/.12))/SR)*np.exp(-x/.035))*.6
def cloth(d=.25): n=int(d*SR); u=np.linspace(0,1,n); return bp(nz(n),500,3500)*np.sin(np.pi*u)**1.3*.28
def step(): x=T(.12); return ed(lp(nz(len(x)),900)*np.exp(-x/.018)*1.4+np.sin(2*np.pi*90*x)*np.exp(-x/.03)*.5)*.6
c=CUT
from film import RW,left
for i in V:
    sr,a=wf.read(f'a/{i}.wav'); a=ss.resample_poly(a,2,1); a=ss.sosfilt(ss.butter(2,75,'high',fs=SR,output='sos'),a)
    if i=='o1': a=bp(a,350,4200)*1.25
    put('voice',VO[i],a,1.08 if i[0]=='m' else 1,.15 if i=='w1' else 0,.05)
s=lambda t,x,g=1,p=0,r=.08: put('sfx',t,x,g,p,r)
def tape(d):
    x=T(d); u=x/d; fq=420+1500*u+260*np.sin(2*np.pi*17*x); ph=2*np.pi*np.cumsum(fq)/SR; o=np.sin(ph)*.35+ss.square(ph*.5)*.10; o=o*(.6+.4*np.sign(np.sin(2*np.pi*23*x)))+bp(nz(len(x)),1200,6500)*.12*(1+.5*np.sin(2*np.pi*30*x)); return ed(o,.01,.03)*.55
def clunk(): return thud(.14,220,90)*.7+np.pad(click(1800,.03),(0,int(.14*SR)-int(.03*SR)))*.8
def splash(d=.4): x=T(d); return ed((bp(nz(len(x)),250,3200)*np.exp(-x/.06)+lp(nz(len(x)),600)*np.exp(-x/.09)*1.6))*.55
for a,b in RW:
    s(a,tape(b-a),.62 if b-a>.3 else .5,0,.1); s(a-.02,clunk(),.55); s(b-.02,clunk(),.6)
# 1 pizza
s(0,whoosh(.4,300,2600),.7,.3); T0=(.72-.30)/.92; s(T0,splash(.45),1.15,.35,.1); s(T0,thud(.3,150,60),.6,.35)
for k in range(5): s(T0+.12+k*.07,pop_(rg.uniform(300,520)),.12,rg.uniform(0,.6))
s(2.0,bell(83,.4),.35,.3); s(2.12,bell(88,.5),.3,.3)
for k in(1,2,3): s(c[k]-.08,whoosh(.32,300,4200),.8)
# 2 waiter
s(c[1]+.12,bell(95,.5),.25,.4,.3); s(c[1]+1.98,ed(np.concatenate([ss.sawtooth(2*np.pi*np.cumsum(np.linspace(900,120,int(.28*SR)))/SR)*bp(nz(int(.28*SR)),400,5000)])*.5,.005,.05),.8); s(c[1]+2.0,thud(.5,90,45),.8)
for k in range(3): x=T(.10); s(c[1]+2.3+k*.17,ed(np.sin(2*np.pi*4300*x)*(.5+.5*np.sin(2*np.pi*46*x)))*.10,.8,-.4,.3)
s(c[1]+3.5,bell(84,.3),.3); s(c[1]+3.6,bell(91,.4),.3)
# 3 game
def chip(ns,st,g=.10):
    o=np.zeros(int((len(ns)*st+.1)*SR))
    for i,m_ in enumerate(ns): x=T(st*1.15); n0=int(i*st*SR); o[n0:n0+len(x)]+=ss.square(2*np.pi*f(m_)*x,.25)*np.exp(-x/(st*1.2))
    return ed(lp(o,6000),.002,.02)*g
for q in(0,.72,1.10,1.42,1.72): s(c[2]+q+.02,chip([64,60,55],.07),.8 if q<1 else .6)
for k in range(14): s(c[2]+.1+k*.135,click(rg.uniform(1500,2600)),.13,rg.uniform(-.3,.3))
s(c[2]+2.0,chip([72,76,79,84,79,84],.085,.13),1.,0,.25); s(c[2]+2.0,crash(.7,2500,11000),.4)
x=T(1.5); s(c[2]+2.05,ed(bp(nz(len(x)),700,3800)*np.minimum(1,x/.2)*np.exp(-x/.7)*.10,.05,.2),.9)
# 4 montage
t=c[3]; s(t+.12,pop_(620),.8,.2); s(t+.42,bell(79,.25),.4); s(t+.52,thud(.35,170,70),.8); s(t+.52,pop_(240),.8,-.2)
t=c[4]; s(t+.04,whoosh(.28,500,3000),.5,.2); s(t+.34,splash(.35),.95,.4)
t=c[5]; x=T(.28); s(t+.05,ed(np.sin(2*np.pi*np.cumsum(500+2600*x)/SR)*.22),.8); s(t+.36,thud(.45,140,45),1.1,-.1,.15); s(t+.36,crash(.3,300,4000),.4)
for k in range(8): s(c[6]+.02+k*.117,bell(88-k*2,.12),.28,0,.1)
s(16.0,thud(.7,110,40),.45,0,.2); s(16.68,thud(.9,110,34),.9,0,.35); s(16.68,bell(52,1.4),.45,0,.5)
# 5 call
def ringt():
    o=np.zeros(int(.5*SR))
    for k in range(5): x=T(.085); n0=int(k*.095*SR); o[n0:n0+len(x)]+=np.sin(2*np.pi*(f(88) if k%2 else f(84))*x)*np.exp(-x/.09)
    return ed(o)*.28
def buzz(d=.35): x=T(d); return ed(ss.square(2*np.pi*155*x)*.10+lp(nz(len(x)),300)*.2,.02,.05)
t=c[7]
for q in(.15,.6): s(t+q,ringt()[:int(.38*SR)]*np.linspace(1,.4,int(.38*SR)),.75,.2,.2); s(t+q,buzz(),.5,.2)
s(t+1.0,click(1200,.05),.7); s(t+3.98,click(700,.06),1.1); s(t+4.0,thud(.2,120,70),.5)
for k in range(2): x=T(.16); s(t+4.12+k*.24,ed(np.sin(2*np.pi*425*x),.01,.03)*.10,.8,.2)
# 6 countdown
from film import P0,P1
t=c[8]; s(t,whoosh(.35,300,2400),.45,.4)
for k in range(10):
    q=t+P0+k*(P1-P0)/10; h=k/9; s(q,click(2300+500*(k%2),.03),.55+.45*h,0,.25); s(q+(P1-P0)/20,click(1700,.03),.25+.35*h,0,.25)
    if k>2: s(q,thud(.22,75,48),.35+.55*h,0,.1); s(q+.13,thud(.18,65,44),.22+.35*h,0,.1)
n=int(1.5*SR); u=np.linspace(0,1,n); s(t+3.55,ed(bp(nz(n),300,2200)*u**2.2*.22+np.sin(2*np.pi*np.cumsum(120+260*u**2)/SR)*u**2*.12,.05,.01),.9)
s(c[9]-.03,thud(.6,120,40),1.,0,.2); s(c[9]-.03,clunk(),1.)
# 7
t=c[9]+.95; s(t+.02,ringt()[:int(.36*SR)],.75,.2,.2); s(t+.02,buzz(.3),.5,.2); s(t+.40,click(1200,.05),.8); s(t+.45,bell(84,.9),.22,0,.5)
# 8
t=c[10]; s(t,whoosh(.35,300,2000),.35,.4); n=int(1.4*SR); u=np.linspace(0,1,n); s(t+1.2,ed(bp(nz(n),1800,9000)*np.sin(np.pi*u)**2*.05,.1,.2),.9,0,.5)
for k in range(8): s(t+2.3+k*.45,pop_(620+50*k),.12,(-.5,.5)[k%2]); s(t+2.3+k*.45,bell(88+[0,3,7,5,0,8,3,7][k],.3),.05,(-.5,.5)[k%2],.4)
# music
def m(t,x,g,p=0,r=.12): put('mus',t,x,g,p,r)
bt=60/124/2; pr=[(60,64,67),(65,69,72),(57,60,64),(67,71,74)]; pat=[0,2,1,2,0,1,2,1]; END=15.95
k=0
while k*bt<END-.05:
    t=k*bt; k+=1
    if any(a-.05<=t<b for a,b in RW if b-a>.3) or 5.95<t<6.85: continue
    j=k-1; ch=pr[(j//8)%4]; lift=0 if t<c[1] else 1 if t<c[2] else 2
    m(t,pluck(ch[pat[j%8]]+12,.45),.30,(-.35,.35)[j%2])
    if j%4==0: m(t,pluck(ch[0]-12,.8),.62); m(t,thud(.2,110,50),.35,0,0)
    if j%8 in(0,3,6): m(t,pluck(ch[2]+12,.6),.22,.2)
    if j%2: n=int(.05*SR); m(t,ed(bp(nz(n),5000,12000)*np.exp(-np.arange(n)/SR/.012))*.22,.5,.3,0)
    if lift and j%4==2: x=T(.15); m(t,ed(bp(nz(len(x)),900,6000)*np.exp(-x/.03))*.35,.45,0,.2)
for q,ns in((17.2,(57,64)),(18.1,(60,)),(19.0,(53,60)),(19.9,(64,)),(20.8,(55,62)),(22.0,(57,)),(23.0,(64,)),(24.0,(60,))):
    for z in ns: m(q,piano(z,2.2),.22,0,.5)
t=28.05
for j,(q,ns) in enumerate(((0,(48,64,67)),(1.55,(45,60,64,69)),(3.1,(41,60,65,69)),(4.65,(43,62,67,71)),(6.2,(48,64,67,72)))):
    for i,z in enumerate(ns): m(t+q+i*.07,piano(z,3.),.17,(i-1.5)*.2,.5)
    x=T(2.3); pad=sum(np.sin(2*np.pi*f(z)*(1+d)*x) for z in ns for d in(-.002,.002))*np.sin(np.pi*x/2.3)**.8*.035; m(t+q,pad,.45,0,.2)
    if j<4:
        for i in range(4): m(t+q+.38+i*.38,piano(ns[1+(i%2)]+12,1.2),.09,.3*(-1)**i,.5)
# reverb
L=int(1.7*SR); ir=np.stack([lp(nz(L),4500)*np.exp(-np.arange(L)/SR/.38) for _ in(0,1)],1); ir[:int(.012*SR)]=0; ir/=np.sqrt((ir**2).sum(0))
vb=np.stack([ss.fftconvolve(B['verb'][:,i],ir[:,i])[:len(B['verb'])] for i in(0,1)],1)
v=B['voice']; e=np.abs(v).max(1); e=ss.sosfiltfilt(ss.butter(1,5,fs=SR,output='sos'),np.minimum(1,__import__("scipy.ndimage").ndimage.maximum_filter1d(e,4800))); e=np.clip(e/.35,0,1)
mus=B['mus']*(.34*(1-.5*e))[:,None]; sfx=B['sfx']*(.56*(1-.55*e))[:,None]
o=(v+mus+sfx+vb*.4)[:N]; n=int(.35*SR); o[-n:]*=np.linspace(1,0,n)[:,None]
def db(x): return round(20*np.log10(np.sqrt((x**2).mean())+1e-9),1)
print('voice',db(v[:N]),'music',db(mus[:N]),'sfx',db(sfx[:N])); 
for i in V:
    a,b=int(VO[i]*SR),int((VO[i]+V[i]['dur'])*SR); print(i,'voice-over-rest dB',round(db(v[a:b])-db((mus+sfx+vb*.4)[a:b]),1),end=' | ')
wf.write('mix_raw.wav',SR,(o/np.abs(o).max()*.9).astype(np.float32))
