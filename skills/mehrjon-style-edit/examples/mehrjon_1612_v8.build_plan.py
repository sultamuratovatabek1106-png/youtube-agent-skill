import json
FPS=30
SRCDIR="/home/user/work/src/"; BIG="/home/user/work/src2/big.mov"
fr=lambda t:int(round(t*FPS))
TL=json.load(open("voice.timeline.json")); SEGS={s["id"]:s for s in json.load(open("segs.json"))}
VO=[(x["id"],SEGS[x["id"]]["src"],SEGS[x["id"]]["in"],x["t0"],x["t1"]) for x in TL]
END=53.57
def src_at(t):
    for sid,src,sin,a,b in VO:
        if a-1e-6<=t<b-1e-6: return (src if src.startswith("/") else SRCDIR+src), sin+(t-a)
    sid,src,sin,a,b=VO[-1]; return (src if src.startswith("/") else SRCDIR+src), sin+(t-a)
# talk: (t0,t1,zoom,cy,cx,trans)
TALK=[(0.0,3.40,[1.00,1.05],0.32,0.47,"hook"),(3.40,5.48,[1.00,1.04],0.30,0.47,"flash"),(8.067,9.00,[1.08,1.12],0.29,0.47,"kick"),
      (11.70,13.40,[1.04,1.08],0.30,0.50,"flash"),(18.42,20.28,[1.06,1.10],0.30,0.47,"glitch"),(26.633,27.50,[1.15,1.18],0.28,0.47,"flash"),
      (27.50,28.46,[1.00,1.04],0.32,0.47,"kick"),(33.86,35.867,[1.00,1.06],0.32,0.47,"kick"),(35.867,37.10,[1.16,1.20],0.28,0.47,"flash"),
      (38.76,40.733,[1.08,1.12],0.29,0.47,"kick"),(44.20,46.70,[1.02,1.08],0.36,0.42,"flash"),(49.067,END,[1.00,1.08],0.36,0.42,"kick")]
PUNCH={33.86:[(34.76,1.20,0.29)]}
INS=[(5.48,8.067,342.0,dict(zoom=[1.04,1.14],fx=["bw","halftone"],trans="flash")),
     (9.00,11.70,368.6,dict(zoom=[1.04,1.14],trans="kick")),
     (13.40,15.333,0.6,dict(zoom=[1.06,1.14],pan=[-30,30],trans="kick")),
     (15.333,18.42,145.4,dict(zoom=[1.04,1.12],pan=[30,-30],trans="kick")),
     (20.28,23.14,110.3,dict(zoom=[1.06,1.14],fx=["xerox"],trans="flash")),
     (23.14,26.633,39.0,dict(zoom=[1.04,1.12],trans="kick")),
     (28.46,31.06,25.8,dict(zoom=[1.06,1.14],pan=[-25,25],trans="glitch")),
     (31.06,33.86,91.0,dict(zoom=[1.04,1.12],trans="kick")),
     (37.10,38.76,66.0,dict(zoom=[1.06,1.14],trans="kick")),
     (40.733,42.733,328.0,dict(zoom=[1.04,1.12],pan=[25,-25],trans="flash")),
     (42.733,44.20,232.0,dict(zoom=[1.04,1.12],pan=[-25,25],trans="kick")),
     (46.70,49.067,379.0,dict(zoom=[1.04,1.14],trans="kick"))]
