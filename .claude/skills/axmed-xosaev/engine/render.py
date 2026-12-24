"""render.py: кадры ролика в стиле «Ахмед Хосаев». Что и когда показать, написано в plan.py, вид здесь: его не менять.
  python3 render.py p 20 128 400        кадры в prev/
  python3 render.py track               посчитать положение головы (после prep.py, сам при первом кадре)
  python3 render.py 0 200               кусок ролика out/c_00000.mp4 (весь ролик собирает build.sh)"""
from plan import *
from broll import B
FULLS=[k for k,v in B.items() if v[5]=='full']
import numpy as np,cv2,os,sys,subprocess
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont,ImageFilter
cv2.setNumThreads(1)
W,H=1080,1920; IN=S+'fonts/InterDisplay-%s.otf'; AN=S+'fonts/Anton.ttf'
GOLD=(255,205,110)
font=lru_cache(None)(lambda p,s:ImageFont.truetype(p,s))
cl=lambda x:max(0.,min(1.,x)); ease=lambda x:1-(1-cl(x))**3
def back(x): x=cl(x)-1; return 1+2.2*x**3+1.2*x**2
yy=np.arange(H,dtype=np.float32)[:,None]; xx=np.arange(W,dtype=np.float32)[None]
VIG=np.clip(1-.34*np.clip((((xx-540)/760)**2+((yy-820)/1250)**2),0,1.6),.25,1)*(1-.5*np.clip((yy-1230)/690,0,1)**.9)*(1-.22*np.clip((260-yy)/260,0,1))
VIG=VIG[...,None].astype(np.float32)
BAND=(np.exp(-((yy-1112)/95)**2)*np.exp(-((xx-540)/420)**4))[...,None].astype(np.float32)
def pm(im): a=np.asarray(im.convert('RGBA'),np.float32); a=a.copy(); a[...,:3]*=a[...,3:]/255; return a   # RGB premult 0..255
def blit(d,s,x,y,op=1.):
    x=int(round(x));y=int(round(y));h,w=s.shape[:2]
    x0,y0,x1,y1=max(x,0),max(y,0),min(x+w,W),min(y+h,H)
    if x0>=x1 or y0>=y1 or op<=0: return
    q=s[y0-y:y1-y,x0-x:x1-x]*op; r=d[y0:y1,x0:x1]; r*=1-q[...,3:]/255; r+=q[...,:3]
def scaled(s,kx,ky=None):
    ky=ky or kx
    if abs(kx-1)<.004 and abs(ky-1)<.004: return s
    return cv2.resize(s,(max(1,round(s.shape[1]*kx)),max(1,round(s.shape[0]*ky))),interpolation=cv2.INTER_LINEAR if kx>.6 else cv2.INTER_AREA)
# ---- titles
CAPH=250; TOPY=203
@lru_cache(256)
def word(t,gold):
    f=font(AN,300); capt=f.getbbox('H'); b=f.getbbox(t); P=60
    im=Image.new('RGBA',(b[2]-b[0]+2*P,460+2*P)); ch=capt[3]-capt[1]; y=P+90-capt[1]
    m=Image.new('L',im.size); ImageDraw.Draw(m).text((P-b[0],y),t,font=f,fill=255)
    g=np.zeros((im.size[1],im.size[0],4),np.uint8); k=np.clip((np.arange(im.size[1])-P-90)/ch,0,1)[:,None]
    c0,c1=((255,226,150),(236,164,52)) if gold else ((255,255,255),(226,226,230))
    for i in range(3): g[...,i]=(c0[i]*(1-k)+c1[i]*k)
    g[...,3]=np.asarray(m)
    sh=np.asarray(m.filter(ImageFilter.GaussianBlur(14)),np.float32)*.55
    a=pm(Image.fromarray(g)); a[...,3]=a[...,3]+sh*(1-a[...,3]/255)
    return a,b[2]-b[0],ch,P   # sprite, ink width, cap height, padding ; cap top at P+90
def layout(t):
    ws=[w for _,w in t['w']]; inks=[word(w,t.get('gold'))[1] for w in ws]; gap=0 if t.get('roll') else 62
    tot=sum(inks)+gap*(len(ws)-1); ky=CAPH/word(ws[0],t.get('gold'))[2]
    target=min(900,max(tot*ky*1.12,t.get('minw',660))); kx=target/tot
    x=540-target/2; o=[]
    for i in inks: o.append((x,kx,ky)); x+=(i+gap)*kx
    return o
