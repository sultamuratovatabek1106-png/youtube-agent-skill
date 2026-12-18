import json
FPS=30
SRCDIR="/home/user/work/src/"; BIG="/home/user/work/src2/big.mov"
fr=lambda t:int(round(t*FPS))
TL=json.load(open("voice.timeline.json")); SEGS={s["id"]:s for s in json.load(open("segs.json"))}
VO=[(x["id"],SEGS[x["id"]]["src"],SEGS[x["id"]]["in"],x["t0"],x["t1"]) for x in TL]
END=51.53
def src_at(t):
    for sid,src,sin,a,b in VO:
        if a-1e-6<=t<b-1e-6: return (src if src.startswith("/") else SRCDIR+src), sin+(t-a)
    sid,src,sin,a,b=VO[-1]; return (src if src.startswith("/") else SRCDIR+src), sin+(t-a)
# talk: (t0,t1,zoom,cy,cx,trans)
TALK=[(0.0,3.40,[1.00,1.05],0.32,0.47,"hook"),(3.40,5.22,[1.00,1.05],0.34,0.50,"flash"),(7.87,11.67,[1.14,1.20],0.40,0.50,"flash"),
      (11.67,13.76,[1.00,1.05],0.34,0.50,"flash"),(16.67,18.02,[1.05,1.08],0.34,0.50,"kick"),(20.93,22.20,[1.12,1.16],0.32,0.50,"kick"),
      (33.30,34.00,[1.00,1.04],0.34,0.50,"kick"),(34.00,35.08,[1.14,1.18],0.40,0.50,"flash"),(42.17,44.66,[1.02,1.08],0.36,0.42,"flash"),
      (47.03,50.70,[1.00,1.07],0.34,0.50,"flash")]
PUNCH={}
INS=[(5.22,7.87,342.0,dict(zoom=[1.04,1.14],fx=["bw","halftone"],trans="flash")),
     (13.76,16.67,0.6,dict(zoom=[1.06,1.14],pan=[-30,30],trans="kick")),
     (18.02,20.93,145.4,dict(zoom=[1.04,1.12],pan=[30,-30],trans="kick")),
     (22.20,25.32,110.3,dict(zoom=[1.06,1.14],fx=["xerox"],trans="flash")),
     (25.32,27.28,39.0,dict(zoom=[1.04,1.12],trans="kick")),
     (27.28,30.08,25.8,dict(zoom=[1.06,1.14],pan=[-25,25],trans="glitch")),
     (30.08,31.40,91.0,dict(zoom=[1.04,1.12],trans="kick")),
     (31.40,33.30,95.2,dict(zoom=[1.04,1.12],pan=[20,-20],trans="kick")),
     (35.08,37.20,66.0,dict(zoom=[1.06,1.14],trans="kick")),
     (37.20,38.70,76.6,dict(zoom=[1.04,1.12],trans="kick")),
     (38.70,40.70,328.0,dict(zoom=[1.04,1.12],pan=[25,-25],trans="flash")),
     (40.70,42.17,232.0,dict(zoom=[1.04,1.12],pan=[-25,25],trans="kick")),
     (44.66,47.03,379.0,dict(zoom=[1.04,1.14],trans="kick")),
     (50.70,END,384.5,dict(zoom=[1.06,1.10],trans="kick"))]
