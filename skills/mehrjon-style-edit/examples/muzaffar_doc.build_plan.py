import json
FPS=30
SRC="/home/user/work/src/"; BIG="/home/user/work/src2/big.mov"; OSC="/home/user/work/src2/IMG_8594.mov"
fr=lambda t: int(round(t*FPS))
talk=[("S1","IMG_8627.mov",1.45,0.0,[1.10,1.16],0.30),("S2","IMG_8637.mov",4.70,2.867,[1.12,1.18],0.28),
 ("S3","IMG_8631.mov",7.95,5.733,[1.05,1.12],0.28),("S4","IMG_8627.mov",12.10,9.733,[1.25,1.30],0.28),
 ("S5","IMG_8640.mov",16.38,13.333,[1.0,1.05],0.30),("S6","IMG_8627.mov",29.95,18.867,[1.12,1.20],0.28),
 ("S7a","IMG_8637.mov",28.15,24.067,[1.12,1.16],0.28),("S7b","IMG_8637.mov",30.22,25.533,[1.28,1.32],0.26),
 ("S8","IMG_8627.mov",38.40,27.0,[1.18,1.24],0.27),("S9","IMG_8627.mov",41.95,30.0,[1.42,1.48],0.24),
 ("S10a","IMG_8636.mov",2.20,31.30,[1.05,1.12],0.28),("S10b","IMG_8639.mov",16.80,36.40,[1.10,1.15],0.27)]
END=41.333
bounds=[x[3] for x in talk]+[END]
BW={"S7a","S7b"}
# b-roll inserts: (t0,t1,src,in,opts)
ins=[(1.50,2.867,BIG,112.0,dict(zoom=[1.06,1.14],pan=[-30,30],trans="glitch")),
     (7.12,7.95,OSC,0.3,dict(zoom=[1.0,1.06],trans="flash")),
     (7.95,8.75,BIG,41.0,dict(zoom=[1.10,1.18],trans="kick")),
     (8.75,9.733,BIG,77.0,dict(zoom=[1.08,1.16],pan=[40,-40],trans="kick")),
     (10.86,13.333,BIG,369.0,dict(zoom=[1.02,1.12],trans="flash")),
     (13.333,15.60,BIG,67.0,dict(zoom=[1.06,1.13],trans="kick")),
     (20.30,22.62,BIG,140.0,dict(zoom=[1.05,1.14],pan=[-30,30],trans="kick")),
     (22.62,24.067,BIG,120.0,dict(zoom=[1.06,1.14],trans="kick")),
     (25.44,27.0,BIG,236.0,dict(zoom=[1.04,1.14],fx=["bw","halftone"],trans="glitch")),
     (27.0,28.60,BIG,221.0,dict(zoom=[1.06,1.12],trans="flash")),
     (32.21,34.033,BIG,335.3,dict(zoom=[1.06,1.14],trans="kick")),
     (34.033,36.40,BIG,312.0,dict(zoom=[1.04,1.12],cy=0.35,trans="kick")),
     (38.433,41.333,BIG,380.6,dict(zoom=[1.04,1.12],trans="flash"))]
# talk punch-ins (output time)
punch={"S5":[(15.64,1.17,0.27)],"S6":[(21.12,1.34,0.25)],"S8":[(29.50,1.32,0.25)],"S3":[(5.733+1.0,1.16,0.27)]}
# timeline of frames: for every frame decide talk or insert
cuts=sorted(set([fr(b) for b in bounds]+[fr(a) for a,_,_,_,_ in ins]+[fr(b) for _,b,_,_,_ in ins]))
segs=[]
for a,b in zip(cuts[:-1],cuts[1:]):
    ta=a/FPS
    I=[x for x in ins if fr(x[0])<=a<fr(x[1])]
    if I:
        t0,t1,src,tin,o=I[0]
        seg=dict(src=src,**{"in":tin+(a-fr(t0))/FPS},n=b-a,zoom=o["zoom"],cx=0.5,cy=o.get("cy",0.45),pan=o.get("pan",[0,0]),
                 fx=o.get("fx",[]),sharpen=(src==BIG),trans=o["trans"] if a==fr(t0) else "cut")
    else:
        S=[x for x in talk if fr(x[3])<=a][-1]
        sid,src,sin,st0,zm,cy=S
        nxt=bounds[[x[0] for x in talk].index(sid)+1]
        relA=(a-fr(st0))/FPS
        span=(fr(nxt)-fr(st0))/FPS
        z0=zm[0]+(zm[1]-zm[0])*relA/span; z1=zm[0]+(zm[1]-zm[0])*((b-fr(st0))/FPS)/span
        seg=dict(src=SRC+src,**{"in":sin+relA},n=b-a,zoom=[z0,z1],cx=0.5,cy=cy,fx=(["bw"] if sid in BW else []),
                 trans=("hook" if a==0 else ("flash" if sid=="S7a" and a==fr(st0) else ("cut" if sid=="S7b" else "kick"))))
        seg["punch"]=[{"t":pt-ta,"z":pz,"cy":pcy} for pt,pz,pcy in punch.get(sid,[]) if a/FPS<=pt<b/FPS or pt<a/FPS]
        seg["punch"]=[p for p in seg["punch"] if True]
        for p in seg["punch"]:
            if p["t"]<0: p["t"]=0
    segs.append(seg)