pieces=[("T",a,b,dict(zoom=z,cy=cy,cx=cx,trans=tr)) for a,b,z,cy,cx,tr in TALK]+[("I",a,b,dict(o,bin=bi)) for a,b,bi,o in INS]
pieces.sort(key=lambda p:p[1])
for x,y in zip(pieces,pieces[1:]): assert abs(x[2]-y[1])<1e-3,(x,y)
assert pieces[0][1]==0 and abs(pieces[-1][2]-END)<1e-6
segs=[]; cuts=[]
for kind,t0,t1,o in pieces:
    bnds=[t0]+[a for _,_,_,a,_ in VO if t0+1e-3<a<t1-1e-3]+[t1]
    for j,(a,b) in enumerate(zip(bnds,bnds[1:])):
        n=fr(b)-fr(a)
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
for i,s in enumerate(W):
    T=[(w["s"],w["e"]) for w in s["words"]]
    if i==0: L=list(zip("Búgin sizlerdi Mehrjon bizneslerimen jaqınnan tanıstıramız".split(),T))
    elif i==1: L=list(zip("Bul bizneslerdiń tiykarshısı ákem 1997 jılı".split(),T[:6]))+list(zip(["is","baslaǵan"],split(T[6])))
    elif i==2: L=list(zip("Házir kúnde bul Mehrjon biznesin men júrgizemen".split(),T))
    elif i==3: L=list(zip("Mehrjon qurılıs hám remont ushın eń isenimli sheshim".split(),T))
    elif i==4: L=list(zip("Mehrjon 11 túrli ónimlerdiń diler sıpatında fáaliyat alıp baradı".split(),T))
    elif i==5: L=list(zip("Bul ónimler eń sapalı qurılıs materialları hámde kraskalar Mehrjon kraskaları".split(),T))
    elif i==6: L=list(zip("Onnan tısqarı bizlerde dekorativ boyawlar".split(),T[:5]))+[("ottachenkalar",(T[5][0],T[6][1])),("kafeller",T[7]),("bambuk",T[8])]+list(zip(["hámde","MDF"],split(T[9])))+list(zip("panelleriniń keń assortimenti bar".split(),T[10:14]))
    elif i==7: L=[("Ustalarımız",T[0])]+list(zip(["ushın","ese"],split(T[1])))+list(zip("dúnya reytinginde joqarı turıwshı instrumentlerdi alıp kelemiz".split(),T[2:9]))
    elif i==8: L=list(zip("Úy salıp atırǵan bolsańız remont baslaǵan bolsańız".split(),T[:7]))+list(zip(["hesh","qanday"],split(T[7])))+list(zip(["artıqsha","waqıtıńızdı"],T[8:10]))+[("joǵaltpastan",(T[10][0],T[11][1]))]+list(zip(["kerekli","ónimlerińizdi","bizden"],T[12:15]))+list(zip(["taba","alasız"],split(T[15])))
    elif i==9: L=list(zip(["Keyingi","videolarımızda"],T[:2]))+list(zip(["hár","bir"],split(T[2])))+list(zip(["ónimimizdi","jaqınnan","tanıstıramız"],T[3:6]))
    assert len(L)>0
    SENT.append([{"w":w,"t0":a,"t1":b} for w,(a,b) in L])
words=[w for s in SENT for w in s]
json.dump(words,open("words.json","w"),ensure_ascii=False,indent=0)
# subtitle phrases: per sentence, <=3 words, <=18 letters, one big (Anton) word
BRK={"hesh","kerekli","bizden","diler","fáaliyat","hámde","Mehrjon","is","dúnya","hár","jaqınnan","remont","instrumentlerdi","bambuk","keń"}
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
glow=[{"t0":4.52,"t1":7.94,"lines":[M("tiykarshısı ákem",54),A("1997",230),M("jılı is baslaǵan",50)],"y":0.55},
      {"t0":8.98,"t1":11.50,"lines":[M("bul",54),A("MEHRJON",170),M("biznesin men júrgizemen",46)],"y":0.56},
      {"t0":13.14,"t1":15.18,"lines":[M("remont ushın",52),A("ISENIMLI",150),A("SHESHIM",124)],"y":0.56},
      {"t0":16.02,"t1":19.20,"lines":[A("11",230),M("túrli ónimlerdiń",52),A("DILER",150),M("sıpatında",48)],"y":0.55},
      {"t0":24.40,"t1":26.44,"lines":[M("hámde",52),A("KRASKALAR",150),M("Mehrjon kraskaları",50)],"y":0.56},
      {"t0":28.46,"t1":30.72,"lines":[M("bizlerde",52),A("DEKORATIV",150),M("boyawlar",52)],"y":0.56},
      {"t0":32.00,"t1":33.86,"lines":[M("bambuk hámde",52),A("MDF",230),M("panelleri",52)],"y":0.55},
      {"t0":37.10,"t1":40.56,"lines":[M("dúnya reytinginde",50),A("JOQARÍ",170),M("instrumentler",54)],"y":0.56},
      {"t0":46.70,"t1":48.98,"lines":[M("kerekli ónimlerińizdi",48),A("BIZDEN",170),M("taba alasız",52)],"y":0.56},
      {"t0":49.48,"t1":52.90,"lines":[M("keyingi videolarımızda",46),M("hár bir ónimimizdi",46),A("JAQÍNNAN",150),M("tanıstıramız",50)],"y":0.62}]
behind=[{"t0":0.98,"t1":3.36,"text":"MEHRJON","y":0.305,"maxw":0.90}]
plan={"grade":{"contrast":1.07,"saturation":1.04},"sub_y":1400,"grain":5.0,"segments":segs,"subs":S,"glow":glow,"behind":behind,"fade_out":18}
json.dump(plan,open("plan8.json","w"),ensure_ascii=False,indent=1)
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
