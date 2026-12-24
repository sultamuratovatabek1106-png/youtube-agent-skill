"""sfx.py ПРОЕКТ — синтезирует звуки по cues.json в sfx.wav. Чужие сэмплы не нужны.
Свои звуки: MG.cue(время, вид, громкость, {f:частота, p:панорама -1..1, n:номер}). Виды — таблица KIND."""
import json,sys,wave,numpy as np
from scipy.signal import butter,sosfilt,lfilter,fftconvolve
P=sys.argv[1];J=json.load(open(P+'/cues.json'));R=44100;N=int(round(R*J['dur']));rng=np.random.default_rng(7);o=np.zeros((N,2));rv=np.zeros((N,2))
T=lambda d:np.arange(int(R*d))/R
bp=lambda x,a,b,n=2:sosfilt(butter(n,[a,b],'band',fs=R,output='sos'),x)
hp=lambda x,a:sosfilt(butter(2,a,'high',fs=R,output='sos'),x)
nz=lambda d:rng.standard_normal(int(R*d))
nm=lambda x:x/(np.abs(x).max()+1e-9)
def add(x,t,g,p=0,wet=0):
    i=int(t*R)
    if i<0:x=x[-i:];i=0
    x=x[:max(0,N-i)]*g
    for b,k in((o,1),(rv,wet)):
        if k and len(x):b[i:i+len(x),0]+=x*k*(1-max(0,p));b[i:i+len(x),1]+=x*k*(1+min(0,p))
def gl(f0,f1,d,tau):t=T(d);return 2*np.pi*np.cumsum(f1+(f0-f1)*np.exp(-t/tau))/R
def chirp(f=2000,d=.13):t=T(d);return nm(np.sin(gl(f,85,d,.017))*np.exp(-t*24)*np.minimum(1,t/.0015)+.25*hp(nz(d),5000)*np.exp(-t*160))
def tick(f=6500):t=T(.03);return nm(bp(nz(.03),f*.6,min(f*1.6,18000))*np.exp(-t*260))
def key(k=0):t=T(.07);return nm(bp(nz(.07),1800+250*(k%4),7500)*np.exp(-t*170)+.8*np.sin(2*np.pi*(165+12*(k%5))*t)*np.exp(-t*75)+.35*bp(nz(.07),3000,9000)*np.exp(-np.abs(t-.028)*420))
def ripple(n=4,st=.038):
    x=np.zeros(int(R*(n*st+.12)))
    for k in range(n):
        d=.05;t=T(d);y=np.sin(gl(480+90*k,2100+260*k,d,.03))*np.sin(np.pi*np.minimum(1,t/d))**1.3+.22*np.sin(gl(5200,12500,d,.02))*np.exp(-t*60);i=int(k*st*R);x[i:i+len(y)]+=y*(1-.1*k)
    return nm(x)
def boom():
    t=T(.55);s=nm(np.tanh(2.2*np.sin(gl(170,46,.55,.035))*np.exp(-t*6)*np.minimum(1,t/.002)));c=chirp(1500);return nm(s+.5*np.pad(c,(0,len(t)-len(c)))+.16*bp(nz(.55),300,4000)*np.exp(-t*16))
def whoosh(d=.42,a=350,b=5200,pk=.6):
    n=int(R*d);x=nz(d);e=np.linspace(0,1,n);env=np.where(e<pk,(e/pk)**2.4,((1-e)/(1-pk))**1.7);K=7;y=np.zeros(n)
    for i,f in enumerate(np.geomspace(a,b,K)):y+=bp(x,f*.72,min(f*1.4,18000),1)*np.exp(-((e*(K-1)-i)/1.15)**2)*(f/a)**-.22
    return nm(y*env)
