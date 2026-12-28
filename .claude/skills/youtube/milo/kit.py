import skia, math, os
W,H=1080,1920
D=os.path.dirname(os.path.abspath(__file__))
INK='#141A33'
def clamp(x,a=0.,b=1.): return max(a,min(b,x))
def lerp(a,b,u): return a+(b-a)*u
def ramp(t,a,b): return clamp((t-a)/(b-a))
def ease(u): u=clamp(u); return u*u*(3-2*u)
def sm(t,a,b): return ease(ramp(t,a,b))
def back(u,k=1.9): u=clamp(u); return 1+(k+1)*(u-1)**3+k*(u-1)**2
def pop(t,a,d=.3): return 0. if t<a else back(ramp(t,a,a+d))
def rgb(h): h=h.lstrip('#'); return [int(h[i:i+2],16) for i in(0,2,4)]
def col(h,a=1.): r,g,b=rgb(h); return skia.Color(r,g,b,int(255*clamp(a)))
def mix(a,b,u): x,y=rgb(a),rgb(b); return '#%02x%02x%02x'%tuple(int(lerp(p,q,clamp(u))) for p,q in zip(x,y))
def dark(h,f=.8): return '#%02x%02x%02x'%tuple(int(v*f) for v in rgb(h))
def F(c,a=1.): return skia.Paint(AntiAlias=True,Color=col(c,a))
def S(c,w,a=1.): return skia.Paint(AntiAlias=True,Color=col(c,a),Style=skia.Paint.kStroke_Style,StrokeWidth=w,StrokeCap=skia.Paint.kRound_Cap,StrokeJoin=skia.Paint.kRound_Join)
def poly(pts,close=True):
    p=skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]:
        if len(q)==2:p.lineTo(*q)
        elif len(q)==4:p.quadTo(*q)
        else:p.cubicTo(*q)
    if close:p.close()
    return p
def oval(x,y,rx,ry): p=skia.Path(); p.addOval(skia.Rect.MakeLTRB(x-rx,y-ry,x+rx,y+ry)); return p
def rr(x,y,w,h,r): p=skia.Path(); p.addRoundRect(skia.Rect.MakeXYWH(x,y,w,h),r,r); return p
def shape(c,p,fill,ow=8,sh=None,shp=None,hi=None,hip=None):
    if ow: c.drawPath(p,S(INK,ow*2))
    c.drawPath(p,F(fill))
    if shp or hip:
        c.save(); c.clipPath(p,doAntiAlias=True)
        if shp: c.drawPath(shp,F(sh or dark(fill,.82)))
        if hip: c.drawPath(hip,F(hi or '#ffffff',.35))
        c.restore()
def grad(c,p,cs,y0,y1,x0=0,x1=0,pos=None):
    c.drawPath(p,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([(x0,y0),(x1,y1)],[col(k) for k in cs],pos)))
def bg(c,cs,pos=None): grad(c,rr(-200,-200,W+400,H+400,0),cs,0,H,pos=pos)
def glow(c,x,y,r,k,a=.5):
    c.drawCircle(x,y,r,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial((x,y),r,[col(k,a),col(k,a*.35),col(k,0)],[0,.45,1])))
TALK=[1.]
_f={}
def font(n,s):
    if n not in _f:_f[n]=skia.Typeface.MakeFromFile(f'{D}/f/{n}.ttf')
    f=skia.Font(_f[n],s); f.setSubpixel(True); return f
def tw(s,z,n='baloo'): return font(n,z).measureText(s)
def text(c,s,x,y,z,k='#ffffff',n='baloo',ow=0,ok=INK,al='c',a=1.):
    f=font(n,z); w=f.measureText(s); x0=x-(w/2 if al=='c' else w if al=='r' else 0)
    if ow: c.drawString(s,x0,y,f,S(ok,ow*2,a))
    c.drawString(s,x0,y,f,F(k,a))
def caption(c,s,y=1505,z=86):
    ls=s.split('\n')
    for i,l in enumerate(ls): text(c,l,W/2,y+i*z*1.06,z,ow=13)
