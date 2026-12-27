import json,sys,os,subprocess,numpy as np,scipy.io.wavfile as wf
from com import *
FPS=30; V=json.load(open(f'{D}/a/v.json'))
CUT=[0,4.0,8.4,12.0,13.2,14.1,15.0,17.0,21.5,26.6,29.3,36.3]
N=round(CUT[-1]*FPS)
VO={'n1':.12,'n2':2.1,'w1':4.2,'m1':5.2,'n3':6.5,'n4':8.62,'n5':12.35,'n6':15.1,'o1':18.25,'m2':19.95,'m3':28.2,'m4':29.6,'n7':31.4,'n8':33.35}
CAP=[('n1','You can rewind',-9),('n1','10 seconds.',.84),('n2','But only',-9),('n2','100 times.',.66),('w1','"Enjoy your meal!"',-9),('m1','"You too!"',-9),
('n3','You fix every',-9),('n3','awkward moment.',.72),('n4','You win',-9),('n4','every game.',.5),('n5','And you',-9),('n5','waste them.',.42),('n6',"Until there's",-9),('n6','one left.',.72),
('o1','Hi honey!',-9),('o1','Got a minute?',.68),('m2',"Mom, I'm busy.",-9),('m3','Hi, Mom.',-9),('m4','Tell me everything.',-9),
('n7','99 for mistakes.',-9),('n8','The last one',-9),('n8','for her.',.82)]
KC={'m':'#FFD23F','o':'#FFC4F0','w':'#A8E4FF','n':'#ffffff'}
CT=[]
for j,(i,s,o) in enumerate(CAP):
    a=VO[i]+max(0,o) if j else 0; nx=CAP[j+1] if j+1<len(CAP) and CAP[j+1][0]==i else None
    CT.append((a,VO[i]+nx[2] if nx else VO[i]+V[i]['dur']+(1.2 if i=='n8' else .3),s,KC[i[0]]))
ENV={}
for i in V:
    sr,a=wf.read(f'{D}/a/{i}.wav'); h=sr//FPS; e=np.array([np.sqrt((a[k*h:(k+1)*h]**2).mean()) for k in range(len(a)//h+1)]); ENV[i]=np.clip(e/(e.max()*.75),0,1)
def env(i,g):
    k=int(round((g-VO[i])*FPS)); return float(ENV[i][k]) if 0<=k<len(ENV[i]) else 0.
def on(i,g): return VO[i]-.03<=g<VO[i]+V[i]['dur']
def say(p,i,g,rest='smile'):
    if on(i,g): kit.TALK[0]=env(i,g); p['mouth']='talk' if kit.TALK[0]>.15 else rest
    return p
# rewinds: (global start, end)
RW=[(1.22,1.95),(6.85,7.45),(8.98,9.12),(9.38,9.5),(9.72,9.82),(10.02,10.12),(10.28,10.38),(12.82,13.2),(13.78,14.1),(14.66,15.0),(26.6,27.55)]
def inr(g): return next(((a,b) for a,b in RW if a<=g<b),None)
# counter: value over time
def left(g):
    if g<1.22: return 100
    if g<6.85: return 99
    if g<8.98: return 98
    if g<10.4: return round(98-58*ease(ramp(g,8.98,10.4)))
    if g<12.82: return 40
    if g<13.78: return round(40-12*ramp(g,12.82,13.2))
    if g<14.66: return round(28-10*ramp(g,13.78,14.1))
    if g<15.0: return round(18-8*ramp(g,14.66,15.0))
    if g<16.0: return max(2,10-int(8*ramp(g,15.0,15.95)))
    if g<26.6: return 1
    return 0
HITS=[1.22,6.85,12.82,13.78,14.66,16.0,26.6]
def tri(c,x,y,s,k,ow=10):
    for q in(-s*1.02,0) if ow else(): 
        p=poly([(x+q+s*.5,y-s*.62),(x+q-s*.5,y),(x+q+s*.5,y+s*.62)]); c.drawPath(p,S(INK,ow*2)); 
    for q in(-s*1.02,0): p=poly([(x+q+s*.5,y-s*.62),(x+q-s*.5,y),(x+q+s*.5,y+s*.62)]); c.drawPath(p,F(k)); c.drawPath(p,S(k,6))
def counter(c,g):
    n=left(g); p=1+sum(.3*hitp(g,h,.13) for h in HITS)+.10*math.sin(g*60)*(8.98<g<10.4)
    big=sm(g,16.0,16.2)*(1-sm(g,16.75,17.15)); k='#FFD23F' if n>10 else '#FF7A5C' if n>0 else '#ffffff'
    a=1-sm(g,30.6,31.0)
    if a<=0: return
    s=str(n); z=190
    with at(c,W/2,300+big*110,p*(1+.75*big)*(1 if g>.01 else 1)*a):
        w=tw(s,z,'lilita'); 
        if n==1 and g>16: glow(c,0,-10,330,'#FFB347',.35+.12*math.sin(g*5))
        tri(c,-w/2-52,-4,58,k); text(c,s,36,62,z,k,'lilita',ow=15)
        t='REWINDS LEFT' if n!=1 else 'REWIND LEFT'; text(c,t,0,128,50,'#ffffff','lilita',ow=9)
def hand(p,x,y,k,flip=1):
    dy=p.get('dy',0); hipy=-118+dy; sh=(74,-148); hr=p.get('hr',(116,-128)); e,h=ik(sh,(hr[0],hr[1]-hipy),86,86,p.get('br',-1)); dx,dy2=h[0]-e[0],h[1]-e[1]; d=max(1,math.hypot(dx,dy2)); q=(h[0]+dx/d*36,h[1]+dy2/d*36)
    a=math.radians(p.get('lean',0)); q=(q[0]*math.cos(a)-q[1]*math.sin(a),q[0]*math.sin(a)+q[1]*math.cos(a)+hipy); return x+q[0]*k*flip,y+q[1]*k