LAY=[layout(t) for t in TIT]
def titles(d,f):
    for t,l in zip(TIT,LAY):
        s0=min(t['w'][0][0],t.get('plate',9999))
        if not s0<=f<t['e']+0: continue
        out=cl((t['e']-f)/5) if t['e']<TOTAL else 1
        if t.get('plate') is not None:
            k=ease((f-t['plate'])/9); x1=540-478; w=int(956*k)
            if w>4: blit(d,plate()[:,:w+20],x1,TOPY-34,out)
        if t.get('taxi') and f>=t['w'][0][0]:
            k=.6+.4*back((f-t['w'][0][0]+1)/7); p=scaled(taxiplate(),k); blit(d,p,540-p.shape[1]/2,TOPY+125-p.shape[0]/2,out)
        sq=1.
        if t.get('squeeze'): sq=1-.27*ease((f-t['squeeze'])/14)
        for (fs,w),(x,kx,ky) in zip(t['w'],l):
            if f<fs: continue
            if t.get('roll') and w.rstrip('%').isdigit():
                a,b,r0,r1=t['roll']; w=str(round(a+(b-a)*ease((f-r0)/(r1-r0))))+'%'*w.endswith('%')
            p=(f-fs+1)/6; s,ink,ch,P=word(w,1 if t.get('gold') else None)
            if t.get('taxi'): s=s.copy(); s[...,:3]=s[...,3:]*.07; 
            e=1+.22*(1-ease(p)); q=scaled(s,kx*e*sq,ky*e)
            if p<1: q=cv2.GaussianBlur(q,(0,0),1+15*(1-ease(p)))
            cx=540+(x+ink*kx/2-540)*sq; cyc=TOPY+CAPH/2
            blit(d,q,cx-q.shape[1]/2,cyc-(P+90+ch/2)*ky*e,cl(p*1.4)*out)
        if t.get('line'):                                   # полоса под процентом
            k=ease((f-t['w'][0][0])/22); y=TOPY+CAPH+34; d[y:y+12,150:930]*=.45; x=150+int(780*t['line']*k); d[y:y+12,150:x]=GOLD
        if t.get('side'):                                   # мелкая строка слева и справа от головы
            for s,x in zip(t['side'],(205,875)):
                q=sidetext(s); k=ease((f-t['w'][0][0]-8)/8); blit(d,q,x-q.shape[1]/2,TOPY+CAPH+150-q.shape[0]/2,k*out)
        if t.get('strike') and f>=t['strike']:
            k=ease((f-t['strike'])/5); n=int(960*k)
            if n>10: blit(d,strikeimg()[:,:n],60,TOPY+CAPH/2-60,out)
@lru_cache(32)
def sidetext(t):
    f=font(IN%'Medium',44); w=int(f.getlength(t)); m=Image.new('L',(w+80,140)); ImageDraw.Draw(m).text((40,40),t,font=f,fill=255); a=np.asarray(m,np.float32); sh=np.asarray(m.filter(ImageFilter.GaussianBlur(10)),np.float32)*.6
    o=np.zeros(a.shape+(4,),np.float32); o[...,:3]=a[...,None]; o[...,3]=a+sh*(1-a/255); return o
@lru_cache(1)
def plate():
    im=Image.new('RGBA',(976,318)); ImageDraw.Draw(im).rectangle((0,0,956,318),fill=(200,14,20,255)); a=pm(im)
    a[:,956:]=0; return a
@lru_cache(1)
def taxiplate():
    im=Image.new('RGBA',(780,390)); d=ImageDraw.Draw(im); d.rounded_rectangle((0,0,779,389),34,fill=(255,196,20,255))
    for i in range(26):
        for r in range(2):
            for y0 in (10,350):
                if (i+r)%2==0: d.rectangle((i*30,y0+r*15,i*30+29,y0+r*15+14),fill=(18,18,18,255))
    m=Image.new('L',im.size); ImageDraw.Draw(m).rounded_rectangle((0,0,779,389),34,fill=255); im.putalpha(m); return pm(im)
@lru_cache(1)
def strikeimg():
    im=Image.new('RGBA',(960,120)); d=ImageDraw.Draw(im); d.polygon([(0,72),(956,28),(959,56),(4,98)],fill=(225,22,28,255))
    return pm(im)