def shadow(c,x,y,rx,ry=None,a=.25): c.drawPath(oval(x,y,rx,ry or rx*.2),F(INK,a))
class at:
    def __init__(s,c,x=0,y=0,k=1,r=0,sx=1,sy=1): s.c=c;s.v=(x,y,k,r,sx,sy)
    def __enter__(s): x,y,k,r,sx,sy=s.v; s.c.save(); s.c.translate(x,y); s.c.rotate(r); s.c.scale(k*sx,k*sy)
    def __exit__(s,*a): s.c.restore()
# ---------- person rig: feet at (0,0), about 640 high
MILO=dict(skin='#FFE8CC',hair='#3A2A3F',top='#3E7BEA',top2='#2C5FC4',leg='#2B3358',shoe='#F4F6FF',sole='#FF5A5F',hood=1,blush='#FF9E8A')
MOM=dict(skin='#FFE0C4',hair='#C9CCDC',top='#C48AE0',top2='#A56BC6',leg='#5B4A86',shoe='#8A3F63',sole='#5E2844',hood=0,skirt='#6A5AA8',blush='#FF9E8A')
def ik(a,b,l1,l2,bend):
    dx,dy=b[0]-a[0],b[1]-a[1]; d=max(1,math.hypot(dx,dy)); m=min(d,l1+l2-1)
    if d>m: b=(a[0]+dx/d*m,a[1]+dy/d*m); d=m
    k=(l1*l1-l2*l2+d*d)/(2*d); h=math.sqrt(max(0,l1*l1-k*k)); ux,uy=(b[0]-a[0])/d,(b[1]-a[1])/d
    return (a[0]+ux*k-uy*h*bend,a[1]+uy*k+ux*h*bend),b
def limb(c,pts,w,k,ow=8,shade=None):
    p=poly([pts[0],(pts[1][0],pts[1][1],pts[2][0],pts[2][1])],0) if 0 else poly(pts,0)
    c.drawPath(p,S(INK,w+ow*2)); c.drawPath(p,S(k,w))
    if shade: c.save(); c.translate(-w*.2,w*.12); q=S(shade,w*.34); c.drawPath(p,q); c.restore()
def arm(c,sp,sh,hd,bend,fist=0,behind=0,la=86):
    e,h=ik(sh,hd,la,la,bend); k=sp['top'] if not behind else sp['top2']
    limb(c,[sh,e,h],56,k,shade=None if behind else sp['top2'])
    dx,dy=h[0]-e[0],h[1]-e[1]; d=max(1,math.hypot(dx,dy)); ux,uy=dx/d,dy/d
    cx,cy=h[0]+ux*8,h[1]+uy*8
    q=poly([(cx-uy*29,cy+ux*29),(cx+uy*29,cy-ux*29)],0); c.drawPath(q,S(INK,38)); 
    hx,hy=h[0]+ux*36,h[1]+uy*36; g=oval(hx,hy,31,31); th=oval(hx+uy*22*bend+ux*4,hy-ux*22*bend+uy*4,14,14)
    c.drawPath(g,S(INK,16)); c.drawPath(th,S(INK,16)); c.drawPath(th,F(sp['skin'])); c.drawPath(g,F(sp['skin']))
    c.drawPath(q,S(sp['top2'],22))
    if fist:
        for i in(-9,3,15): c.drawPath(poly([(hx+ux*30-uy*i,hy+uy*30+ux*i),(hx+ux*16-uy*i,hy+uy*16+ux*i)],0),S(INK,5))
    return hx,hy
def leg(c,sp,hp,ft,bend=-1,behind=0,rot=0):
    k,f=ik(hp,(ft[0],ft[1]-34),62,62,bend); limb(c,[hp,k,f],62,dark(sp['leg'],.78) if behind else sp['leg'])
    with at(c,f[0],f[1]+34,1,rot):
        p=poly([(-36,-44),(26,-44),(34,-30,60,-26),(72,-20,70,-8),(-38,-8)]); shape(c,p,sp['shoe'] if not behind else dark(sp['shoe'],.8),8)
        q=rr(-42,-14,116,16,7); c.drawPath(q,S(INK,14)); c.drawPath(q,F(sp['sole'] if not behind else dark(sp['sole'],.8)))