# ---------------- props
def pizza(c,x,y,k,rot,flip):
    q=math.cos(flip); sy=max(.1,abs(q)); 
    with at(c,x,y,k,rot,1,sy):
        shape(c,oval(0,0,128,128),'#D9924A',8/sy**.3,'#B9722F',oval(24,30,110,104))
        if q>0:
            c.drawPath(oval(0,0,106,106),F('#E0452F')); c.drawPath(oval(0,0,99,99),F('#FFCB4D')); c.drawPath(oval(-20,-24,62,54),F('#FFDD7D',.8))
            for a,b in((-46,-40),(30,-56),(62,8),(12,14),(-58,28),(-8,66),(44,58)): shape(c,oval(a,b,19,19),'#D8392B',4,'#F0634F',oval(a-5,b-5,8,8))
            for a,b in((-10,-66),(-76,-10),(36,-16),(-26,34),(70,44)): c.drawPath(oval(a,b,9,6),F('#4FA64B'))
def plate(c,x,y,r=0):
    with at(c,x,y,1,r): shape(c,oval(0,0,150,26),'#ffffff',8,'#D9DEEC',oval(20,14,140,20))
def splat(c,x,y,t,t0,ks,n=16,seed=4,sp=620):
    u=t-t0
    if u<0: return
    r=rnd(seed)
    for i in range(n):
        vx=r.uniform(-1,1)*sp; vy=-r.uniform(.3,1)*sp; s=r.uniform(9,20); k=r.choice(ks); px,py=x+vx*u,y+vy*u+1700*u*u
        if py<y+18: shape(c,oval(px,py,s,s*1.1),k,5)
        else: c.drawPath(oval(x+vx*.42,y+10+r.uniform(-14,26),s*1.5,s*.5),F(k))
# ---------------- 1 pizza  (tau: 0 plate in hand -> .62 splat)
def shop(c,t=0):
    bg(c,['#17A398','#4FC9B0','#C8F2DA'],[0,.45,.66]); 
    for i in range(8): c.drawPath(rr(-40+i*170,430,84,810,0),F('#ffffff',.10))
    # awning + window
    shape(c,rr(610,600,400,430,16),'#FFF6E4',9); grad(c,rr(636,626,348,378,8),['#FFE9A8','#FFC36B'],626,1004)
    for x,h in((690,120),(770,150),(860,110),(930,140)): shape(c,rr(x-26,1004-h,52,h,12),'#C8553D' if x%20 else '#7FB069',6)
    for i in range(7):
        p=poly([(580+i*66,560),(646+i*66,560),(646+i*66,640),(613+i*66,672,580+i*66,640)]); shape(c,p,'#E8485A' if i%2 else '#ffffff',6)
    c.drawPath(rr(-60,1230,W+120,760,0),F('#F3E3C8')); c.drawPath(rr(-60,1206,W+120,30,0),F('#ffffff')); c.drawPath(rr(-60,1232,W+120,7,0),F('#B9A27E'))
    for j,(y0,y1) in enumerate(((1239,1300),(1300,1390),(1390,1520),(1520,1700),(1700,1980))):
        for i in range(-6,7):
            if (i+j)%2: 
                f=lambda q,y: W/2+q*lerp(130,300,(y-1239)/741)
                c.drawPath(poly([(f(i,y0),y0),(f(i+1,y0),y0),(f(i+1,y1),y1),(f(i,y1),y1)]),F('#E07A5F',.55))
def pz(c,u,g,calm=0):
    R=.72; dx,dy=shake(u,R,20) if not calm else (0,0); X,Y=400,1360
    with cam(c,1.06+(.0 if calm else .05*sm(u,0,R)),560,1000,dx,dy):
        shop(c); shadow(c,X+10,Y+6,230,32)
        a=sm(u,0,.2)*(1-calm); sad=sm(u,R+.02,R+.2)*(1-calm)
        p=dict(e='happy' if calm or u<.06 else 'shock',turn=.45,hl=(lerp(-112,-150,a),lerp(-124,-236,a)),hr=(lerp(178,206,a),lerp(-196,-226,a)),br=-1,hrot=lerp(-3,-10,a)+12*sad,lean=5*a,gaze=(1,1) if sad else (0,0))
        if calm: p['hrot']+=3*math.sin(g*9); p['dy']=-6*abs(math.sin(g*9))
        who(c,X,Y,1.32,g,.8,**p); hx,hy=hand(p,X,Y,1.32)
        px,py=hx+36,hy-32; plate(c,px,py,46*a); q=ramp(u,.02,R)
        if u<R:
            x=lerp(px,800,q)+70*math.sin(math.pi*q); y=lerp(py-22,1392,q*q)-430*math.sin(math.pi*q)*(1-q*.35)+0
            k=lerp(.95,1.5,math.sin(math.pi*q)**.8 if q<1 else 0); fl=lerp(1.33,-1.85,q); pizza(c,x,y,k,30*math.sin(q*5),fl)
        else:
            sq=1+.35*hitp(u,R,.07); c.drawPath(oval(800,1404,190*sq,36),F('#E0452F')); c.drawPath(oval(790,1402,150*sq,26),F('#FFCB4D'))
            shape(c,poly([(660,1398),(690,1340,800,1338),(912,1340,942,1398),(800,1422,660,1398)]),'#D9924A',8,'#B9722F',poly([(660,1398),(800,1370,942,1398),(800,1424,660,1398)]))
            splat(c,800,1396,u,R,['#E0452F','#FFCB4D','#FFCB4D','#D8392B'],18,6)
def f1(c,t,g):
    if t<1.22: pz(c,.30+t*.92,g)
    elif t<1.95: pz(c,1.42*(1-ease(ramp(t,1.22,1.95))),g)
    else: pz(c,0,g,1)