# talk segments that resume after an insert keep their zoom continuity: fine.
words=json.load(open('/home/user/work/proj4/words4.json'))
# phrase grouping
subs=[]; cur=[]
def flush():
    if cur: subs.append(list(cur)); cur.clear()
STARTS={"Ákem","Al","Búgingi","Hámde","Doska","Ákemniń","Men","Bul","Aldaǵı","2017-jılı","biraq"}
seen_m=0
for i,w in enumerate(words):
    brk = w["w"] in STARTS or (w["w"]=="Muǵallimshilik")
    if cur and (brk or w["t0"]-cur[-1]["t1"]>0.3 or len(cur)>=2 or sum(len(x["w"]) for x in cur)+len(w["w"])>18):
        flush()
    cur.append(w)
flush()
S=[]
for k,ph in enumerate(subs):
    t0=ph[0]["t0"]; t1=subs[k+1][0]["t0"] if k+1<len(subs) and subs[k+1][0]["t0"]-ph[-1]["t1"]<0.4 else ph[-1]["t1"]+0.15
    big=[w.get("hl",False) for w in ph]
    if not any(big) and len(ph)>=2:
        L=max(range(len(ph)),key=lambda j:len(ph[j]["w"]))
        if len(ph[L]["w"])>=6: big[L]=True
    S.append({"t0":t0,"t1":t1,"words":[{"w":w["w"],"big":b,"t0":w["t0"]} for w,b in zip(ph,big)]})
M=lambda t,s,w=700:{"text":t,"size":s,"wght":w}
A=lambda t,s:{"text":t,"size":s,"font":"anton"}
S_=lambda t,sz=150:{"text":t,"size":sz,"font":"script"}
C=lambda t,sz=34,rule=False:{"text":t,"size":sz,"font":"caps","rule":rule}
glow=[{"t0":1.50,"t1":2.86,"lines":[C("biraq biznes"),S_("ishinde óstim",160)],"y":0.56,"lead":10},
      {"t0":7.12,"t1":9.70,"lines":[C("bir neshe bizneslerdiń"),S_("dilerligin",180),C("alǵan",34,True)],"y":0.56,"lead":10},
      {"t0":10.86,"t1":13.18,"lines":[S_("Mehrjon Stroy",165),C("2017-jılı",36,True)],"y":0.60,"lead":10},
      {"t0":17.10,"t1":18.80,"lines":[C("paralel"),S_("muǵallimshilik",150)],"y":0.58,"lead":10},
      {"t0":21.12,"t1":22.62,"lines":[S_("juwapkershilik",145),C("adamlar menen islesiw",32,True)],"y":0.56,"lead":10},
      {"t0":25.44,"t1":26.98,"lines":[C("doska aldınan"),S_("qurılıs",190),S_("maydanına",150)],"y":0.55,"lead":40},
      {"t0":30.05,"t1":31.25,"lines":[S_("Muzaffar",190),C("Suvanov",40,True)],"y":0.60,"lead":10},
      {"t0":31.313,"t1":32.213,"lines":[C("bul tek"),S_("baslanıwı",180)],"y":0.58,"lead":10},
      {"t0":39.093,"t1":40.483,"lines":[S_("úlken tariyx",170),C("bilesiz",36,True)],"y":0.55,"lead":10}]
behind=[{"t0":0.16,"t1":1.50,"text":"Biznesmen","y":0.25,"maxw":0.80,"font":"script"},
        {"t0":3.20,"t1":4.54,"text":"1994","y":0.22,"maxw":0.75,"font":"script"}]
plan={"plain":True,"sub_style":"tracked","sub_size":48,"sub_wght":500,"grade":{"contrast":1.07,"saturation":1.04},"sub_y":1260,"grain":5.0,"segments":segs,"subs":S,"glow":glow,"behind":behind,
 "fade_out":14,"_endcard_removed":{"duration":3.5,"logo":"/home/user/work/ref3/logo.png","logo_size":600,"logo_y":780,
   "lines":[{"text":"MUZAFFAR SUVANOV","font":"anton","size":112,"y":1220,"delay":0.45},
            {"text":"Mehrjon Stroy","size":46,"wght":700,"y":1320,"delay":0.65},
            {"text":"bul tek baslanıwı","size":38,"wght":500,"y":1385,"delay":0.85}]}}
json.dump(plan,open('/home/user/work/proj4/plan.json','w'),ensure_ascii=False,indent=1)
print(len(segs),"segments", sum(s["n"] for s in segs)/FPS,"s;",len(S),"phrases")
for s in segs: print(f'{s["src"].split("/")[-1]:14s} in={s["in"]:7.2f} n={s["n"]:3d} {s["trans"]:6s} fx={s.get("fx")} punch={s.get("punch")}')
for s in S[:12]: print(f'{s["t0"]:.2f}-{s["t1"]:.2f}', " ".join(("*"+w["w"]) if w["big"] else w["w"] for w in s["words"]))