def face(c,sp,e='ok',turn=.35,gaze=(0,0),blink=0,tear=0,mouth=None):
    ox=52*turn; ey=6
    E=dict(ok=(1,-6,0,'smile'),fake=(1,-6,11,'fake'),shock=(1.32,-34,0,'o'),sad=(.94,-5,21,'frown'),brave=(.82,8,-17,'flat'),happy=(0,-4,0,'grin'),tender=(0,-8,13,'soft'),worry=(1.08,-9,18,'wave'))[e]
    op,by,ang,mo=E; mo=mouth or mo
    for s in(-1,1):
        x=ox+s*62*(1-.12*abs(turn)); 
        c.drawPath(oval(x+s*26,ey+48,25,14),F(sp['blush'],.55))
        if op*(1-blink)<.12:
            c.drawPath(poly([(x-23,ey+8),(x,ey-20,x+23,ey+8)],0) if e in('happy','tender') else poly([(x-22,ey),(x,ey+12,x+22,ey)],0),S(INK,10))
        else:
            r=op*(1-blink); c.drawPath(oval(x,ey,21,29*r),F(INK)); gx,gy=gaze[0]*6,gaze[1]*6
            c.drawPath(oval(x+7+gx,ey-11*r+gy,8,10*min(1,r)),F('#ffffff')); c.drawPath(oval(x-6+gx,ey+11*r+gy,4.5,5),F('#ffffff',.85))
            if tear and e=='sad': c.drawPath(poly([(x-16,ey+24),(x,ey+31,x+16,ey+24)],0),S('#8FD8FF',7))
        a=math.radians(ang)*s; yb=ey-46+by+ (0)
        c.drawPath(poly([(x-24*math.cos(a),yb-24*math.sin(a)),(x,yb-8,x+24*math.cos(a),yb+24*math.sin(a))],0),S(sp['hair'] if sp is not MOM else '#8E90A8',11))
    if sp is MOM:
        for s in(-1,1): c.drawPath(oval(ox+s*60,ey+2,44,40),S('#7A3E8E',6)); 
        c.drawPath(poly([(ox-17,ey-2),(ox+17,ey-2)],0),S('#7A3E8E',6))
    mx,my=ox*1.15,ey+66
    if sp.get('vest'): c.drawPath(poly([(mx-44,my-12),(mx-22,my-34,mx,my-22),(mx+22,my-34,mx+44,my-12),(mx+20,my-10,mx,my-14),(mx-20,my-10,mx-44,my-12)]),F(sp['hair']))
    if mo=='smile': c.drawPath(poly([(mx-24,my-3),(mx,my+18,mx+24,my-3)],0),S(INK,9))
    if mo=='soft': c.drawPath(poly([(mx-20,my),(mx,my+15,mx+20,my)],0),S(INK,9))
    if mo=='frown': c.drawPath(poly([(mx-22,my+12),(mx,my-10,mx+22,my+12)],0),S(INK,9))
    if mo=='flat': c.drawPath(poly([(mx-20,my+2),(mx+20,my+2)],0),S(INK,9))
    if mo=='wave': c.drawPath(poly([(mx-24,my+4),(mx-12,my-8,mx,my+3),(mx+12,my+13,mx+24,my+1)],0),S(INK,9))
    if mo=='o': shape(c,oval(mx,my+8,16,21),'#7A1F33',4)
    if mo=='talk':
        o=8+26*TALK[0]; shape(c,poly([(mx-24,my-6),(mx,my+1,mx+24,my-6),(mx+20,my+o,mx,my+o),(mx-20,my+o,mx-24,my-6)]),'#7A1F33',4,'#FF7C88',oval(mx,my+o,16,o*.36))
    if mo=='sadtalk':
        o=6+24*TALK[0]; shape(c,oval(mx,my+6,17-3*TALK[0],o*.62+3),'#7A1F33',4,'#FF7C88',oval(mx,my+6+o*.7,13,o*.3))
    if mo=='cry': shape(c,poly([(mx-24,my+26),(mx-22,my-8,mx,my-8),(mx+22,my-8,mx+24,my+26),(mx+12,my+18,mx,my+20),(mx-12,my+18,mx-24,my+26)]),'#7A1F33',4)
    if mo=='grin': shape(c,poly([(mx-36,my-10),(mx,my+2,mx+36,my-10),(mx+30,my+36,mx,my+36),(mx-30,my+36,mx-36,my-10)]),'#7A1F33',4,'#FF7C88',oval(mx,my+38,24,16))
    if mo=='fake':
        p=rr(mx-34,my-12,68,28,12); shape(c,p,'#ffffff',4)
        for i in(-17,0,17): c.drawPath(poly([(mx+i,my-12),(mx+i,my+16)],0),S(INK,3.5))
        c.drawPath(poly([(mx-34,my+2),(mx+34,my+2)],0),S(INK,3.5))
    if tear:
        for s in((1,) if tear<2 else(-1,1)):
            x=ox+s*70; y=ey+34+26*(tear%1 if tear<1 else 1); c.drawPath(poly([(x,y-16),(x+18,y+10,x,y+18),(x-18,y+10,x,y-16)]),F('#7CCBFF')); c.drawPath(oval(x-3,y+7,3,5),F('#fff'if 0 else'#ffffff',.9))