# ---------------- 2 waiter
def rest(c):
    bg(c,['#7A2E4D','#B5475A','#E98A6B'],[0,.45,.66]); 
    for x in(180,900): glow(c,x,560,300,'#FFE3A0',.75); c.drawPath(poly([(x,-20),(x,470)],0),S(INK,7)); shape(c,poly([(x-74,560),(x-40,470),(x+40,470),(x+74,560)]),'#FFD27A',8); c.drawPath(oval(x,562,44,14),F('#FFF8DA'))
    for x in(330,560): shape(c,rr(x,640,180,220,8),'#5B1F3C',8); c.drawPath(rr(x+18,658,144,184,4),F('#F2B77C')); 
    c.drawPath(poly([(350,840),(400,730),(440,790),(470,740),(492,840)]),F('#7FB069')); c.drawPath(oval(650,750,44,52),F('#E8485A'))
    c.drawPath(rr(-60,1080,W+120,900,0),F('#6B2742')); c.drawPath(rr(-60,1066,W+120,18,0),F('#F2B77C')); c.drawPath(rr(-60,1260,W+120,760,0),F('#4A1A33'))
def meal(c,u,g,ok=0):
    fz=0 if ok else sm(u,2.0,2.25); z=1.02+.03*sm(u,0,2)+.42*fz
    with cam(c,z,330,960,0,0,-2*fz):
        rest(c)
        if fz: c.drawPath(rr(-200,-200,W+400,H+400,0),F('#14122E',.55*fz))
        W0=dict(sp=WAITER,flip=-1,turn=.35,hl=(-112,-120),hr=(168,-222),br=-1,hrot=3,e='ok'); 
        if ok: W0['e']='happy'
        elif u>1.95: W0['e']='shock'; W0['mouth']='flat'
        W0['hrot']+=4*math.sin(g*10)*on('w1',g); say(W0,'w1',g)
        who(c,800,1400,1.2,g if not fz else 0,.3,**W0); hx,hy=hand(W0,800,1400,1.2,-1)
        shape(c,oval(hx,hy-44,120,18),'#DDE3F2',7); shape(c,poly([(hx-84,hy-56),(hx-78,hy-130,hx,hy-132),(hx+78,hy-130,hx+84,hy-56)]),'#C9D2EA',7,'#A9B3D0',poly([(hx+20,hy-140),(hx+100,hy-140),(hx+100,hy-50),(hx+30,hy-50)])); shape(c,oval(hx,hy-142,12,12),'#FFD23F',5)
        P=dict(turn=.5,e='happy' if ok else 'ok',hl=(-110,-150),hr=(118,-150),br=-1,hrot=2+5*math.sin(g*8)*(ok or on('m1',g)))
        if not ok:
            if u>1.88: P['e']='shock'; P['turn']=lerp(.5,.0,fz); P['mouth']='fake'; P['hrot']=0; P['blink']=0
            say(P,'m1',g,'grin')
        who(c,300,1440,1.32,g if not fz else 0,1.2,**P)
        if fz:  # sweat + hot cheeks
            with at(c,300+14*1.32-6,1440-418*1.32,1.32):
                for s in(-1,1): c.drawPath(oval(s*78,56,36,22),F('#FF5A5F',.55*fz))
                y=-70+60*ramp(u,2.2,2.85); c.drawPath(poly([(118,y-24),(142,y+12,118,y+22),(94,y+12,118,y-24)]),F('#8FDBFF')); c.drawPath(poly([(118,y-24),(142,y+12,118,y+22),(94,y+12,118,y-24)]),S(INK,5))
        # table with the meal
        shape(c,rr(-80,1290,760,60,16),'#FFF6E4',9,'#E3D3B4',rr(-80,1326,760,40,0)); c.drawPath(rr(-60,1354,720,640,0),F('#F3E3C8')); c.drawPath(rr(-60,1354,720,16,0),F(INK,.25)); 
        shape(c,oval(330,1284,140,22),'#ffffff',7); shape(c,poly([(240,1280),(250,1216,330,1212),(410,1216,420,1280)]),'#F2B84B',7,'#D8902F',poly([(230,1290),(330,1250,430,1290)])); 
        for i,x in enumerate((282,330,378)): c.drawPath(oval(x,1240+6*(i%2),13,10),F('#E8485A'))
        shape(c,poly([(520,1190),(580,1190),(572,1284),(528,1284)]),'#BFEFFF',7)
def f2(c,t,g):
    if t<2.85: meal(c,t,g)
    elif t<3.45: meal(c,lerp(2.85,.1,ease(ramp(t,2.85,3.45))),0)
    else: meal(c,.1,g,1)
# ---------------- 3 game
def tv(c,win,g,k):
    shape(c,rr(130,470,820,470,34),'#20244A',12); p=rr(168,506,744,398,20); grad(c,p,(['#0E5E6F','#1FB58F'] if win else ['#3B0F2E','#A3203F']),506,904)
    c.save(); c.clipPath(p,doAntiAlias=True)
    if win:
        for i in range(12): a=i*math.pi/6+g*.8; c.drawPath(poly([(540,720),(540+900*math.cos(a),720+900*math.sin(a)),(540+900*math.cos(a+.26),720+900*math.sin(a+.26))]),F('#ffffff',.12))
    else:
        for i in range(9): c.drawPath(rr(168,506+i*46,744,14,0),F('#000000',.12))
    c.restore()
    s='YOU WIN!' if win else 'GAME OVER'
    with at(c,540,640,k): text(c,s,0,40,136 if win else 122,'#FFD23F' if win else '#ffffff','lilita',ow=13)