# ---- captions
@lru_cache(128)
def cap(t,g):
    s=96 if g else 76; f=font(IN%('Bold' if g else 'SemiBold'),s)
    while f.getlength(t)>860: s-=2; f=font(IN%('Bold' if g else 'SemiBold'),s)
    b=f.getbbox(t); P=50; m=Image.new('L',(int(f.getlength(t))+2*P,int(s*1.5)+2*P)); ImageDraw.Draw(m).text((P,P),t,font=f,fill=255)
    sh=np.asarray(m.filter(ImageFilter.GaussianBlur(12)),np.float32)*.6; a=np.asarray(m,np.float32); o=np.zeros(a.shape+(4,),np.float32)
    for i,c in enumerate(GOLD if g else (255,255,255)): o[...,i]=c*a/255
    o[...,3]=a+sh*(1-a/255); return o,P+s*.62
CE=[(c[0],(CAP[i+1][0] if i+1<len(CAP) else TOTAL),c[1],len(c)>2) for i,c in enumerate(CAP)]
CUTS=sorted(v[0] for v in T.values())
def caps(d,f):
    for a,b,t,g in CE:
        if t and a<=f<b:
            k=back((f-a+2)/7)*.4+.6; s,my=cap(t,g); q=scaled(s,k); blit(d,q,540-q.shape[1]/2,1112-my*k,cl((f-a+1)/3)); return
# ---- cards
@lru_cache(4)
def cardmask(w,h,r=34):
    m=Image.new('L',(w*2,h*2)); ImageDraw.Draw(m).rounded_rectangle((0,0,w*2-1,h*2-1),r*2,fill=255); return np.asarray(m.resize((w,h),1),np.float32)/255
def makecard(k,f,w,h,grey=0.,dark=1.):
    im=cv2.imread(S+f'p/b/{k}_{min(f,B[k][3]-1):05d}.jpg')[:,:,::-1].astype(np.float32)
    im=cv2.resize(im,(w-14,h-14),interpolation=cv2.INTER_AREA); im=look(im)
    if grey: im=im*(1-grey)+im.mean(2,keepdims=True)*grey
    im*=dark; o=np.full((h,w,3),246.,np.float32); mi=cardmask(w-14,h-14,28)[...,None]; o[7:-7,7:-7]=o[7:-7,7:-7]*(1-mi)+im*mi
    m=cardmask(w,h)[...,None]; return np.dstack([o*m,m*255])