def head(c,sp,e='ok',turn=.35,rot=0,**k):
    with at(c,0,0,1,rot):
        hd=poly([(-160,-10),(-160,-140,0,-150),(160,-140,160,-10),(156,138,0,140),(-156,138,-160,-10)])
        if sp is MOM: shape(c,oval(-34*turn,-178,66,58),sp['hair'],8,'#A9ADC4',oval(-60,-160,60,50))
        else:
            if sp.get('nocurl'): cu=skia.Path()
            else: cu=poly([(6-20*turn,-140),(-30,-190,2,-222),(38,-250,58,-216),(70,-188,40,-184),(24,-184,26,-200)],0); c.drawPath(cu,S(INK,38)); c.drawPath(cu,S(sp['hair'],22))
        if turn>-.5: shape(c,oval(-152,22,30,36),sp['skin'],8,dark(sp['skin'],.86),oval(-150,24,14,20))
        if turn<.2: shape(c,oval(152,22,30,36),sp['skin'],8,dark(sp['skin'],.86),oval(150,24,14,20))
        shape(c,hd,sp['skin'],8,mix(sp['skin'],'#F2A97E',.42),poly([(-170,-160),(-170,160),(170,160),(170,60),(120,122,10,118),(-120,110,-122,-160)]))
        c.save(); c.clipPath(hd,doAntiAlias=True)
        x=40*turn
        hr=poly([(-170,40),(-138,30,-132+x*.5,-30),(-100+x,-62,-52+x,-58),(-10+x,-54,16+x,-84),(70+x,-54,128+x*.4,-48),(140,0,172,30),(180,-170),(-180,-170)]) if sp is not MOM else poly([(-170,50),(-136,20,-124+x*.5,-34),(-40+x,-60,-6+x,-112),(60+x,-50,126+x*.4,-34),(140,10,172,50),(180,-170),(-180,-170)])
        c.drawPath(hr,S(INK,14)); c.drawPath(hr,F(sp['hair'])); c.drawPath(poly([(-92+x,-104),(-30+x,-140,50+x,-122)],0),S(mix(sp['hair'],'#ffffff',.28),13)); c.restore()
        face(c,sp,e,turn,**k)