def f3(c,t,g):
    L=[.0,.72,1.10,1.42,1.72]; T1=2.0; win=t>=T1; k=max([x for x in L if x<=t]) if not win else T1; q=t-k; dx,dy=shake(t,T1,16)
    with cam(c,1.0+.05*sm(t,T1,T1+.3)+.02*sm(t,0,T1),540,1000,dx,dy):
        bg(c,['#1C1646','#3A2A7A','#6B4FB8'],[0,.5,.7]); glow(c,540,700,760,'#3FE0B0' if win else '#FF4F78',.5)
        c.drawPath(rr(-60,1235,W+120,760,0),F('#2A2060')); c.drawPath(rr(-60,1235,W+120,12,0),F('#8E7BE0'))
        tv(c,win,g,back(ramp(q,0,.16)))
        b=abs(math.sin((t-T1)*8.4)); J=-46*b*win; shadow(c,540,1452,220-60*b*win,30,.4)
        if win:
            P=dict(e='happy',turn=.2*math.sin(t*8.4),hl=(-170,-290),hr=(205,-292),bl=1,br=-1,hrot=8*math.sin((t-T1)*8.4),lean=3*math.sin((t-T1)*8.4)); who(c,540,1446+J,1.14,g,.3,**P); hx,hy=hand(P,540,1446+J,1.14)
            with at(c,hx+8,hy-70,1.05,8):
                for s in(-1,1): c.drawPath(poly([(s*46,-44),(s*92,-40,s*76,4),(s*60,22,s*34,16)],0),S(INK,26)); c.drawPath(poly([(s*46,-44),(s*92,-40,s*76,4),(s*60,22,s*34,16)],0),S('#FFD23F',12))
                shape(c,rr(-14,30,28,40,4),'#E8A820',7); shape(c,poly([(-54,-66),(54,-66),(50,30,0,40),(-50,30,-54,-66)]),'#FFD23F',8,'#FFF0A8',poly([(-46,-60),(-26,-60),(-20,10),(-34,0)])); shape(c,rr(-42,66,84,22,5),'#8A4B3A',7)
        else:
            m=t*30; P=dict(e='shock' if q<.16 and t>.1 else 'brave',turn=0,hl=(-40,-176+4*math.sin(m)),hr=(44,-176-4*math.sin(m)),bl=1,br=-1,hrot=(-9 if int(k*50)%2 else 7)*hitp(q,0,.12)+2*math.sin(t*14),blink=0)
            who(c,540,1446,1.14,g,.3,**P)
            with at(c,540,1446-196*1.14,1.14,3*math.sin(m)): shape(c,poly([(-62,-26),(62,-26),(96,-18,92,28),(76,48,50,20),(-50,20),(-76,48,-92,28),(-96,-18,-62,-26)]),'#F4F6FF',8,'#CDD4EA',poly([(-100,8),(100,8),(100,50),(-100,50)])); c.drawPath(rr(-58,-12,30,9,3),F(INK)); c.drawPath(rr(-47,-23,9,30,3),F(INK)); c.drawPath(oval(40,-14,8,8),F('#E8485A')); c.drawPath(oval(58,2,8,8),F('#3E7BEA'))
            for s in(-1,1): 
                with at(c,540+s*76*1.14,1446-184*1.14,1.14): shape(c,oval(0,0,24,26),MILO['skin'],7)
        if win:
            r=rnd(31)
            for i in range(70):
                u=t-T1-r.uniform(0,.35); x=r.uniform(-40,W+40); v=r.uniform(420,760); y=-60+v*u*1.5+r.uniform(0,300)*(u>0); k2=r.choice(['#FFD23F','#FF5A6E','#5CF08A','#59B7F2','#ffffff']); ro=r.uniform(-300,300)
                if u>0 and y<1980:
                    with at(c,x+40*math.sin(u*4+i),y,1,ro*u,1,math.cos(u*9+i)): c.drawPath(rr(-15,-10,30,20,3),F(k2))
# ---------------- 4a boss text
def fa(c,t,g):
    u=t if t<.82 else .82*(1-ease(ramp(t,.82,1.2)))
    dx,dy=shake(u,.42,12)
    with cam(c,1.0+.05*sm(u,0,.8),540,980,dx,dy,-3):
        bg(c,['#FF8A5C','#FFB36B','#FFD98A']); glow(c,540,960,700,'#ffffff',.35)
        shape(c,rr(190,480,700,1160,84),'#20244A',16); p=rr(222,512,636,1096,60); c.drawPath(p,F('#F4F6FF')); c.save(); c.clipPath(p,doAntiAlias=True); c.drawPath(rr(222,512,636,170,0),F('#ffffff')); c.drawPath(rr(222,680,636,5,0),F('#CDD4EA')); c.restore()
        c.drawPath(oval(320,600,46,46),F('#8E98BC')); text(c,'B',320,620,58,'#ffffff','lilita'); text(c,'BOSS',392,622,64,INK,'lilita',al='l')
        c.drawPath(rr(262,740,430,128,44),F('#DCE1F0')); text(c,'Report ready?',298,822,56,INK,al='l')
        k=pop(u,.12,.2)
        if k>0:
            with at(c,816,1010,k): 
                c.drawPath(rr(-430,-74,430,148,48),F('#3E7BEA')); text(c,'love you',-394,22,72,'#ffffff',al='l'); 
                with at(c,-74,-2,.62): c.drawPath(poly([(0,46),(-52,8,-36,-18),(-18,-38,0,-12),(18,-38,36,-18),(52,8,0,46)]),F('#FF5A6E'))
        if u>.42: text(c,'Read by Boss',812,1150,46,'#7D88AE',al='r')
        if u>.52:
            with at(c,350,1290,pop(u,.52,.16)): c.drawPath(rr(-84,-54,190,108,44),F('#DCE1F0')); text(c,'?!',12,30,86,'#E8485A','lilita')
# ---------------- 4b ice cream
def park(c,t=0):
    bg(c,['#2F8FE8','#8FD6FF','#EAFBD8'],[0,.42,.64]); glow(c,860,500,360,'#FFF3B0',.9); c.drawCircle(860,500,80,F('#FFF8DA')); clouds(c,[470,640],seed=6)
    for x,s in((90,1.1),(960,1.25),(720,.8)): 
        with at(c,x,1235,s): shape(c,rr(-18,-160,36,170,6),'#8A5A3A',8); shape(c,oval(0,-250,120,130),'#4FB06A',9,'#3C9457',oval(-46,-220,90,130))
    c.drawPath(rr(-60,1230,W+120,760,0),F('#7CCB6E')); c.drawPath(rr(-60,1230,W+120,14,0),F('#5DAE55')); c.drawPath(rr(-60,1300,W+120,400,0),F('#EFDDBB')); c.drawPath(rr(-60,1300,W+120,10,0),F('#CDB88F'))
