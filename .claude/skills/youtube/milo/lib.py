from com import *
import kit
def hand(p,x,y,k,flip=1):
    dy=p.get('dy',0); hipy=-118+dy; sh=(74,-148); hr=p.get('hr',(116,-128)); e,h=ik(sh,(hr[0],hr[1]-hipy),86,86,p.get('br',-1)); dx,dy2=h[0]-e[0],h[1]-e[1]; d=max(1,math.hypot(dx,dy2)); q=(h[0]+dx/d*36,h[1]+dy2/d*36)
    a=math.radians(p.get('lean',0)); q=(q[0]*math.cos(a)-q[1]*math.sin(a),q[0]*math.sin(a)+q[1]*math.cos(a)+hipy); return x+q[0]*k*flip,y+q[1]*k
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
def park(c,t=0):
    bg(c,['#2F8FE8','#8FD6FF','#EAFBD8'],[0,.42,.64]); glow(c,860,500,360,'#FFF3B0',.9); c.drawCircle(860,500,80,F('#FFF8DA')); clouds(c,[470,640],seed=6)
    for x,s in((90,1.1),(960,1.25),(720,.8)): 
        with at(c,x,1235,s): shape(c,rr(-18,-160,36,170,6),'#8A5A3A',8); shape(c,oval(0,-250,120,130),'#4FB06A',9,'#3C9457',oval(-46,-220,90,130))
    c.drawPath(rr(-60,1230,W+120,760,0),F('#7CCB6E')); c.drawPath(rr(-60,1230,W+120,14,0),F('#5DAE55')); c.drawPath(rr(-60,1300,W+120,400,0),F('#EFDDBB')); c.drawPath(rr(-60,1300,W+120,10,0),F('#CDB88F'))
def star(c): 
    p=[(math.sin(i*math.pi/5)*(52 if i%2==0 else 23),-math.cos(i*math.pi/5)*(52 if i%2==0 else 23)) for i in range(10)]; shape(c,poly(p),'#FFD23F',9)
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