pieces=[("T",a,b,dict(zoom=z,cy=cy,cx=cx,trans=tr)) for a,b,z,cy,cx,tr in TALK]+[("I",a,b,dict(o,bin=bi)) for a,b,bi,o in INS]
pieces.sort(key=lambda p:p[1])
for x,y in zip(pieces,pieces[1:]): assert abs(x[2]-y[1])<1e-3,(x,y)
assert pieces[0][1]==0 and abs(pieces[-1][2]-END)<1e-6
segs=[]; cuts=[]
for kind,t0,t1,o in pieces:
    bnds=[t0]+([a for _,_,_,a,_ in VO if t0+0.04<a<t1-0.04] if kind=="T" else [])+[t1]
    for j,(a,b) in enumerate(zip(bnds,bnds[1:])):
        n=fr(b)-fr(a)
        if n<=0: continue
        if kind=="I":
            seg=dict(src=BIG,n=n,zoom=o["zoom"],cx=0.5,cy=0.45,pan=o.get("pan",[0,0]),fx=o.get("fx",[]),sharpen=True,trans=o["trans"],**{"in":o["bin"]})
        else:
            z=o["zoom"]; sp=t1-t0; src,tin=src_at(a+0.01)
            seg=dict(src=src,sharpen=True,n=n,zoom=[z[0]+(z[1]-z[0])*(a-t0)/sp,z[0]+(z[1]-z[0])*(b-t0)/sp],cx=o["cx"],cy=o["cy"],fx=[],
                     trans=o["trans"] if j==0 else "kick",**{"in":tin})
            seg["punch"]=[{"t":max(0,pt-a),"z":pz,"cy":pcy} for pt,pz,pcy in PUNCH.get(t0,[]) if pt<b]
        segs.append(seg); cuts.append((fr(a)/FPS,seg["trans"]))
# ---- words: fixed text mapped onto whisper tokens
W=json.load(open("words_kk.json"))
def split(t,k=2): a,b=t; d=(b-a)/k; return [(a+i*d,a+(i+1)*d) for i in range(k)]
SENT=[]
TXT=["Búgin sizlerdi Mehrjon bizneslerimen jaqınnan tanıstıramız","Bul biznestiń tiykarshısı ákem 1997 jılı tiykar salǵan",
     "Házir kúnde bul Mehrjon biznesin men júrgizemen","Mehrjon bul qurılıstaǵı eń sapalı ónimler hám isenimli sheshim",
     "Mehrjon 11 túrli produkciyanıń dilerlik fáaliyatın alıp baradı",None,"Qurılıs materiallarındaǵı eń sapalı ónimler",
     "kraskalar Mehrjon kraskaları",None,None,"Ustalarımız ushın ese","dúnya reytinginde joqarı turıwshı instrumentlerimiz bar",
     "Úy salıp atırǵan bolsańız","remont baslaǵan bolsańız",None,"kerekli ónimlerińizdi bizden taba alasız",
     "Keyingi videolarımızda hár bir ónimimizdi jaqınnan tanıstıramız"]
NEWSENT={0,1,2,3,4,5,10,12,16}   # subtitle grouping restarts here
for i,s in enumerate(W):
    T=[(w["s"],w["e"]) for w in s["words"]]
    if i==5: L=[("Bul",T[0]),("ónimler",T[1])]+list(zip(["ne","zatlar"],split(T[2])))
    elif i==8: L=[("ottachenkalar",(T[0][0],T[1][1])),("dekorativ",T[2]),("boyawlar",T[3])]
    elif i==9: L=[("kafeller",T[0]),("bambuk",T[1]),("hámde",T[2]),("MDF",T[3]),("panellerin",T[4])]+list(zip(["taba","alasız"],split(T[5])))
    elif i==14: L=list(zip(["hesh","qanday"],split(T[0])))+[("artıqsha",T[1]),("waqıtıńızdı",T[2]),("joǵaltpastan",(T[3][0],T[4][1]))]
    else:
        f=TXT[i].split(); assert len(f)==len(T),(i,f,len(T)); L=list(zip(f,T))
    if i in NEWSENT or not SENT: SENT.append([])
    SENT[-1]+=[{"w":w,"t0":a,"t1":b} for w,(a,b) in L]
words=[w for s in SENT for w in s]
json.dump(words,open("words.json","w"),ensure_ascii=False,indent=0)
# subtitle phrases: per sentence, <=3 words, <=18 letters, one big (Anton) word
BRK={"Qurılıs","kraskalar","ottachenkalar","kafeller","joqarı","ne","kerekli","bizden","diler","fáaliyat","hámde","Mehrjon","is","dúnya","hár","jaqınnan","remont","instrumentlerdi","bambuk","keń"}
PRI=lambda w:(w["w"] in("Mehrjon","1997","11","MDF"))*100+len(w["w"])
S=[]
for sent in SENT:
    cur=[]; groups=[]
    for w in sent:
        if cur and ((w["w"] in BRK and len(cur)>=2) or len(cur)>=3 or sum(len(x["w"]) for x in cur)+len(w["w"])>18 or w["t0"]-cur[-1]["t1"]>0.35): groups.append(cur); cur=[]
        cur.append(w)
    groups.append(cur)
    if len(groups)>1 and len(groups[-1])==1 and len(groups[-2])<3 and sum(len(x["w"]) for x in groups[-2]+groups[-1])<=20:
        last=groups.pop(); groups[-1]+=last
    for g in groups:
        bi=max(range(len(g)),key=lambda j:PRI(g[j])) if (len(g)>1 or len(g[0]["w"])>=5) else -1
        S.append({"t0":g[0]["t0"],"t1":g[-1]["t1"],"words":[{"w":w["w"],"big":j==bi} for j,w in enumerate(g)]})