def fb(c,t,g):
    u=t if t<.58 else .58*(1-ease(ramp(t,.58,.9))); R=.34; q=ramp(u,.04,R); dx,dy=shake(u,R,12)
    with cam(c,1.05,540,1000,dx,dy):
        park(c); shadow(c,450,1382,230,32); a=sm(u,.04,.2); P=dict(e='happy' if u<.08 else 'shock',turn=.5,hl=(-112,-124),hr=(168,-250),br=-1,hrot=-2+9*a,gaze=(1,1),lean=5*a); who(c,440,1376,1.32,g,.4,**P); hx,hy=hand(P,440,1376,1.32)
        with at(c,hx+8,hy-34,1.25,14): shape(c,poly([(-40,-50),(40,-50),(0,76)]),'#E8A85A',7); [c.drawPath(poly([(-28+i*18,-46),(-6+i*9,40)],0),S('#C07F35',4)) for i in range(4)]
        with at(c,hx+8,hy-34,1.32): arm(c,MILO,(0,0),(0,0),1) if 0 else None
        x=lerp(hx+30,860,q); y=lerp(hy-120,1400,q*q)-110*math.sin(math.pi*q)
        if u<R:
            for j,(ox,oy,kk) in enumerate(((-6,28,'#FF9EC1'),(10,-36,'#FFF1CF'))): shape(c,oval(x+ox,y+oy,58,52),kk,8,dark(kk,.88),oval(x+ox-22,y+oy+14,40,40))
            shape(c,oval(x+14,y-92,17,17),'#E8485A',5)
        else: c.drawPath(oval(860,1412,150,28),F('#FFF1CF')); shape(c,poly([(770,1408),(780,1350,850,1352),(930,1340,952,1408),(860,1430,770,1408)]),'#FF9EC1',7); shape(c,oval(900,1350,17,17),'#E8485A',5); splat(c,860,1404,u,R,['#FF9EC1','#FFF1CF'],14,3,460)
# ---------------- 4c banana slip
def fc(c,t,g):
    u=t if t<.56 else .56*(1-ease(ramp(t,.56,.9))); R=.36; q=ease(ramp(u,.05,R)); dx,dy=shake(u,R,26)
    with cam(c,1.04,540,1000,dx,dy):
        bg(c,['#8A7BE8','#B9A8FF','#FFE0F0'],[0,.45,.66]); clouds(c,[460,620],seed=14); buildings(c,1230,['#A592F0','#9784E6','#B3A2F6'],41,240,560,'#ffffff',.6); c.drawPath(rr(-60,1230,W+120,760,0),F('#D9D3EE')); c.drawPath(rr(-60,1230,W+120,18,0),F('#B2A8D6'))
        bx=lerp(500,900,q); by=1400-620*q
        with at(c,bx,by,1.3,q*200): 
            for a in(-1,0,1): shape(c,poly([(0,-34),(a*30-12,-20,a*64-8,14),(a*64+12,16),(a*34+12,-14,8,-34)]),'#FFD23F',6)
        shadow(c,470+80*q,1392,220+90*q,32)
        P=dict(e='ok' if u<.06 else 'shock',turn=.4,hl=(lerp(-112,-170,q),lerp(-124,-250,q)),hr=(lerp(112,160,q),lerp(-124,-270,q)),br=-1,fl=(-44+20*q,-10*q),fr=(lerp(44,96,q),lerp(0,-66,q)),hrot=-8*q)
        with at(c,lerp(470,930,q),1384-(90*math.sin(math.pi*ramp(u,.05,R))),1,-82*q):
            with at(c,0,-60*q,1.28): who(c,0,0,1,g,.2,**P)
        dust(c,520,1400,u,R,16,9,'#ffffff',420,.5,34,.4)
        if u>R:
            for i in range(4): a=(u-R)*7+i*1.57; 
            for i in range(4):
                a=(u-R)*7+i*1.57
                with at(c,330+150*math.cos(a),1120+34*math.sin(a),.8,a*50): star(c)
def star(c): 
    p=[(math.sin(i*math.pi/5)*(52 if i%2==0 else 23),-math.cos(i*math.pi/5)*(52 if i%2==0 else 23)) for i in range(10)]; shape(c,poly(p),'#FFD23F',9)
# ---------------- 4d one left
def fd(c,t,g):
    T=1.0; dx,dy=shake(t,T,22)
    with cam(c,1.0+.08*sm(t,0,2),540,1200,dx,dy):
        w=sm(t,T-.05,T+.1); bg(c,[mix('#4B2A7A','#241447',w),mix('#7A3F96','#4B2358',w),mix('#C85A8A','#8A3350',w)],[0,.5,.9]); glow(c,540,900,760,'#FF9E5C',.25+.35*w)
        for i in range(14):
            a=i*math.pi/7+g*.15; c.drawPath(poly([(540,420),(540+1900*math.cos(a),420+1900*math.sin(a)),(540+1900*math.cos(a+.2),420+1900*math.sin(a+.2))]),F('#ffffff',.05*w))
        who(c,520,2120,2.15,g,2.0,e='shock' if t<1.5 else 'worry',turn=.05,gaze=(0,-1.4),hl=(-114,-116),hr=(114,-116),hrot=-3-3*w,mouth='o' if T<t<1.5 else 'wave' if t>1.5 else 'fake')
# ---------------- rooms for the call
def nroom(c,w=0,xo=0):
    m=lambda a,b: mix(a,b,w)
    bg(c,[m('#141A4A','#FFCF8F'),m('#2A2F78','#FFB98A'),m('#4B4190','#FF9F86')],[0,.5,.75])
    if w: glow(c,540,560,700,'#FFF3C4',.75*w)
    c.drawPath(rr(-60,1250,W+120,760,0),F(m('#1D1C50','#A85B4E'))); c.drawPath(rr(-60,1222,W+120,30,0),F(m('#5A55A6','#FFF0DA')))
    for i in range(12): c.drawPath(rr(-60,1250+i*66,W+120,5,0),F(m('#17163F','#92493F')))
    with at(c,xo,0):
        shape(c,rr(60,560,230,280,14),m('#6E6AC0','#FFF3DC'),8); grad(c,rr(80,580,190,240,6),['#0E1440','#3A3B8A'],580,820); c.drawCircle(206,650,24,F('#F3F6FF')); 
        for a,b in((110,620),(140,720),(230,760),(108,780)): c.drawCircle(a,b,3,F('#ffffff',.9))
        c.drawPath(rr(170,580,9,240,0),F(m('#6E6AC0','#FFF3DC'))); c.drawPath(rr(80,694,190,9,0),F(m('#6E6AC0','#FFF3DC')))