def place(d,s,cx,cy,ang,k,op=1.):
    h,w=s.shape[:2]; M=cv2.getRotationMatrix2D((w/2,h/2),ang,k); M[0,2]+=cx-w/2; M[1,2]+=cy-h/2
    y0=0;y1=1250
    q=cv2.warpAffine(s,M,(W,y1),flags=cv2.INTER_LINEAR)
    small=cv2.resize(q[...,3],(W//8,y1//8),interpolation=cv2.INTER_AREA); sh=cv2.resize(cv2.GaussianBlur(small,(0,0),4),(W,y1))
    sh=np.roll(sh,18,0)[...,None]/255*.55*op; r=d[:y1]; r*=1-sh; r*=1-q[...,3:]/255*op; r+=q[...,:3]*op
def hastitle(f): return any(t['w'][0][0]<=f<t['e'] for t in TIT)
def cards(d,f):
    td=1.
    for t in TIT:
        if t['w'][0][0]<=f<t['e']: td=min(td,1-.5*ease((f-t['w'][0][0]+1)/6))
    st=[c for c in CARDS if c.get('stack')]
    for c in CARDS:
        a,b=c['a'],c['b']
        if not a<=f<b: continue
        p=(f-a+1)/8; k=back(p); drop=c.get('stack'); g=ease((f-c['grey'])/6) if c.get('grey') and f>=c['grey'] else 0
        nxt=min([q['a'] for q in st if q['stack']==drop and q['a']>a],default=None) if drop else None; dk=1-.35*ease((f-nxt)/5) if nxt and f>=nxt else 1
        y=c.get('cy',400)-140*(1-ease(p)) if drop else c.get('cy',400)+90*(1-ease(p)); dr=(f-max(a,0))/90.
        place(d,makecard(c['n'],max(f,0),980,551,g,td*dk*(1-.25*g)),c.get('cx',540),y,c.get('ang',-1.6)+(8*(1-ease(p)) if drop else 0)+.5*dr,max(.05,.55+.45*k)*(1+.02*dr),cl(p*2))
    for P in PAIRS:
        a=P['a']; q0=P.get('squeeze',10**6)
        if a<=f<P['b']:
            for n,s in((P['l'],-1),(P['r'],1)):
                p=ease((f-a)/12); sq=ease((f-q0)/14); cx=540+s*(900-600*p-55*sq-(f-a-12)*.12*(f>a+12)); jit=np.sin(f*2.1+s)*3*(q0<=f<q0+20)
                place(d,makecard(n,f,430,654,0,1-.35*sq),cx+jit,520,s*(-2.5+2*sq),1+.05*sq)
# ---- colour
def look(x):
    y=x/255; l=y.mean(2,keepdims=True); y=l+(y-l)*.92; y=np.clip(y,0,1); y=y*y*(3-2*y)*.45+y*.55; return y*np.array([1.02,1.,.965],np.float32)*255*1.0
def grade(x,s=1.04):
    y=np.clip(x/255,0,1); y=y*y*(3-2*y)*.38+y*.62; l=y.mean(2,keepdims=True); return (l+(y-l)*s)*255
# ---- head tracking
def track():
    fn=S+'p/track.npy'
    if os.path.exists(fn) and os.path.getmtime(fn)>=os.path.getmtime(S+'p/done'): return np.load(fn)
    tr=np.zeros((N,2),np.float32)
    for f in range(N):
        a=cv2.imread(S+f'p/al/{f:05d}.png',0)>128; r=a[:,150:620].sum(1); top=int(np.argmax(r>25)); q=a[top+60:top+260]; c=(q*np.arange(720)).sum()/q.sum() if q.any() else 360; tr[f]=(c*1.5,top*1.5)
    for n,(a,b,c,_) in T.items():
        for i in range(2):
            x=tr[a:b,i]; p=np.pad(x,40,'reflect',reflect_type='odd') if b-a>45 else np.pad(x,40,'edge'); g=np.exp(-.5*(np.arange(-40,41)/16)**2); tr[a:b,i]=np.convolve(p,g/g.sum(),'same')[40:-40]
    np.save(fn+f'.{os.getpid()}.npy',tr); os.replace(fn+f'.{os.getpid()}.npy',fn); return tr
def segof(f):
    for n,(a,b,c,_) in T.items():
        if a<=f<b: return n,a,b
    raise SystemExit(f'кадр {f} вне списка SEG')
def zoom(f):
    n,a,b=segof(min(f,HOLD)); z0,z1=Z.get(n,(1.12,1.17)); z=z0+(z1-z0)*(f-a)/(b-a)
    for p,am in PUNCH:
        if a<=p<=f: z+=am*ease((f-p+1)/6)
    return max(z,1.1)
def shake(f):
    x=y=0
    for s,l,a in SHAKES:
        if s<=f<s+l: k=a*(1-(f-s)/l); x+=k*np.sin(f*2.7+s); y+=k*np.cos(f*3.3+s)
    return x,y
def person(f):
    im=cv2.imread(S+f'p/src/{f:05d}.jpg').astype(np.float32)
    al=cv2.resize(cv2.imread(S+f'p/al/{f:05d}.png',0),(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255
    al=np.clip((al-.06)/.9,0,1)
    fg=cv2.resize(cv2.imread(S+f'p/fg/{f:05d}.jpg'),(W,H),interpolation=cv2.INTER_LINEAR).astype(np.float32)
    k=np.clip((al-.9)/.1,0,1)[...,None]; fg=fg*(1-k)+im*k
    return im[:,:,::-1],fg[:,:,::-1],al
def dimv(f):
    v=.66
    for a,b in [(t['w'][0][0],t['e']) for t in TIT]+[(max(c['a'],-20),c['b']) for c in CARDS]+[(P['a'],P['b']) for P in PAIRS]:
        if a<=f<b: v=min(v,.66-.26*ease((f-a+1)/7))
    return v
YB=np.clip((yy-1090)/130,0,1)[...,None].astype(np.float32); YB=YB*YB*(3-2*YB)
RNG=np.random.default_rng(3); GR=[RNG.normal(0,1.5,(H+64,W+64,1)).astype(np.float32) for _ in range(3)]
def leak(d,f):
    for c in LEAKS:
        u=(f-c)/9.
        if -1<u<1:
            a=(1-abs(u))**1.2; x=540+u*900
            g1=np.exp(-((xx-x)/330)**2-((yy-700)/900)**2); g2=np.exp(-((xx-x+420)/380)**2-((yy-1250)/800)**2)
            L_=(g1[...,None]*np.array([255,140,40],np.float32)+g2[...,None]*np.array([150,60,220],np.float32))*a*.95
            d[:]=255-(255-np.clip(d,0,255))*(255-np.clip(L_,0,255))/255
# ---- profile card
def circle(fn,D):
    im=Image.open(S+fn).convert('RGB'); k=min(im.size); im=im.crop(((im.width-k)//2,(im.height-k)//2,(im.width+k)//2,(im.height+k)//2)).resize((D,D),1)
    m=Image.new('L',(D*2,D*2)); ImageDraw.Draw(m).ellipse((1,1,D*2-2,D*2-2),fill=255); im.putalpha(m.resize((D,D),1)); return im
@lru_cache(1)
def avatar():
    if PROFILE.get('avatar'): return circle(PROFILE['avatar'],264)
    im=Image.new('RGBA',(264,264)); d=ImageDraw.Draw(im); d.ellipse((0,0,263,263),fill=(214,217,223,255)); d.ellipse((92,56,172,136),fill=(255,255,255,255)); d.pieslice((48,146,216,320),180,360,fill=(255,255,255,255))
    m=Image.new('L',(528,528)); ImageDraw.Draw(m).ellipse((0,0,527,527),fill=255); im.putalpha(m.resize((264,264),1)); return im   # серый пустой, пока нет настоящего фото
@lru_cache(1)
def logo():
    D=1000; im=circle(LOGO['img'],D)
    o=Image.new('RGBA',(D+120,D+120)); s=Image.new('RGBA',o.size); ImageDraw.Draw(s).ellipse((60,70,60+D,70+D),fill=(0,0,0,170)); o=s.filter(ImageFilter.GaussianBlur(20)); o.alpha_composite(im,(60,60)); return pm(o)
def badge(d,f):
    if not LOGO or f<LOGO['a']: return
    u=f-LOGO['a']; k=(.55+.45*back((u+1)/11))*(1+.03*u/70); q=scaled(logo(),k); blit(d,q,540-q.shape[1]/2,705-q.shape[0]/2,cl((u+1)/4)*.96)
def fit(t,w,s,W_):
    while font(IN%w,s).getlength(t)>W_: s-=1
    return font(IN%w,s)
@lru_cache(4)
def profile(st):
    k=2; w,h=912,184; P=40; im=Image.new('RGBA',((w+2*P)*k,(h+2*P)*k)); s=Image.new('RGBA',im.size)
    ImageDraw.Draw(s).rounded_rectangle((P*k,(P+10)*k,(P+w)*k,(P+h+10)*k),92*k,fill=(0,0,0,150)); im=s.filter(ImageFilter.GaussianBlur(18*k)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((P*k,P*k,(P+w)*k,(P+h)*k),92*k,fill=(255,255,255,255)); a=avatar(); im.alpha_composite(a,((P+26)*k,(P+26)*k))
    d.text(((P+182)*k,(P+50)*k),PROFILE["nick"],font=fit(PROFILE["nick"],"Bold",42*k,396*k),fill=(18,18,20)); d.text(((P+184)*k,(P+102)*k),PROFILE["name"],font=fit(PROFILE["name"],"Medium",30*k,396*k),fill=(120,122,128))
    x0,x1=P+592,P+w-32; y0,y1=P+50,P+h-50; c=(0,119,255) if not st else (228,230,235); d.rounded_rectangle((x0*k,y0*k,x1*k,y1*k),26*k,fill=c)
    t=PROFILE["btn"][st]; F_=fit(t,'SemiBold',(40 if not st else 37)*k,210*k); tw=F_.getlength(t); cx=(x0+x1)/2*k-(0 if not st else 21*k); d.text((cx,(y0+y1)/2*k),t,font=F_,fill=(255,255,255) if not st else (60,62,68),anchor='mm')
    if st:
        q=cx+tw/2+14*k; m=(y0+y1)/2*k; d.line([(q,m),(q+9*k,m+10*k),(q+27*k,m-12*k)],fill=(60,62,68),width=5*k,joint='curve')
    return pm(im.resize((w+2*P,h+2*P),1))
@lru_cache(1)
def cursor():
    k=4; im=Image.new('RGBA',(80*k,100*k)); p=[(10,6),(10,70),(26,56),(37,82),(49,77),(38,52),(60,52)]; d=ImageDraw.Draw(im); pp=[(x*k,y*k) for x,y in p]; d.polygon(pp,fill=(255,255,255,255)); d.line(pp+[pp[0],pp[1]],fill=(20,20,22,255),width=5*k,joint='curve'); return pm(im.resize((80,100),1))
P0,CLICK=(PROFILE['a'],PROFILE['click']) if PROFILE else (10**9,10**9)
def front(d,f):
    if f<P0: return
    k=.6+.4*back((f-P0+1)/9); st=f>=CLICK
    if CLICK-3<=f<CLICK+5: k*=1-.03*np.sin((f-CLICK+3)/8*np.pi)
    s=scaled(profile(st),k); blit(d,s,540-s.shape[1]/2,1120-s.shape[0]/2,cl((f-P0+1)/4))
    u=ease((f-P0-3)/18); x=1010+(812-1010)*u; y=1560+(1128-1560)*u
    if f>CLICK+8: v=ease((f-CLICK-8)/14); x+=70*v; y+=130*v
    if CLICK<=f<CLICK+12:
        r=(f-CLICK)/12; o=d[1000:1240,680:960]; cv2.circle(o_:=o.copy(),(142,130),int(20+70*r),(0,119,255),5,cv2.LINE_AA); o+=(o_-o)*(1-r)*.8
    c=cursor(); c=scaled(c,.86 if CLICK-2<=f<CLICK+3 else 1); blit(d,c,x,y,cl((f-P0-2)/5)*cl((TOTAL+20-f)/10))
TR=None
def render(f):
    global TR
    g=min(f,HOLD); full=[k for k in FULLS if B[k][2]<=f<B[k][3]]; sx,sy=shake(f)
    if full:
        n=full[0]; a,b=B[n][2:4]; im=cv2.imread(S+f'p/b/{n}_{f:05d}.jpg')[:,:,::-1].astype(np.float32)
        z=(1.0+.06*(f-a)/(b-a)+.16*(1-ease((f-a)/7)))*(1080/1188)*1.01; M=np.float32([[z,0,540-594*z+sx],[0,z,960-1056*z+sy]])
        im=look(cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_LINEAR if z>.95 else cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE)); 
        if hastitle(f): im*=1-.35*np.clip((720-yy)/500,0,1)[...,None]
        out=im*VIG*(1-.45*BAND); titles(out,f)
    else:
        if TR is None: TR=track()
        im,fg,al=person(g); z=zoom(f); hx,top=TR[g]; ex,ey=hx,top+EYE.get(segof(g)[0],EYE['all'])
        tx=548-ex*z; ty=652-ey*z; tx=min(0,max(W-W*z,tx+sx)); ty=min(0,max(H-H*z,ty+sy)); M=np.float32([[z,0,tx],[0,z,ty]])
        wp=lambda q:cv2.warpAffine(q,M,(W,H),flags=cv2.INTER_CUBIC if q.ndim==3 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        im=wp(im);fg=wp(fg);a=np.clip(wp(al),0,1)[...,None]
        bg=grade(im,.8); v=dimv(f); d=bg*(v+(.95-v)*YB)
        cards(d,f); badge(d,f)
        s=cv2.resize(cv2.GaussianBlur(cv2.resize(a[...,0],(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),5),(W,H)); s=np.roll(s,(14,0),(0,1))[...,None]; d*=1-.42*s*(1-YB)
        titles(d,f)
        out=d*(1-a)+grade(fg)*1.06*a*(1-YB)+grade(im)*1.0*a*YB
        out*=VIG*(1-.3*BAND)
    caps(out,f); front(out,f)
    if FLASH is not None and FLASH<=f<FLASH+15:
        u=(f-FLASH)/15; l=out.mean(2,keepdims=True); l=np.clip((l-70)*1.35+78,0,255); k=1 if u<.55 else 1-(u-.55)/.45; out=out*(1-k)+l*k; out+=(255-out)*.9*(1-u)**5
    leak(out,f)
    gr=GR[f%3]; o=(f*37)%64; out=out+gr[o:o+H,(o*5)%64:(o*5)%64+W]
    return np.clip(out+.5,0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='p':
        for f in map(int,sys.argv[2:]): os.makedirs(S+'prev',exist_ok=True); cv2.imwrite(S+f'prev/{f:05d}.jpg',render(f)[:,:,::-1],[1,92])
    elif sys.argv[1]=='track': track()
    else:
        os.makedirs(S+'out',exist_ok=True); a,b=int(sys.argv[1]),int(sys.argv[2]); o=S+f'out/c_{a:05d}.mp4'
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','15','-threads','1','-g','30','-bf','2','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',o+'.tmp.mp4'],stdin=subprocess.PIPE)
        for f in range(a,b): p.stdin.write(render(f).tobytes())
        p.stdin.close(); assert p.wait()==0; os.rename(o+'.tmp.mp4',o)
