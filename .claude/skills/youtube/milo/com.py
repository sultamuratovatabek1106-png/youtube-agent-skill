from scenes import *
import kit
def mp(a,b,u):
    o=dict(a); o.update({k:(tuple(lerp(p,q,u) for p,q in zip(a.get(k,v),v)) if isinstance(v,tuple) else lerp(a.get(k,0),v,u) if isinstance(v,(int,float)) else v) for k,v in b.items() if k in a}); return o
def blink(t,ph=0,per=2.6): u=((t+ph)%per); return max(0,1-abs(u-.09)/.07) if u<.18 else 0
def who(c,x,y,k,t,ph=0,**p):
    b=math.sin((t+ph)*4.2); p['dy']=p.get('dy',0)+1.6*b; p['heady']=p.get('heady',0)+2.6*math.sin((t+ph)*4.2-.7); p.setdefault('blink',blink(t,ph)); person(c,x,y,k,**p)
class cam:
    def __init__(s,c,z=1,cx=W/2,cy=H/2,dx=0,dy=0,r=0): s.c=c;s.v=(z,cx,cy,dx,dy,r)
    def __enter__(s): z,cx,cy,dx,dy,r=s.v; s.c.save(); s.c.translate(cx+dx,cy+dy); s.c.rotate(r); s.c.scale(z,z); s.c.translate(-cx,-cy)
    def __exit__(s,*a): s.c.restore()
def shake(t,t0,amp,dec=.18):
    if t<t0: return 0,0
    e=amp*math.exp(-(t-t0)/dec); return e*math.sin((t-t0)*95),e*math.cos((t-t0)*83)
def plus(c,x,y,t,t0,s='+1%',z=120,k='#5CF08A',life=.9,r=8):
    u=t-t0
    if 0<=u<life:
        with at(c,x,y-150*(1-math.exp(-u*3)),pop(u,0,.18)*(1-sm(u,life-.2,life)),r): text(c,s,0,0,z,k,'lilita',ow=14)
def dust(c,x,y,t,t0,n,seed,k='#FFF3DC',sp=420,life=.8,r0=30,up=.6):
    u=t-t0
    if not 0<=u<life: return
    r=rnd(seed)
    for i in range(n):
        a=r.uniform(math.pi*(1),math.pi*2); v=sp*r.uniform(.35,1); d=(1-math.exp(-u*4))/4*4; q=r0*r.uniform(.5,1.2)*(1-u/life)**.6
        c.drawPath(oval(x+math.cos(a)*v*d*.8,y+math.sin(a)*v*d*up,q,q*.85),F(k,.95))
def chunks(c,x,y,t,t0,n,seed,k,sp=700,life=1.1,s0=18):
    u=t-t0
    if not 0<=u<life: return
    r=rnd(seed)
    for i in range(n):
        vx=r.uniform(-1,1)*sp; vy=-r.uniform(.4,1.1)*sp; s=s0*r.uniform(.5,1.2); px,py=x+r.uniform(-90,90)+vx*u,y+r.uniform(-150,150)+vy*u+1500*u*u
        if py<1420:
            with at(c,px,py,1,r.uniform(-400,400)*u): shape(c,rr(-s,-s*.7,2*s,1.4*s,3),r.choice(k),5)
def hitp(t,t0,d=.12): return 0 if t<t0 else math.exp(-(t-t0)/d)