def person(c,x,y,k=1.,sp=MILO,e='ok',turn=.35,flip=1,lean=0,hrot=0,hy=0,hl=(-116,-128),hr=(116,-128),bl=1,br=-1,fl=(-44,0),fr=(44,0),dy=0,fist=0,front='r',stain=0,armr=1,arml=1,heady=0,**kw):
    with at(c,x,y,k,0,flip):
        hipy=-118+dy
        leg(c,sp,(-32,hipy),fl,-1,1); leg(c,sp,(32,hipy),fr,-1,0)
        with at(c,0,hipy,1,lean):
            sl,sr=(-70,-152),(74,-148); loc=lambda p:(p[0],p[1]-hipy)
            if arml: arm(c,sp,sl,loc(hl),bl,fist,1)
            if front!='r' and armr: arm(c,sp,sr,loc(hr),br,fist,1)
            if sp['hood']: shape(c,oval(-4,-184,104,44),sp['top2'],8)
            b=poly([(-62,-196),(0,-208,62,-196),(92,-180,92,-120),(98,-40,96,14),(0,30,-96,14),(-98,-40,-92,-120),(-92,-180,-62,-196)])
            shape(c,b,sp['top'],8,sp['top2'],poly([(-110,-210),(-110,40),(110,40),(110,-6),(-30,0,-46,-90),(-50,-170,-70,-210)]))
            c.save(); c.clipPath(b,doAntiAlias=True)
            if sp['hood']:
                c.drawPath(poly([(-100,-10),(0,8,100,-10),(100,50),(-100,50)]),F(sp['top2'])); c.drawPath(poly([(-100,-10),(0,8,100,-10)],0),S(INK,5))
                pk=poly([(-44,-24),(-34,-76),(50,-76),(60,-24)]); c.drawPath(pk,F(mix(sp['top'],'#ffffff',.1))); c.drawPath(pk,S(INK,5))
                for s in(-1,1): c.drawPath(poly([(14+s*20,-190),(14+s*24,-160,14+s*18,-128)],0),S('#ffffff',7)); c.drawPath(oval(14+s*18,-124,6,8),F('#ffffff'))
            else:
                c.drawPath(poly([(6,-200),(10,-90,4,30)],0),S(INK,5)); 
                for yy in(-140,-90,-40): c.drawPath(oval(22,yy,7,7),F('#FFF1B8'))
                c.drawPath(poly([(-34,-206),(10,-150),(50,-206)]),F('#FFF6EC')); c.drawPath(poly([(-34,-206),(10,-150),(50,-206)],0),S(INK,5))
            if stain:
                c.drawPath(poly([(-30,-140),(10,-170,46,-138),(70,-110,44,-92),(40,-40,30,-88),(10,-70,4,-20),(-6,-70,-20,-92),(-50,-110,-30,-140)]),F('#7A4A2B',.92))
            c.restore()
            if sp.get('vest'):
                c.save(); c.clipPath(b,doAntiAlias=True)
                for q in(poly([(-110,-210),(-44,-204),(8,-70),(8,40),(-110,40)]),poly([(110,-210),(62,-204),(8,-70),(8,40),(110,40)])): c.drawPath(q,F('#2A2F4F')); c.drawPath(q,S(INK,5))
                c.restore(); shape(c,poly([(10,-186),(-26,-204),(-26,-164),(10,-182),(46,-164),(46,-204)]),'#E8485A',6)
            if 'skirt' in sp:
                sk=poly([(-90,-8),(0,12,90,-8),(112,86),(0,106,-112,86)]); shape(c,sk,sp['skirt'],8,dark(sp['skirt'],.82),poly([(-120,-10),(-40,-6),(-30,110),(-130,110)]))
            if front=='r' and 0: pass
            with at(c,14,-300+heady,1): head(c,sp,e,turn,hrot,**kw)
            if front=='r' and armr: arm(c,sp,sr,loc(hr),br,fist,0)
def pill(c,n,mult,y=196,k=1.,col1='#FFD23F',hot=0):
    with at(c,W/2,y,k):
        a=f'"I\'m fine" × {n}'; w=max(tw(a,46)+70,tw(mult,150,'lilita')+80)
        p=rr(-tw(a,46)/2-34,-46,tw(a,46)+68,70,35); c.drawPath(p,F(INK,.92)); text(c,a,0,4,46)
        text(c,mult,0,162,150,col1,'lilita',ow=14)
        text(c,'STRONGER',0,222,54,'#ffffff','lilita',ow=9)

WAITER=dict(skin='#F6CFA6',hair='#2A2230',top='#F4F6FF',top2='#CDD4EA',leg='#22263F',shoe='#3A3F5C',sole='#1C2036',hood=0,vest=1,nocurl=1,blush='#F29A7C')
SURF=[None]