def mroom(c):
    bg(c,['#FFCF8F','#FFB98A','#FF9F86'],[0,.5,.75]); glow(c,540,560,700,'#FFF3C4',.75)
    c.drawPath(rr(-60,1250,W+120,760,0),F('#A85B4E')); c.drawPath(rr(-60,1222,W+120,30,0),F('#FFF0DA'))
    for i in range(12): c.drawPath(rr(-60,1250+i*66,W+120,5,0),F('#92493F'))
    shape(c,rr(800,800,230,20,6),'#8A4B3A',7)
    for x,h,k in((820,90,'#5CB7A8'),(866,110,'#F2B632')): shape(c,rr(x,800-h,38,h,5),k,6)
    # framed photo of small Milo
    shape(c,rr(930,690,92,110,6),'#8A4B3A',7); c.drawPath(rr(942,702,68,86,3),F('#CDEFFF')); 
    with at(c,974,752,.17): head(c,MILO,'happy',.1)
def mtable(c,x,y,two=1):
    shape(c,rr(x-250,y,560,44,12),'#C8774A',9,'#A65C38',rr(x-250,y+24,560,30,0)); c.drawPath(rr(x-226,y+48,512,700,0),F('#8F4D34')); c.drawPath(rr(x-226,y+48,512,12,0),F(INK,.3))
    for xx in(x-120,x+120):
        shape(c,oval(xx,y-4,86,15),'#ffffff',6); shape(c,poly([(xx-54,y-8),(xx-46,y-52,xx,y-54),(xx+46,y-52,xx+54,y-8)]),'#F2B84B',6,'#D8902F',poly([(xx-60,y-4),(xx,y-30,xx+60,y-4)]))
def phone(c,x,y,k,rot,lit=1,nm=None,back=0,btn=0):
    with at(c,x,y,k,rot):
        shape(c,rr(-40,-72,80,144,15),'#20244A',7)
        if not back:
            c.drawPath(rr(-32,-60,64,118,7),F('#BFEFFF' if lit else '#39407A'))
            if nm: c.drawPath(oval(0,-24,20,20),F('#C48AE0')); text(c,nm,0,18,23,INK,'lilita'); c.drawPath(oval(-15,40,10,10),F('#E8485A')); c.drawPath(oval(15,40,10,10),F('#4FB06A'))
            if btn: c.drawPath(rr(-32,-60,64,118,7),F('#FFF1CF')); c.drawPath(oval(0,0,28*btn,28*btn),F('#FF5A5F')); tri(c,5,0,15,'#ffffff',0)
        else: c.drawPath(oval(-20,-50,8,8),F('#8E98BC'))
# phone poses for Milo: v=0 looks at it, v=1 at the ear
def mil(c,x,y,k,g,v,ph,face,buzz=0,ring=0,btn=0,**kw):
    b=6*math.sin(g*120)*buzz
    p=dict(turn=.4,hl=(-112,-126),hr=(lerp(150,182,v)+b,lerp(-210,-340,v)),br=-1,hrot=lerp(8,7,v),gaze=(.9*(1-v),1.1*(1-v))); p.update(face); p.update(kw); who(c,x,y,k,g,ph,**p); hx,hy=hand(p,x,y,k)
    if v<.5: phone(c,hx+4*k,hy-52*k,k,lerp(8,-10,v),nm='MOM' if ring else None,lit=ring,btn=btn)
    else: phone(c,hx-6*k,hy-34*k,k,lerp(8,-14,v),back=1)
    if ring:
        for i in(0,1):
            q=(g*2.2+i*.5)%1
            for s in(-1,1): a0=-35 if s>0 else 145; P=skia.Path(); R=(70+70*q)*k; P.addArc(skia.Rect.MakeLTRB(hx-R,hy-52*k-R,hx+R,hy-52*k+R),a0,70); c.drawPath(P,S('#FFD23F',9*(1-q)+2,1-q))
def mumm(c,x,y,k,g,v,ph,**kw):
    p=dict(sp=MOM,flip=-1,turn=.3,hl=(-112,-126),hr=(lerp(120,182,v),lerp(-216,-340,v)),br=-1,hrot=4,e='ok'); p.update(kw); who(c,x,y,k,g,ph,**p); hx,hy=hand(p,x,y,k,-1); phone(c,hx+(6*k if v>.5 else 0),hy-(34 if v>.5 else 52)*k,k,14 if v>.5 else -8,back=v>.5)
# ---------------- 5 the call (tau in local seconds)
def call(c,u,g,live=1):
    with cam(c,1.0+.05*sm(u,0,4.5),540,1000):
        nroom(c,0,60); glow(c,700,1000,420,'#59B7F2',.18+.22*(u<1.0)); shadow(c,500,1378,235,34,.5)
        ring=.15<u<.95; v=sm(u,.95,1.2)*(1-sm(u,3.95,4.2)); f={}
        if u<.95: f=dict(e='worry' if u>.3 else 'ok',mouth='flat')
        elif u<2.3: f=dict(e='ok',mouth='flat',turn=.15,gaze=(-1,.4))
        elif u<2.75: f=dict(e='worry',mouth='flat',turn=-.05,gaze=(-1,.4))
        elif u<3.95: f=dict(e='brave',blink=0,mouth='flat',turn=.0,gaze=(-1,0))
        else: f=dict(e='ok',mouth='flat')
        if live: say(f,'m2',g,'flat')
        mil(c,490,1372,1.32,g,v,.6,f,buzz=ring*(math.sin(u*14)>0),ring=ring)
        if live and on('o1',g):
            q=env('o1',g)
            for i in range(3): P=skia.Path(); R=70+46*i; P.addArc(skia.Rect.MakeLTRB(790-R,900-R,790+R,900+R),-40,80); c.drawPath(P,S('#FFC4F0',10,max(0,q-.12*i)))
