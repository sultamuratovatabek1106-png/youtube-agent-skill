import numpy as np,wave
from scipy.signal import butter,sosfilt,lfilter
R=44100;D=1400/30;N=int(R*D);rng=np.random.default_rng(7);o=np.zeros((N,2));rv=np.zeros((N,2))
T=lambda d:np.arange(int(R*d))/R
def add(x,t,g,p=0,wet=0):
    i=int(t*R);x=x[:max(0,N-i)]*g
    for b,k in((o,1),(rv,wet)):
        if k:b[i:i+len(x),0]+=x*k*(1-max(0,p));b[i:i+len(x),1]+=x*k*(1+min(0,p))
bp=lambda x,a,b,n=2:sosfilt(butter(n,[a,b],'band',fs=R,output='sos'),x)
hp=lambda x,a:sosfilt(butter(2,a,'high',fs=R,output='sos'),x)
nz=lambda d:rng.standard_normal(int(R*d))
nm=lambda x:x/(np.abs(x).max()+1e-9)
def gl(f0,f1,d,tau):t=T(d);return 2*np.pi*np.cumsum(f1+(f0-f1)*np.exp(-t/tau))/R
# «чпок» вниз 2 кГц -> 90 Гц, основной звук образца
def chirp(f=2000,d=.13):t=T(d);return nm(np.sin(gl(f,85,d,.017))*np.exp(-t*24)*np.minimum(1,t/.0015)+.25*hp(nz(d),5000)*np.exp(-t*160))
def tick(f=6500):t=T(.03);return nm(bp(nz(.03),f*.6,min(f*1.6,18000))*np.exp(-t*260))
def key(k=0):t=T(.07);return nm(bp(nz(.07),1800+250*(k%4),7500)*np.exp(-t*170)+.8*np.sin(2*np.pi*(165+12*(k%5))*t)*np.exp(-t*75)+.35*bp(nz(.07),3000,9000)*np.exp(-np.abs(t-.028)*420))
def ripple(n=4,st=.038):
    x=np.zeros(int(R*(n*st+.12)))
    for k in range(n):
        d=.05;t=T(d);y=np.sin(gl(480+90*k,2100+260*k,d,.03))*np.sin(np.pi*np.minimum(1,t/d))**1.3+.22*np.sin(gl(5200,12500,d,.02))*np.exp(-t*60);i=int(k*st*R);x[i:i+len(y)]+=y*(1-.1*k)
    return nm(x)
def sub(f=48,d=.7,k=5):t=T(d);return nm(np.tanh(2.2*np.sin(gl(170,f,d,.035))*np.exp(-t*k)*np.minimum(1,t/.002)))
def boom():
    t=T(.55);return nm(sub(46,.55,6)+.5*np.pad(chirp(1500,.13),(0,len(t)-int(R*.13)))+.16*bp(nz(.55),300,4000)*np.exp(-t*16))
def whoosh(d,a=350,b=5200,pk=.6):
    n=int(R*d);x=nz(d);e=np.linspace(0,1,n);env=np.where(e<pk,(e/pk)**2.4,((1-e)/(1-pk))**1.7);K=7;c=np.geomspace(a,b,K);y=np.zeros(n)
    for i,f in enumerate(c):y+=bp(x,f*.72,min(f*1.4,18000),1)*np.exp(-((e*(K-1)-i)/1.15)**2)*(f/a)**-.22
    return nm(y*env)
def riser(d):t=T(d);u=t/d;f=np.exp(np.linspace(np.log(500),np.log(2600),len(t)));ph=2*np.pi*np.cumsum(f)/R;return nm((bp(nz(d),700,9000)*.5+.35*np.sin(ph)+.25*np.sin(ph*1.503)+.12*np.sin(ph*3.01))*u**2.6)
def shim(d=1.1,f=2100):t=T(d);return nm(sum(a*np.sin(2*np.pi*f*m*t+i)*np.exp(-t*k) for i,(m,a,k) in enumerate([(1,1,4.5),(2.004,.5,5.5),(3.01,.22,8),(1.498,.3,5)]))*np.minimum(1,t/.004))
def glitch(n=6,f=5800):
    x=np.zeros(int(R*(n*.045+.05)))
    for k in range(n):
        t=T(.024);y=np.sign(np.sin(2*np.pi*f*(1 if k%3 else .5)*t))*.35+np.sin(2*np.pi*f*2.35*t)*.5;i=int(k*.045*R);x[i:i+len(y)]+=y*np.hanning(len(y))*(1-k/n*.6)
    return nm(x)
