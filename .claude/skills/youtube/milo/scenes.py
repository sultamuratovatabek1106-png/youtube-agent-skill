from kit import *
import random
def rnd(s): return random.Random(s)
def buildings(c,base,ks,seed,hmin,hmax,lit='#FFE9A8',la=.5,wmin=120,wmax=210):
    r=rnd(seed); x=-60
    while x<W+60:
        w=r.randint(wmin,wmax); h=r.randint(hmin,hmax); k=r.choice(ks); p=rr(x,base-h,w,h+60,6); c.drawPath(p,F(k)); c.drawPath(rr(x,base-h,w*.3,h+60,6),F(dark(k,.9)))
        for yy in range(int(base-h+34),int(base-40),58):
            for xx in range(int(x+24),int(x+w-30),46):
                if r.random()<.62: c.drawPath(rr(xx,yy,22,30,4),F(lit,la*r.uniform(.4,1)))
        x+=w+r.randint(-8,16)
def clouds(c,ys,k='#ffffff',a=.8,seed=3):
    r=rnd(seed)
    for y in ys:
        x=r.randint(40,W-200); w=r.randint(200,380)
        for q in(rr(x,y,w,34,17),rr(x+w*.2,y-26,w*.5,40,20),rr(x+w*.45,y+20,w*.7,26,13)): c.drawPath(q,F(k,a))
def street(c,sky,pos,b1,b2,gr,walk,lit,la,base=1190):
    bg(c,sky,pos)
def s1(c,t=0): # coffee
    bg(c,['#2F8FE8','#8FD6FF','#FFF0C9'],[0,.42,.64]); glow(c,820,520,430,'#FFF3B0',.95); c.drawCircle(820,520,92,F('#FFF8DA')); clouds(c,[430,620,760])
    buildings(c,1230,['#8CC4EE','#7DB6E6','#9BD0F4'],5,260,560,'#ffffff',.5); buildings(c,1240,['#4F86CF','#477BC2','#5C93D8'],8,150,360,'#FFF2B8',.8)
    c.drawPath(rr(-20,1230,W+40,760,0),F('#D9DEEC')); c.drawPath(rr(-20,1230,W+40,20,0),F('#B9C1D8'))
    for i in range(-3,9): c.drawPath(poly([(W/2+(i-2.5)*170,1250),(W/2+(i-2.5)*420,1920)],0),S('#C2C9DE',6))
    c.drawPath(rr(-20,1420,W+40,7,0),F('#C2C9DE')); c.drawPath(rr(-20,1660,W+40,9,0),F('#C2C9DE'))
    shadow(c,520,1352,240,34); 
    person(c,500,1345,1.32,e='fake',turn=.25,stain=1,hl=(-122,-122),hr=(186,-226),br=-1,hrot=-4)
    # tilted cup + splash
    with at(c,800,975,1.35,34):
        shape(c,poly([(-34,-52),(34,-52),(26,52),(-26,52)]),'#ffffff',7,'#D9DEEC',poly([(-40,-60),(-12,-60),(-8,60),(-40,60)])); c.drawPath(poly([(-31,-14),(31,-14),(28,22),(-28,22)]),F('#C98A52')); shape(c,rr(-40,-64,80,16,8),'#6B3E26',6)
    for x,y,r in((752,862,17),(716,900,12),(724,842,9),(778,828,10),(690,960,14)): shape(c,oval(x,y,r,r*1.15),'#8A5530',5)
    with at(c,880,730,1,8): text(c,'+1%',0,0,120,'#5CF08A','lilita',ow=14)
    pill(c,1,'×1.01'); caption(c,'every "I\'m fine" makes\nyou 1% stronger')