def f5(c,t,g): call(c,t,g)
# ---------------- 6 countdown split
P0,P1=.45,5.1
def split(c,dl,wd,L,R):
    # left and right halves with a white seam; wd=warmth of the left side, dl seam alpha
    c.save(); c.clipRect(skia.Rect.MakeLTRB(0,0,540,H)); L(c); c.restore()
    c.save(); c.clipRect(skia.Rect.MakeLTRB(540,0,W,H)); R(c); c.restore()
    if dl>0: c.drawPath(rr(530,-10,20,H+20,0),F(INK,dl)); c.drawPath(rr(535,-10,10,H+20,0),F('#ffffff',dl))
def f6(c,t,g):
    s=ease(ramp(t,0,.3)); q=ramp(t,P0,P1); n=10*(1-q); hot=sm(t,3.2,4.6)
    def L(c):
        with cam(c,1.0+.05*q,270,1000): 
            nroom(c,0,-20); shadow(c,260,1378,200,30,.5); st='worry' if t<2.6 else 'sad' if t<4.1 else 'brave'
            pr=sm(t,4.85,5.0)
            mil(c,250,1372,1.12,g,0,.6,btn=(1+.12*math.sin(t*9)*(t>2.4)-.3*pr)*sm(t,.5,.8),face=dict(e=st,turn=lerp(.4,.1,sm(t,2.4,2.8)),mouth='flat' if t<2.6 else 'wave' if t<4.1 else 'flat',gaze=(.9,1.1) if t<4.1 else (0,-.6)),hrot=lerp(8,2,sm(t,2.4,2.8))+1.2*math.sin(g*40)*hot,hr=(lerp(150,130,pr),lerp(-210,-225,pr)))
    def R(c):
        with cam(c,1.0+.05*q,810,1000):
            mroom(c); d=sm(t,1.1,1.9); look=sm(t,2.6,3.2)
            mumm(c,810,1400,1.08,g,1-sm(t,.5,.9),1.1,e='ok' if t<1.2 else 'sad' if t>1.7 else 'worry',mouth='soft' if t<1.2 else 'flat' if t<1.9 else 'frown',hrot=lerp(4,13,d),gaze=(0,1.2*d),turn=lerp(.3,.45,d))
            mtable(c,790,1330)
            c.drawPath(rr(540,-20,560,H+40,0),F('#3A2350',.32*d))
    with at(c,0,0): split(c,s,0,L,R)
    if s<1: c.drawPath(rr(540+540*s*0,0,0,0,0),F(INK))
    # ring on the seam
    k=pop(t,.2,.3)*(1+.10*hitp((t-P0)%((P1-P0)/10) if t>P0 else 1,0,.07)*(1+hot)); j=5*hot*math.sin(g*80)
    with at(c,540+j,690,k):
        col_=mix('#FFD23F','#FF4F5E',hot); c.drawPath(oval(0,0,128,128),F(INK)); c.drawPath(oval(0,0,104,104),S('#4A5080',22)); P=skia.Path(); P.addArc(skia.Rect.MakeLTRB(-104,-104,104,104),-90,-359.9*(1-q)); c.drawPath(P,S(col_,22))
        text(c,str(max(1,math.ceil(n-1e-6))) ,0,40,116,'#ffffff','lilita')
# ---------------- 7 last rewind + answer
def f7(c,t,g):
    if t<.95:
        q=ease(ramp(t,0,.95)); 
        if q<.12: f6(c,lerp(5.1,.3,q/.12),0)
        else: call(c,lerp(4.4,.2,(q-.12)/.88),0,0)
        return
    u=t-.95
    with cam(c,1.0+.07*sm(u,0,1.8),540,1000):
        w=.25*sm(u,.3,1.2); nroom(c,w,60); glow(c,700,1000,420,'#59B7F2',.35*(u<.4)); shadow(c,500,1378,235,34,.5); ring=u<.38; v=sm(u,.38,.58)
        f=dict(e='shock' if u<.3 else 'tender',turn=lerp(.4,.15,v),mouth='o' if u<.3 else 'soft'); say(f,'m3',g,'soft')
        if u>.5: f['tear']=min(.99,(u-.5)*.6)
        mil(c,490,1372,1.32,g,v,.6,f,buzz=ring*(math.sin(u*30)>0),ring=ring)
# ---------------- 8 together
def f8(c,t,g):
    w=.25+.75*sm(t,1.2,2.9); dl=1-sm(t,1.3,2.3); s=ease(ramp(t,0,.3)); ap=sm(t,1.4,3.2)
    with cam(c,1.0+.09*sm(t,1.4,7),540,1040):
        bob=math.sin(g*7)
        def L(c): nroom(c,w,-20)
        def R(c): mroom(c)
        split(c,dl,w,L,R)
        lx,rx=lerp(250,318,ap),lerp(822,762,ap); shadow(c,lx+5,1378,200,30,.4); shadow(c,rx,1400,190,28,.3)
        lg=t>2.1; f=dict(e='tender' if not lg else 'happy',turn=lerp(.15,.35,ap),mouth='soft'); say(f,'m4',g,'soft')
        if t>1.6 and not on('m4',g): f['mouth']='grin' if lg and math.sin(g*2.1)>-.3 else 'soft'
        a=math.sin(g*9)*(.5+.5*math.sin(g*2.1)); talk=t>1.35 and math.sin(g*1.7+1)>-.2; kit.TALK[0]=.25+.75*abs(math.sin(g*8.5))*(.6+.4*math.sin(g*3.1)) if not on('m4',g) else kit.TALK[0]
        c.save()
        if dl>0: c.clipRect(skia.Rect.MakeLTRB(540-0,0,W,H))
        mumm(c,rx,1390,1.08,g,1,1.1,e='happy' if t>.5 else 'ok',mouth='talk' if talk and not on('m4',g) else 'grin' if t>.5 else 'soft',hrot=5+3*a,turn=.3); mtable(c,rx+16,1345) if t<0 else None
        c.restore(); c.save()
        if dl>0: c.clipRect(skia.Rect.MakeLTRB(0,0,540,H))
        say(f,'m4',g,'soft'); mil(c,lx,1372,1.12,g,1,.6,f,hrot=7-3*a*lg)
        c.restore()
        r=rnd(12)
        for i in range(9):
            t0=2.3+i*.45; q=t-t0; x=(540,150,930,430,660,540,250,840,540)[i]; sz=r.uniform(.6,1.15)
            if 0<q<2.4:
                with at(c,x+22*math.sin(q*3+i),(840 if i in(0,3,4,5,8) else 720)-170*q,sz*1.3*pop(q,0,.25)*(1-sm(q,1.9,2.4)),12*math.sin(q*2)): shape(c,poly([(0,46),(-52,8,-36,-18),(-18,-38,0,-12),(18,-38,36,-18),(52,8,0,46)]),'#FF5A6E',6,'#ffffff',oval(-18,-14,8,6))