def riser(d=.42):t=T(d);u=t/d;ph=2*np.pi*np.cumsum(np.geomspace(500,2600,len(t)))/R;return nm((bp(nz(d),700,9000)*.5+.35*np.sin(ph)+.25*np.sin(ph*1.503)+.12*np.sin(ph*3.01))*u**2.6)
def shim(f=2100,d=1.1):t=T(d);return nm(sum(a*np.sin(2*np.pi*f*m*t+i)*np.exp(-t*k) for i,(m,a,k) in enumerate([(1,1,4.5),(2.004,.5,5.5),(3.01,.22,8),(1.498,.3,5)]))*np.minimum(1,t/.004))
def glitch(n=6,f=5800):
    x=np.zeros(int(R*(n*.045+.05)))
    for k in range(n):t=T(.024);y=np.sign(np.sin(2*np.pi*f*(1 if k%3 else .5)*t))*.35+np.sin(2*np.pi*f*2.35*t)*.5;i=int(k*.045*R);x[i:i+len(y)]+=y*np.hanning(len(y))*(1-k/n*.6)
    return nm(x)
def dots(d=.7):t=T(d);g=np.sin(2*np.pi*34*t)>.2;return nm(hp(nz(d),3500)*lfilter([.02],[1,-.98],g.astype(float))*np.sin(np.pi*t/d)**1.4)
def pop(f=620):t=T(.11);return nm(np.sin(2*np.pi*np.cumsum(f*(.55+1.5*np.minimum(1,t/.05)))/R)*np.exp(-t*42)*np.minimum(1,t/.002))
def click():t=T(.09);return nm(bp(nz(.09),1500,8000)*(np.exp(-t*420)+.55*np.exp(-np.abs(t-.045)*520))+.5*np.sin(2*np.pi*310*t)*np.exp(-t*130))
def bell(f=1318):
    x=np.zeros(int(R*1.1))
    for k,m in enumerate((1,1.335)):t=T(1.1-k*.11);x[int(k*.11*R):][:len(t)]+=sum(a*np.sin(2*np.pi*f*m*h*t)*np.exp(-t*d) for h,a,d in((1,1,6),(2.76,.3,11),(5.4,.12,20)))*np.minimum(1,t/.003)
    return nm(x)
def scroll(f=1600):t=T(.035);return nm(np.sin(2*np.pi*f*t)*np.exp(-t*190)+.5*bp(nz(.035),2500,9000)*np.exp(-t*300))
# вид: (звук, базовая громкость, посыл в «комнату», сдвиг начала)
KIND={'chirp':(lambda c:chirp(c.get('f',2000)),.22,.12,0),'tick':(lambda c:tick(c.get('f',5200)),.12,0,0),'key':(lambda c:key(c.get('n',0)),.17,0,0),
 'ripple':(lambda c:ripple(c.get('n',4)),.11,.35,0),'boom':(lambda c:boom(),.48,.1,0),'whoosh':(lambda c:whoosh(),.14,.2,-.12),
 'riser':(lambda c:riser(),.10,.05,-.465),   # кончается за 45 мс до удара: эта тишина и делает удар сильным
 'shimmer':(lambda c:shim(c.get('f',2100)),.05,.6,0),'glitch':(lambda c:glitch(),.05,.3,0),'dots':(lambda c:dots(),.05,0,0),
 'pop':(lambda c:pop(c.get('f',620)),.17,.08,0),'click':(lambda c:click(),.13,.04,0),'bell':(lambda c:bell(c.get('f',1318)),.06,.5,0),'scroll':(lambda c:scroll(c.get('f',1600)),.05,0,0)}
for c in J['cues']:
    if c['k'] not in KIND:sys.exit(f"неизвестный звук: {c['k']}; есть: {', '.join(KIND)}")
    f,g,w,dt=KIND[c['k']];add(f(c),c['t']+dt,g*c.get('g',1)*rng.uniform(.9,1.05),c.get('p',0),w)
n=np.random.default_rng(3).standard_normal((int(R*.55),2))*np.exp(-T(.55)*11)[:,None]
for c in(0,1):x=bp(n[:,c],350,7500,1);o[:,c]+=.55*fftconvolve(rv[:,c],x/np.sqrt((x**2).sum()))[:N]
o[:int(max(0,J.get('mute',0)-.1)*R)]=0         # под нетронутым началом исходника ничего не добавляем
o=np.tanh(o*1.05);w=wave.open(P+'/sfx.wav','w');w.setparams((2,2,R,0,'NONE',''));w.writeframes((o.clip(-1,1)*32767).astype('<i2').tobytes());w.close()
print(f"звуков {len(J['cues'])}, пик {np.abs(o).max():.2f}")