def s2(c,t=0): # breakup in rain
    bg(c,['#171B45','#3C3A86','#8A5FB0'],[0,.45,.7]); buildings(c,1230,['#2C2F6B','#343878'],15,300,620,'#FFD98A',.7); buildings(c,1240,['#1E2154','#23265E'],18,160,380,'#FFD98A',.9)
    c.drawPath(rr(-20,1230,W+40,760,0),F('#2A2C62')); grad(c,rr(-20,1230,W+40,760,0),['#3A3B80','#1B1C48'],1230,1920)
    for x,k in((210,'#FFD98A'),(860,'#FF8AB5'),(560,'#8AD0FF')): c.drawPath(rr(x,1260,26,330,13),F(k,.13))
    shadow(c,520,1352,240,34,.45)
    glow(c,760,1000,330,'#8AD0FF',.4)
    person(c,480,1345,1.32,e='fake',turn=.55,hl=(-110,-128),hr=(170,-196),br=-1,hrot=8,gaze=(1,1),tear=0)
    with at(c,760,1030,1.3,10):
        shape(c,rr(-42,-74,84,148,16),'#2B3358',7); c.drawPath(rr(-33,-60,66,120,8),F('#DDF3FF')); text(c,"it's over",0,-14,20,'#FF5A5F'); 
        h=poly([(0,46),(-30,20,-22,6),(-12,-6,0,10),(12,-6,22,6),(30,20,0,46)]); c.drawPath(h,F('#FF5A5F')); c.drawPath(poly([(2,8),(-6,20),(5,28),(-1,44)],0),S('#DDF3FF',5))
    r=rnd(4)
    for i in range(110):
        x,y=r.randint(-40,W+60),r.randint(0,1500); l=r.randint(26,64); c.drawPath(poly([(x,y),(x-l*.22,y+l)],0),S('#BFE3FF',4,.5))
    pill(c,12,'×1.13'); caption(c,"You get dumped.\nI'm fine.")
def door(c,k='#D9824A'):
    shape(c,rr(-150,-330,300,660,10),k,10,dark(k,.84),poly([(-160,-340),(-70,-340),(-70,340),(-160,340)]))
    for y in(-280,30): q=rr(-104,y,208,250,8); c.drawPath(q,S(INK,7)); c.drawPath(q,F(mix(k,'#ffffff',.13)))
    shape(c,oval(-116,104,18,18),'#FFD23F',6)
def s3(c,t=0): # door
    bg(c,['#FFB65C','#FFD48A','#FFE4B0'],[0,.5,1]); c.drawPath(rr(-20,1235,W+40,760,0),F('#B66A4A'))
    for i in range(12): c.drawPath(rr(-20,1235+i*62,W+40,5,0),F('#9A5439'))
    c.drawPath(rr(-20,1205,W+40,32,0),F('#FFF3DC')); c.drawPath(rr(-20,1232,W+40,8,0),F('#C98A52'))
    hole=poly([(620,1236),(600,1100),(628,960),(596,820),(640,650),(700,612),(790,630),(880,602),(950,660),(930,820),(962,960),(930,1100),(950,1236)]); c.drawPath(hole,S('#FFF3DC',34)); c.drawPath(hole,S(INK,14)); grad(c,hole,['#59B7F2','#CDEFFF'],600,1236)
    c.save(); c.clipPath(hole,doAntiAlias=True); clouds(c,[720,860],seed=9); c.drawPath(oval(800,1290,260,120),F('#5DBB63')); c.restore()
    for a,b in(((598,820),(520,780)),((940,660),(1020,610)),((960,960),(1040,990)),((636,650),(570,600))): c.drawPath(poly([a,((a[0]+b[0])/2+14,(a[1]+b[1])/2-22),b],0),S(INK,7))
    shadow(c,400,1375,330,40,.3)
    with at(c,250,1000,1.12,-9): door(c)
    person(c,470,1370,1.32,e='shock',turn=-.3,hl=(-128,-262),hr=(-92,-178),bl=1,br=-1,hrot=-4)
    for x,y,r in((640,1240,34),(700,1262,24),(905,1246,38),(850,1268,22)): c.drawPath(oval(x,y,r*1.5,r),F('#FFF3DC',.95))
    for x,y,s in((690,1190,20),(860,1140,16),(560,1190,14)): 
        with at(c,x,y,1,s*3): shape(c,rr(-s,-s*.7,2*s,1.4*s,3),'#FFE4B0',5)
    pill(c,100,'×2.7'); caption(c,'By Friday, the door\ncomes with you.')