for a,b in zip(S,S[1:]):
    if b["t0"]-a["t1"]<0.4: a["t1"]=b["t0"]
    else: a["t1"]+=0.15
S[-1]["t1"]+=0.15
M=lambda t,s,w=700:{"text":t,"size":s,"wght":w}
A=lambda t,s:{"text":t,"size":s,"font":"anton"}
glow=[{"t0":4.28,"t1":7.76,"lines":[M("tiykarshısı ákem",54),A("1997",230),M("jılı tiykar salǵan",50)],"y":0.55},
      {"t0":13.76,"t1":16.52,"lines":[M("eń sapalı ónimler",50),M("hám",46),A("ISENIMLI",150),A("SHESHIM",124)],"y":0.56},
      {"t0":18.02,"t1":20.84,"lines":[A("11",230),M("túrli produkciyanıń",50),A("DILERLIK",140),M("fáaliyatın alıp baradı",44)],"y":0.55},
      {"t0":25.32,"t1":27.20,"lines":[A("KRASKALAR",150),M("Mehrjon kraskaları",52)],"y":0.56},
      {"t0":31.40,"t1":33.30,"lines":[M("bambuk hámde",52),A("MDF",230),M("panellerin",52)],"y":0.55},
      {"t0":35.08,"t1":38.54,"lines":[M("dúnya reytinginde",50),A("JOQARÍ",170),M("turıwshı instrumentler",46)],"y":0.56},
      {"t0":44.66,"t1":47.00,"lines":[M("kerekli ónimlerińizdi",48),A("BIZDEN",170),M("taba alasız",52)],"y":0.56},
      {"t0":47.40,"t1":50.95,"lines":[M("keyingi videolarımızda",46),M("hár bir ónimimizdi",46),A("JAQÍNNAN",150),M("tanıstıramız",50)],"y":0.62}]
behind=[{"t0":0.90,"t1":3.34,"text":"MEHRJON","y":0.305,"maxw":0.90}]
plan={"grade":{"contrast":1.07,"saturation":1.04},"sub_y":1400,"grain":5.0,"segments":segs,"subs":S,"glow":glow,"behind":behind,"fade_out":18}
json.dump(plan,open("plan10.json","w"),ensure_ascii=False,indent=1)
ev=[["772",0.25,0.248,0.9]]; alt=0
for t,tr in cuts:
    if t==0: continue
    if tr=="flash": ev+=[["2608",t,0.231],["1133",t+0.01,0.165]]
    elif tr=="glitch": ev+=[["2946",t,0.22,1.2]]
    else: ev.append(["3115",t,0.198] if alt%2==0 else ["166",t,0.165]); alt+=1
for g in glow: ev+=[["3005",g["t0"],0.176],["2586",g["t0"]+0.15,0.077,1.3]]
for b in behind: ev.append(["2902",b["t0"],0.187,1.2])
json.dump(ev,open("sfx.json","w"))
print(len(segs),"segs",sum(s["n"] for s in segs)/FPS)
t=0
for s in segs: print(f'{t:6.2f} {s["src"].split("/")[-1]:8s} in={s["in"]:7.2f} n={s["n"]:3d} {s["trans"]}'); t+=s["n"]/FPS
for s in S: print(f'{s["t0"]:.2f}-{s["t1"]:.2f}'," ".join(("*"+w["w"]) if w["big"] else w["w"] for w in s["words"]))