def dots(d=.7):t=T(d);g=(np.sin(2*np.pi*34*t)>.2);return nm(hp(nz(d),3500)*lfilter([.02],[1,-.98],g.astype(float))*np.sin(np.pi*t/d)**1.4)
C=lambda t,g=.2,f=2000,p=0:add(chirp(f),t,g,p,.12)
W=lambda t,g=.12,a=350,b=5200,d=.42,pk=.6,p=0:add(whoosh(d,a,b,pk),t,g,p,.2)
B=lambda t,g=.42:add(boom(),t,g,0,.1)
S=lambda t,g=.05,f=2100:add(shim(1.1,f),t,g,.15,.6)
RP=lambda t,g=.12,n=4,p=.2:add(ripple(n),t,g,p,.35)
G=lambda t,g=.05,n=6:add(glitch(n),t,g,-.2,.3)
K=lambda t,n,dt,g=.13:[add(key(k),t+k*dt+rng.uniform(-.006,.006),g*rng.uniform(.75,1),(-.25,.25)[k%2]) for k in range(n)]
def RI(hit,d=.45,g=.10,gap=.045):add(riser(d),hit-gap-d,g,0,.05)
def L(t,n,dt,g=.13,f=1500,df=70):[C(t+k*dt,g*rng.uniform(.8,1.1),f+df*k,(-.45,.45)[k%2]) for k in range(n)]
TK=lambda t,g=.12,f=6500,p=0:add(tick(f),t,g,p)
W(.34,.12,500,5600,.3,.5);B(.44,.34);L(.66,12,.034,.1);C(1.42,.14,1500);C(2.38,.12,1700);C(4.26,.12,1500);C(23.5,.14,1500);C(29.0,.14,1600);add(tick(5200),29.35,.1);C(33.34,.12,1400);W(42.4,.1);C(42.54,.14,1700)
W(2.22,.13,400,3500,.4,.4);C(2.4,.2);C(2.56,.13,1400);TK(2.64,.1)
W(3.06,.15,300,4800,.44);B(3.24,.3);W(4.1,.14,400,4200,.42);L(4.27,9,.034,.12)
W(5.52,.12,300,3800,.32);C(5.64,.24,1700);L(6.0,6,.085,.13,1700,110)
RI(6.25,.42,.11);B(6.25,.5);G(6.28,.05);S(6.3,.05);add(dots(),6.28,.045);[RP(6.98+k*.11,.075,2) for k in range(3)]
W(7.34,.15);[TK(7.55+k*.055*(1+k*.09),.13,4200+250*k) for k in range(6)];add(key(1),8.32,.3);C(8.33,.2,1300);add(key(2),8.94,.3);C(8.95,.22,1500)
RI(9.56,.3,.09);W(9.2,.1,3800,500,.36,.35);B(9.56,.45);G(9.6,.045);S(9.6,.05,1870);add(dots(),9.62,.045)
W(10.2,.12);C(10.32,.24,1700);L(10.42,8,.03,.06,2400,-90);L(11.0,5,.05,.15,1400,90);[RP(10.74+k*.16,.07,2,(-.3,.3)[k%2]) for k in range(3)];B(11.04,.22)
W(12.0,.15);C(12.32,.22);S(12.36,.03,1568);W(13.2,.11,500,5000,.28);B(13.36,.42);L(13.38,5,.035,.12);W(13.6,.06,200,1100,1.1,.6);RP(13.68,.09,3);RP(14.62,.09,3)
W(14.62,.16,350,5200,.38,.6,.3);W(15.26,.1);C(15.38,.22,1700);W(15.86,.1);C(15.98,.24,1900)
[C(15.45+(k/27)**.8*.82,.05+.0015*k,1500+k*60,(-.5,.5)[k%2]) for k in range(27)]
W(16.4,.15,4200,350,.7,.25);[TK(16.5+k*.05+k*k*.008,.13,3600+300*k) for k in range(8)];RI(16.95,.3,.09);B(16.95,.5);L(16.98,7,.03,.09);L(17.28,5,.03,.09);S(17.0,.045);W(17.86,.13)
C(18.08,.26,1700);L(18.38,5,.034,.13);add(key(1),19.08,.36);B(19.1,.34);W(19.06,.1,1200,7000,.22,.4);G(19.12,.05);add(dots(),19.12,.05)
W(19.4,.13);RP(19.74,.09,3);W(19.8,.05,300,3200,.86,.88);[TK(19.82+k*.052,.05,5000+k*160) for k in range(15)];S(20.62,.05,1760);C(20.62,.18);W(20.82,.11,4000,500,.34,.4)
W(21.26,.14,500,5600,.3,.5);B(21.36,.36);L(21.5,6,.034,.1);L(21.84,6,.034,.1)
W(22.02,.14);[TK(22.28+k*.055+k*k*.006,.13,3600+260*k) for k in range(9)];C(23.0,.22,1300)
RI(23.34,.34,.10);B(23.34,.48);G(23.38,.05);S(23.38,.055,1870);add(dots(),23.36,.05)
W(24.78,.13);C(24.98,.18,1400);L(25.02,7,.035,.10);L(25.36,6,.035,.10);RI(26.0,.42,.09);B(26.0,.38);RP(26.04,.12,4);S(26.06,.06,1568);S(26.16,.045,2349);W(26.42,.11,4000,500,.34,.4)
W(27.22,.12);B(27.52,.3);[TK(27.56+k*.05,.06,3000+200*k) for k in range(5)];W(27.76,.14);C(27.88,.2);W(28.8,.13)
C(28.98,.18);[add(key(k),29.05+k*.1,.08) for k in range(8)];W(29.84,.12,350,4600,.34,.6,-.4);C(29.98,.24,1700,-.4);C(30.1,.24,1800,.4);L(30.2,6,.06,.09,1500,80);L(30.78,8,.07,.09,1500,80)
RI(31.54,.34,.10);B(31.54,.52);L(31.52,6,.028,.08);[C(31.68+k*.085,.11,700,(-.3,.3)[k%2]) for k in range(7)];add(dots(),31.56,.045);W(32.6,.09,500,3600)
C(33.28,.24,1500);add(key(3),33.72,.3);B(33.76,.34);G(33.78,.045);S(33.8,.05,1870)
W(34.62,.14);W(34.74,.045,1200,8000,.4,.4)
for q in range(8):C(34.96+q*.045,.13+.012*q,1200+90*q,(-.4,.4)[q%2]);TK(34.985+q*.045,.07,5000+300*q)
W(35.36,.16,500,6500,.52,.5);S(35.62,.03,2637)
for i in range(8):TK(35.78+i*.032,.12,5200+300*i,(-.5,.5)[i%2]);C(35.785+i*.032,.05,2400+90*i,(-.5,.5)[i%2])
S(35.92,.045,1568);L(36.0,4,.04,.12);RI(36.3,.3,.08);W(36.1,.16,250,3800,.5,.62);L(36.32,6,.035,.11);B(36.42,.5);W(36.54,.05,2200,8500,.5,.5);C(36.7,.24,1500);add(key(1),36.86,.26);RP(36.9,.10,3);S(36.92,.045,2093)
W(37.36,.14);W(37.9,.11);C(38.02,.24,1700);K(39.14,4,.085,.2);K(40.3,2,.085,.2);K(39.42,10,.1,.07);C(40.32,.16,1300);W(40.9,.1);W(41.0,.06,250,3600,1.3,.92);[TK(41.05+k*.08,.035,4000+k*180) for k in range(15)];S(42.3,.05,1760)
C(42.5,.22,1500);[C(42.75+k*.23,.07,900) for k in range(5)];RI(44.12,.6,.07,.05);add(key(1),44.1,.4);B(44.14,.34);add(dots(.6),44.16,.05)
L(44.36,6,.035,.07);W(44.66,.13);B(44.9,.24);G(44.76,.05);L(44.98,8,.035,.06);W(45.0,.08);C(45.1,.2,1500);add(key(2),45.84,.36);RP(45.88,.13,4);S(45.92,.06,1760);S(46.0,.05,2637)
# короткая комната
ir=np.concatenate([nz(.55)[:,None],nz(.55)[:,None]],1)*np.exp(-T(.55)*11)[:,None];ir=np.apply_along_axis(lambda x:bp(x,350,7500,1),0,ir);ir/=np.sqrt((ir**2).sum(0))
from scipy.signal import fftconvolve
for c in(0,1):o[:,c]+=.55*fftconvolve(rv[:,c],ir[:,c])[:N]
print('peak',np.abs(o).max());o=np.tanh(o*1.05)
w=wave.open('sfx.wav','w');w.setparams((2,2,R,0,'NONE',''));w.writeframes((np.clip(o,-1,1)*32767).astype('<i2').tobytes());w.close()
