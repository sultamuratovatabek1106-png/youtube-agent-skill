from kit import *
import kit
DOG=dict(fur='#EFA24B',fur2='#CF7F30',ear='#A85A2A',cream='#FFF1DC',collar='#E8485A')
TNG='#FF7C88'
def dear(c,s,ang,k=1.):
    with at(c,s*88,-74,k,s*-ang,s):
        shape(c,poly([(-26,-18),(10,-46,48,-10),(84,40,72,104),(58,146,26,122),(-8,86,-26,-18)]),DOG['ear'],8,dark(DOG['ear'],.82),poly([(-40,-60),(-10,-60),(20,40,30,150),(-40,150)]))
def dhead(c,e='ok',turn=.2,rot=0,mouth='smile',ear=0,gaze=(0,0),blink=0,lick=0):
    ox=46*turn
    with at(c,0,0,1,rot):
        dear(c,-1,ear*.9+4*turn); dear(c,1,ear-4*turn)
        hd=poly([(-118,0),(-122,-112,0,-118),(122,-112,118,0),(116,92,0,100),(-116,92,-118,0)])
        shape(c,hd,DOG['fur'],8,DOG['fur2'],poly([(-130,-120),(-130,110),(130,110),(130,60),(70,88,0,84),(-90,78,-92,-110)]))
        c.save(); c.clipPath(hd,doAntiAlias=True)
        c.drawPath(poly([(ox-18,-130),(ox-30,-60,ox-34,20),(ox+34,20),(ox+30,-60,ox+18,-130)]),F(DOG['cream']))
        c.drawPath(oval(ox+62,-18,46,50),F(DOG['ear'],.55)); c.restore()
        # muzzle
        mx,my=ox*1.25,44; tk=kit.TALK[0]
        jaw=dict(talk=8+44*tk,woof=62,pant=34,grin=26,smile=0,flat=0,sad=0,o=22)[mouth]
        if jaw>3:
            w=dict(woof=44,o=22).get(mouth,46); shape(c,poly([(mx-w,my+14),(mx-w,my+22+jaw,mx,my+26+jaw),(mx+w,my+22+jaw,mx+w,my+14)]),'#7A1F33',7,TNG,oval(mx,my+30+jaw,w*.68,jaw*.52))
            if mouth=='pant':
                shape(c,poly([(mx-22,my+36),(mx+22,my+36),(mx+26,my+94+lick,mx,my+98+lick),(mx-26,my+94+lick,mx-22,my+36)]),TNG,6); c.drawPath(poly([(mx,my+46),(mx,my+76+lick)],0),S(dark(TNG,.8),5))
        mz=poly([(mx,my-34),(mx+62,my-32,mx+66,my+8),(mx+62,my+36,mx+22,my+32),(mx,my+26),(mx-22,my+32),(mx-62,my+36,mx-66,my+8),(mx-62,my-32,mx,my-34)]); shape(c,mz,DOG['cream'],6,'#F0D9B8',poly([(mx-80,my+18),(mx,my+18,mx+80,my+10),(mx+80,my+60),(mx-80,my+60)]))
        c.drawPath(poly([(mx,my-6),(mx,my+24)],0),S(INK,6))
        if mouth in('smile','pant','grin'):
            for s in(-1,1): c.drawPath(poly([(mx+s*62,my+6),(mx+s*76,my-2,mx+s*74,my-14)],0),S(INK,6))
        for s in(-1,1):
            for q in((26,8),(38,16),(42,2)): c.drawPath(oval(mx+s*q[0],my+q[1],3,3),F('#C99C6B'))
        shape(c,oval(mx,my-20,25,18),'#2A2233',4); c.drawPath(oval(mx-8,my-27,8,5),F('#ffffff',.75))
        # eyes
        for s in(-1,1):
            x=ox+s*52; y=-22; op=dict(ok=1,wide=1.28,sad=1.14,happy=0,tender=0,mad=.82)[e]*(1-blink)
            if op<.12: c.drawPath(poly([(x-20,y+8),(x,y-18,x+20,y+8)],0) if e in('happy','tender') else poly([(x-18,y),(x,y+11,x+18,y)],0),S(INK,9))
            else:
                if e=='wide': c.drawPath(oval(x,y,26,32),F('#ffffff')); c.drawPath(oval(x,y,26,32),S(INK,6))
                c.drawPath(oval(x+gaze[0]*5,y+gaze[1]*5,18,24*min(1.1,op)),F(INK))
                if op>.6: c.drawPath(oval(x+6+gaze[0]*8,y-9+gaze[1]*8,7.5,9),F('#ffffff')); c.drawPath(oval(x-6+gaze[0]*8,y+9+gaze[1]*8,4,4.5),F('#ffffff',.85))
                if e=='sad' and op>.6: c.drawPath(oval(x+2,y+14,9,5),F('#BFE6FF',.8))
            a=math.radians(dict(sad=24,mad=-24,tender=12).get(e,0))*s; by=y-(48 if e in('wide','sad') else 38)
            c.drawPath(poly([(x-13*math.cos(a),by-13*math.sin(a)),(x+13*math.cos(a),by+13*math.sin(a))],0),S(DOG['ear'],14))