SCN=[f1,f2,f3,fa,fb,fc,fd,f5,f6,f7,f8]
def caps(c,g):
    if inr(g) and g>26: return
    for a,b,s,k in CT:
        if a<=g<b:
            z=108 if tw(s,108)<960 else 108*960/tw(s,108)
            with at(c,W/2,1590,lerp(.82,1,back(ramp(g,a,a+.13))) if a else 1): text(c,s,0,0,z,k,ow=15)
def scene(c,i,g): c.save(); SCN[i](c,max(0,g-CUT[i]),g); c.restore()
WH={1:-1,2:-1,3:-1}
def vhs(c,g,a,b):
    img=kit.SURF[0].makeImageSnapshot(); n=int(g*FPS); r=rnd(n); e=min(1,(g-a)/.05+.5)
    y=0
    while y<H:
        h=r.randint(40,240); dx=r.choice([0,0,r.uniform(-26,26),r.uniform(-60,60)])*e
        if abs(dx)>2: c.drawImageRect(img,skia.Rect.MakeLTRB(0,y,W,min(H,y+h)),skia.Rect.MakeLTRB(dx,y,W+dx,min(H,y+h)),skia.SamplingOptions(),None)
        y+=h
    c.drawPath(rr(0,0,W,H,0),F('#5AA8FF',.13*e))
    for i in range(0,H,8): c.drawRect(skia.Rect.MakeXYWH(0,i,W,2.5),F('#0A0F2A',.16))
    for i in range(3):
        yy=(r.random()*.2+i*.37+g*1.9)%1*H; hh=r.randint(10,46); c.drawRect(skia.Rect.MakeXYWH(0,yy,W,hh),F('#ffffff',.22))
        for j in range(26): c.drawRect(skia.Rect.MakeXYWH(r.randint(0,W),yy+r.randint(-10,hh+10),r.randint(20,120),4),F('#ffffff',.75))
    if b-a>.3: tri(c,W/2+90,1010,170*(1+.05*math.sin(g*40)),'#ffffff',16)
def frame(c,n):
    g=n/FPS; i=max(k for k in range(len(SCN)) if g>=CUT[k]-1e-6); d=g-CUT[i]; T=6/FPS
    if i in WH and d<T:
        u=1-max(0,1-(d+1/FPS)/T)**2.4; c.save(); c.translate(-W*u,0); c.clipRect(skia.Rect.MakeWH(W,H)); scene(c,i-1,CUT[i]-1/FPS); c.restore(); c.save(); c.translate(W*(1-u),0); c.clipRect(skia.Rect.MakeWH(W,H)); scene(c,i,g); c.restore()
    else: scene(c,i,g)
    if i==7 and d<.2: c.drawPath(rr(0,0,W,H,0),F('#05061A',1-d/.2))
    w=inr(g)
    if w: vhs(c,g,*w)
    for h in(1.95,7.45,27.55): 
        if h<=g<h+.12: c.drawPath(rr(0,0,W,H,0),F('#ffffff',.55*(1-(g-h)/.12)))
    counter(c,g); caps(c,g)
    if g>CUT[-1]-.2: c.drawPath(rr(0,0,W,H,0),F('#FFE3BE',.0))
def seg(a):
    k,n0,n1=a; s=skia.Surface(W,H); c=s.getCanvas(); kit.SURF[0]=s
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgra','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-threads','1',f'seg{k}.mp4'],stdin=subprocess.PIPE)
    for n in range(n0,n1): c.clear(col('#000000')); frame(c,n); p.stdin.write(s.toarray(colorType=skia.kBGRA_8888_ColorType).tobytes())
    p.stdin.close(); p.wait(); return k
def still(n):
    s=skia.Surface(W,H); c=s.getCanvas(); kit.SURF[0]=s; frame(c,n); s.makeImageSnapshot().save(f'{D}/st/{n:04d}.png',skia.kPNG)
if __name__=='__main__':
    from multiprocessing import Pool
    if sys.argv[1]=='st':
        os.makedirs('st',exist_ok=True); [os.remove('st/'+f) for f in os.listdir('st')]
        with Pool(4) as p: p.map(still,[round(float(x)*FPS) for x in sys.argv[2].split(',')])
    else:
        K=12; b=[N*k//K for k in range(K+1)]
        with Pool(4) as p:
            for k in p.imap_unordered(seg,[(k,b[k],b[k+1]) for k in range(K) if len(sys.argv)<3 or str(k) in sys.argv[2].split(',')]): print('seg',k,flush=True)
        open('segs.txt','w').write(''.join(f"file 'seg{k}.mp4'\n" for k in range(K))); subprocess.run('ffmpeg -y -loglevel error -f concat -safe 0 -i segs.txt -c copy video.mp4',shell=True,check=True)