def s4(c,t=0): # bus
    bg(c,['#1FA3A8','#7FE0CF','#FFF2C4'],[0,.45,.68]); glow(c,250,560,360,'#FFF7C8',.9); clouds(c,[450,640],seed=12); buildings(c,1220,['#58BDB7','#4CAFAE','#69CCC2'],25,200,480,'#ffffff',.5)
    c.drawPath(rr(-20,1220,W+40,760,0),F('#4A5478')); c.drawPath(rr(-20,1220,W+40,26,0),F('#8E98BC'))
    for i in range(5): c.drawPath(poly([(60+i*250,1590),(210+i*250,1590),(190+i*250,1616),(40+i*250,1616)]),F('#FFE27A'))
    shadow(c,800,1380,420,46,.4)
    # bus, front crumpled
    k='#FF5A4E'; b=poly([(560,690),(600,640,680,640),(1160,640),(1160,1330),(590,1330),(566,1300),(590,1200),(548,1130),(596,1060),(556,960),(584,860)]); shape(c,b,k,12,dark(k,.8),poly([(540,1160),(1200,1160),(1200,1360),(540,1360)]))
    ws=poly([(612,740),(690,720),(700,960),(622,975)]); shape(c,ws,'#BFEFFF',9,'#ffffff',poly([(612,760),(650,740),(690,900),(660,960)])); 
    for a in([(650,860),(620,800)],[(650,860),(690,810)],[(650,860),(640,930)],[(650,860),(694,890)]): c.drawPath(poly(a,0),S(INK,5))
    for x in(740,900,1060): shape(c,rr(x,730,130,190,16),'#BFEFFF',9,'#ffffff',poly([(x,900),(x+80,730),(x+110,730),(x+30,920)]))
    c.drawPath(rr(600,1010,600,26,0),F('#FFD23F')); text(c,'BUS 9',900,1120,70,'#ffffff','lilita')
    for x in(760,1040): shape(c,oval(x,1330,78,78),'#262C48',10); c.drawPath(oval(x,1330,34,34),F('#C9D2EA'))
    c.drawPath(oval(588,1160,26,20),F('#FFF6C0'))
    for i,(x,y) in enumerate(((520,900),(500,990),(530,1110),(470,1080))): c.drawPath(poly([(x,y),(x-34-i*6,y-20+i*14)],0),S('#FFF6C0',9))
    shadow(c,330,1405,220,32,.4)
    person(c,320,1400,1.32,e='fake',turn=.2,hl=(-96,-60),hr=(236,-250),br=-1,fl=(-70,0),fr=(56,0),lean=3,hrot=-3)
    pill(c,500,'×145'); caption(c,'By summer,\nyou stop a bus.')
def s5(c,t=0): # alone
    bg(c,['#0B1034','#1E2A6B','#4B4FA6'],[0,.5,.72]); r=rnd(7)
    for i in range(90): c.drawCircle(r.randint(0,W),r.randint(0,1050),r.uniform(1.5,4),F('#ffffff',r.uniform(.3,1)))
    glow(c,790,640,300,'#DCE6FF',.5); c.drawCircle(790,640,96,F('#F3F6FF')); c.drawCircle(760,620,18,F('#D5DDF5')); c.drawCircle(818,672,12,F('#D5DDF5'))
    buildings(c,1300,['#171D50','#1B225A'],31,120,330,'#FFD98A',.8)
    c.drawPath(rr(-20,1290,W+40,700,0),F('#2B2F66')); c.drawPath(rr(-20,1262,W+40,44,0),F('#454C94')); c.drawPath(rr(-20,1300,W+40,8,0),F(INK,.5))
    shadow(c,480,1378,250,34,.5)
    person(c,470,1372,1.32,e='sad',turn=.45,hl=(-108,-116),hr=(110,-112),bl=1,br=-1,hrot=9,gaze=(.6,1),tear=0)
    # broken teddy
    with at(c,800,1352,1.25):
        k='#C98A52'; shape(c,oval(0,-44,46,44),k,7,dark(k,.84),oval(-30,-30,34,44)); 
        for s in(-1,1): shape(c,oval(s*38,-10,20,16),k,7)
        for i in range(5): c.drawPath(oval(-16+i*9,-88-(i%2)*8,13,11),F('#ffffff'))
    with at(c,912,1338,1.25,62):
        for s in(-1,1): shape(c,oval(s*34,-34,17,17),k,7)
        shape(c,oval(0,0,46,42),k,7,dark(k,.84),oval(-26,14,34,40)); c.drawPath(oval(-15,-4,6,8),F(INK)); c.drawPath(oval(15,-4,6,8),F(INK)); c.drawPath(oval(0,14,16,12),F('#F0C79A')); c.drawPath(oval(0,9,6,5),F(INK))
    pill(c,1000,'×20,959'); caption(c,"And you're scared\nto hug anyone.")