def tail(c,x,y,g,wag=1,base=-40,k=1.):
    a=base+34*wag*math.sin(g*17)
    with at(c,x,y,k,a):
        p=poly([(0,0),(-30,-50,-14,-112)],0); c.drawPath(p,S(INK,50)); c.drawPath(p,S(DOG['fur'],34)); q=poly([(-19,-84),(-17,-98,-14,-112)],0); c.drawPath(q,S(DOG['cream'],34))
def collar(c,x,y,rx,r=0):
    with at(c,x,y,1,r):
        p=poly([(-rx,-6),(0,22,rx,-6)],0); c.drawPath(p,S(INK,38)); c.drawPath(p,S(DOG['collar'],23)); shape(c,oval(0,30,17,18),'#FFD23F',6)
def paw(c,x,y,h,w=38,k=None,lift=0):
    k=k or DOG['fur']; limb(c,[(x,y-h),(x,y-h*.5-lift),(x+2,y-20-lift)],w,k); shape(c,poly([(x-28,y-lift),(x-30,y-32-lift,x+2,y-33-lift),(x+34,y-32-lift,x+34,y-lift)]),DOG['cream'],7)
    for i in(-6,10): c.drawPath(poly([(x+i,y-lift-4),(x+i,y-lift-14)],0),S(INK,4))
def dog(c,x,y,k=1.,g=0,pose='sit',flip=1,wag=1,hx=0,hy=0,ph=0,bounce=0,**h):
    """feet at (x,y), sits about 330 high; faces the viewer, body turned to +x"""
    br=2.2*math.sin(g*6+ph)
    with at(c,x,y-bounce,k,0,flip):
        if pose=='sit':
            tail(c,-78,-40,g,wag,-46)
            for s in(-1,1): shape(c,oval(s*62,-46,48,46),DOG['fur'] if s>0 else DOG['fur2'],8)
            for s in(-1,1): shape(c,oval(s*78,-12,38,15),DOG['cream'],7)
            b=poly([(-62,-190),(0,-214,62,-190),(92,-110,80,-26),(0,2,-80,-26),(-92,-110,-62,-190)]); shape(c,b,DOG['fur'],8,DOG['fur2'],poly([(-110,-220),(-110,10),(110,10),(110,-14),(-20,-10,-46,-100),(-54,-170,-50,-220)])); c.save(); c.clipPath(b,doAntiAlias=True); c.drawPath(oval(8,-128+br*.4,46,66),F(DOG['cream'])); c.restore()
            paw(c,-30,0,96); paw(c,34,0,96)
            collar(c,4,-196,58)
            with at(c,8+hx,-288+hy+br): dhead(c,**h)
        else:  # run / stand, side on
            q=g*15+ph; run=pose=='run'
            tail(c,-150,-160,g,wag,-58)
            for s,o in((-1,0),(-1,1),(1,0),(1,1)):
                a=(math.sin(q+(0 if s>0 else math.pi)+o*.7) if run else 0); xx=s*92+o*22-10
                limb(c,[(xx,-110),(xx+a*26,-62),(xx+a*62,-20-(18*max(0,-a) if run else 0))],38,DOG['fur2'] if o==0 else DOG['fur']); shape(c,oval(xx+a*62+8,-14-(18*max(0,-a) if run else 0),30,15),DOG['cream'],7)
            b=poly([(-150,-150),(-150,-206,-90,-200),(20,-196,96,-214),(150,-210,146,-140),(130,-84,60,-92),(-40,-78,-110,-92),(-152,-100,-150,-150)]); shape(c,b,DOG['fur'],8,DOG['fur2'],poly([(-170,-126),(0,-104,170,-130),(170,-60),(-170,-60)]))
            collar(c,112,-206,48,-24)
            with at(c,150+hx,-282+hy+br): dhead(c,**h)
if __name__=='__main__':
    s=skia.Surface(1800,1500); c=s.getCanvas(); c.clear(col('#BFE3F5')); T=[('ok','smile'),('happy','pant'),('sad','flat'),('wide','woof'),('mad','talk'),('tender','grin')]
    for i,(e,m) in enumerate(T): dog(c,180+i*290,420,.95,i*.13,e=e,mouth=m,turn=(-.6,.0,.5,.2,.7,-.3)[i],ear=(0,30,-8,40,10,0)[i],hy=0)
    for i in range(3): dog(c,300+i*600,900,1.,i*.12,pose='run' if i else 'stand',e=('ok','happy','wide')[i],mouth=('smile','pant','talk')[i],turn=.5,ear=i*25)
    with at(c,900,1240,1.9): dhead(c,'happy',0,0,'pant',20)
    s.makeImageSnapshot().save('dog.png',skia.kPNG)