def room(c):
    bg(c,['#FFCF8F','#FFB98A','#FF9F86'],[0,.5,.75]); glow(c,560,560,620,'#FFF3C4',.75)
    c.drawPath(rr(-20,1250,W+40,760,0),F('#A85B4E')); c.drawPath(rr(-20,1222,W+40,30,0),F('#FFF0DA'))
    for i in range(12): c.drawPath(rr(-20,1250+i*66,W+40,5,0),F('#92493F'))
    # window, lamp, shelf
    shape(c,rr(110,600,250,300,14),'#FFF3DC',8); grad(c,rr(132,622,206,256,6),['#24307A','#6C5BB8'],620,880); c.drawCircle(270,690,22,F('#F3F6FF')); c.drawPath(rr(230,622,10,256,0),F('#FFF3DC')); c.drawPath(rr(132,742,206,10,0),F('#FFF3DC'))
    c.drawPath(poly([(560,-10),(560,470)],0),S(INK,8)); shape(c,poly([(500,560),(528,470),(592,470),(620,560)]),'#FF6F61',9); c.drawPath(oval(560,566,34,16),F('#FFF8DA'))
    shape(c,rr(720,800,270,20,6),'#8A4B3A',7)
    for x,h,k in((745,90,'#5CB7A8'),(790,110,'#F2B632'),(832,80,'#7A6CD0')): shape(c,rr(x,800-h,36,h,5),k,6)
    shape(c,oval(925,768,34,32),'#ffffff',7); c.drawPath(oval(925,738,20,8),F('#5DBB63'))
def s6(c,t=0): # mom asks
    room(c); shadow(c,270,1378,210,32,.35); shadow(c,800,1378,210,32,.35)
    person(c,800,1372,1.12,sp=MOM,e='worry',turn=.5,flip=-1,hl=(-112,-128),hr=(176,-196),br=-1,hrot=5,mouth='talk')
    person(c,265,1372,1.2,e='worry',turn=.55,hl=(-112,-124),hr=(110,-116),br=-1,hrot=-2,mouth='flat')
    pill(c,1000,'×20,959'); caption(c,'Milo? Are you okay, honey?',1500,76)
def s7(c,t=0): # no
    bg(c,['#FFB98A','#FF9478','#E8718A'],[0,.55,1]); glow(c,540,900,760,'#FFE3AE',.8)
    person(c,520,2170,2.4,e='sad',turn=.2,hl=(-114,-116),hr=(114,-116),hrot=3,tear=2,mouth='cry')
    with at(c,W/2,300,1):
        text(c,'×1',0,190,230,'#FFD23F','lilita',ow=18)
        for i,(s,a) in enumerate((('×20,959',.16),('×145',.3),('×2.7',.5))): text(c,s,0,-150+i*70,54+i*8,'#ffffff','lilita',a=a+.15)
    caption(c,'No.',1560,150)
def s8(c,t=0): # hug
    room(c); glow(c,540,980,560,'#FFF3C4',.8); shadow(c,540,1378,300,36,.35)
    person(c,730,1372,1.12,sp=MOM,e='tender',turn=.2,flip=-1,hl=(70,-170),hr=(150,-226),br=-1,hrot=7,lean=4,armr=0)
    person(c,385,1372,1.2,e='tender',turn=.45,hl=(100,-150),hr=(208,-222),br=-1,hrot=7,lean=4,tear=1)
    # mom's arm over his back
    with at(c,730,1372,1.12,0,-1): arm(c,MOM,(82,-262),(236,-196),-1,0,0,la=92)
    for x,y,s in((250,620,1),(850,560,.8),(790,470,.55)):
        with at(c,x+30,y,s*1.4,-10): shape(c,poly([(0,46),(-52,8,-36,-18),(-18,-38,0,-12),(18,-38,36,-18),(52,8,0,46)]),'#FF5A6E',6,'#ffffff',oval(-18,-14,8,6))
    caption(c,'the strongest thing\nyou ever said')
SC=[s1,s2,s3,s4,s5,s6,s7,s8]
if __name__=='__main__':
    import sys
    from multiprocessing import Pool
    def go(i):
        s=skia.Surface(W,H); c=s.getCanvas(); SC[i](c); s.makeImageSnapshot().save(f'{D}/o{i+1}.png',skia.kPNG)
    with Pool(4) as p: p.map(go,range(8))
