import json
FPS=30
NEW="/home/user/work/src/new.mov"; BIG="/home/user/work/src2/big.mov"
fr=lambda t:int(round(t*FPS))
TL=json.load(open("voice.timeline.json")); SEGS={s["id"]:s for s in json.load(open("segs.json"))}
VO=[(x["id"],SEGS[x["id"]]["in"],x["t0"],x["t1"]) for x in TL]
VEND=TL[-1]["t1"]; END=53.77
ENDM="/home/user/work/src3/end.mov"
def src_at(t):
    for sid,sin,a,b in VO:
        if a-1e-6<=t<b-1e-6: return sin+(t-a)
    sid,sin,a,b=VO[-1]; return sin+(t-a)
# talk: (t0,t1,zoom,cy,trans,fx)
TALK=[(0.0,3.42,[1.00,1.05],0.32,"hook",[]),(3.42,5.60,[1.12,1.17],0.29,"kick",[]),(8.12,9.16,[1.18,1.22],0.28,"kick",[]),
      (11.90,13.60,[1.15,1.20],0.28,"flash",[]),(18.16,20.48,[1.06,1.10],0.30,"glitch",[]),
      (26.833,27.70,[1.18,1.20],0.28,"flash",[]),(27.70,28.66,[1.00,1.04],0.32,"kick",[]),(34.06,36.067,[1.00,1.06],0.32,"kick",[]),
      (36.067,37.32,[1.16,1.20],0.28,"flash",[]),
      (39.00,40.933,[1.10,1.14],0.29,"kick",[]),(44.40,47.00,[1.02,1.08],0.36,"flash",[]),(49.267,END,[1.00,1.08],0.36,"kick",[])]
PUNCH={34.06:[(34.96,1.20,0.29)]}
INS=[(5.60,8.12,342.0,dict(zoom=[1.04,1.14],fx=["bw","halftone"],trans="flash")),
     (9.16,11.90,368.6,dict(zoom=[1.04,1.14],trans="kick")),
     (13.60,15.533,0.6,dict(zoom=[1.06,1.14],pan=[-30,30],trans="kick")),
     (15.533,18.16,145.4,dict(zoom=[1.04,1.12],pan=[30,-30],trans="kick")),
     (20.48,23.34,110.3,dict(zoom=[1.06,1.14],fx=["xerox"],trans="flash")),
     (23.34,26.833,39.0,dict(zoom=[1.04,1.12],trans="kick")),
     (28.66,31.22,25.8,dict(zoom=[1.06,1.14],pan=[-25,25],trans="glitch")),
     (31.22,34.06,91.0,dict(zoom=[1.04,1.12],trans="kick")),
     (37.32,39.00,66.0,dict(zoom=[1.06,1.14],trans="kick")),
     (40.933,42.933,328.0,dict(zoom=[1.04,1.12],pan=[25,-25],trans="flash")),
     (42.933,44.40,232.0,dict(zoom=[1.04,1.12],pan=[-25,25],trans="kick")),
     (47.00,49.267,379.0,dict(zoom=[1.04,1.14],trans="kick"))]
pieces=[("T",a,b,dict(zoom=z,cy=cy,trans=tr,fx=fx)) for a,b,z,cy,tr,fx in TALK]+[("I",a,b,dict(o,bin=bi)) for a,b,bi,o in INS]
pieces.sort(key=lambda p:p[1])
for x,y in zip(pieces,pieces[1:]): assert abs(x[2]-y[1])<1e-3,(x,y)
segs=[]; cuts=[]
for kind,t0,t1,o in pieces:
    bnds=[t0]+[a for _,_,a,_ in VO if t0+1e-3<a<t1-1e-3]+[t1]
    for j,(a,b) in enumerate(zip(bnds,bnds[1:])):
        n=fr(b)-fr(a)
        if kind=="I":
            seg=dict(src=BIG,n=n,zoom=o["zoom"],cx=0.5,cy=0.45,pan=o.get("pan",[0,0]),fx=o.get("fx",[]),sharpen=True,trans=o["trans"],**{"in":o["bin"]})
        else:
            z=o["zoom"]; sp=t1-t0
            seg=dict(src=(ENDM if a>=40.93 else NEW),sharpen=True,n=n,zoom=[z[0]+(z[1]-z[0])*(a-t0)/sp,z[0]+(z[1]-z[0])*(b-t0)/sp],cx=(0.42 if a>=40.93 else 0.47),cy=o["cy"],fx=o["fx"],
                     trans=o["trans"] if j==0 else "kick",**{"in":src_at(a+0.01)})
            seg["punch"]=[{"t":max(0,pt-a),"z":pz,"cy":pcy} for pt,pz,pcy in PUNCH.get(t0,[]) if pt<b]
        segs.append(seg); cuts.append((fr(a)/FPS,seg["trans"]))
# ---- words
W=json.load(open("words_kk.json"))
fix=["Búgin sizlerdi Mehrjon bizneslerimen jaqınnan tanıstıramız",
     "Bul bizneslerdiń tiykarshısı ákem 1997 jılı baslaǵan",
     "Házir kúnde bul Mehrjon biznesin men júrgizemen",
     "Mehrjon qurılıs hám remont ushın eń isenimli sheshim",
     "Mehrjon 11 túrli ónimlerdiń diler sıpatında fáaliyat alıp baradı",
     "Bul ónimler eń sapalı qurılıs materialları hámde kraskalar Mehrjon kraskaları",
     None,
     "Ustalarımız ushın ese dúnya reytinginde joqarı turıwshı instrumentlerdi alıp kelemiz"]
words=[]
for i,s in enumerate(W):
    T=[(w["s"],w["e"]) for w in s["words"]]
    if i==6:
        tl=[("Onnan",*T[0]),("tısqarı",*T[1]),("bizlerde",*T[2]),("dekorativ",*T[3]),("boyawlar",*T[4]),("ottachenkalar",T[5][0],T[6][1]),
            ("kafeller",*T[7]),("bambuk",*T[8]),("hámde",*T[9]),("MDF",*T[10]),("panelleriniń",*T[11]),("keń",*T[12]),("assortimenti",*T[13]),("bar",*T[14])]
    else:
        f=fix[i].split(); assert len(f)==len(T),(i,f,len(T)); tl=list(zip(f,*zip(*T)))
    for x,a,b in tl: words.append({"w":x,"t0":a,"t1":b})
F=[(x["id"],SEGS[x["id"]]["in"],SEGS[x["id"]]["out"],x["t0"]) for x in TL if x["id"].startswith("F")]
def m(ts):
    for _,a,b,o in F:
        if ts<a: return o
        if ts<b: return o+(ts-a)
    return F[-1][3]+(F[-1][2]-F[-1][1])
for w,a,b in [("Úy",0.56,0.85),("salıp",0.85,1.30),("atırǵan",1.30,1.68),("bolsańız",1.68,2.26),("remont",3.08,3.54),("baslaǵan",3.54,3.92),
  ("bolsańız",3.92,4.40),("hesh",5.20,5.40),("qanday",5.40,5.66),("artıqsha",5.66,6.14),("waqıtıńızdı",6.14,6.88),("joǵaltpastan",6.88,7.52),
  ("kerekli",7.52,8.18),("ónimlerińizdi",8.18,8.84),("bizden",8.84,9.36),("taba",9.36,9.62),("alasız",9.62,9.78),("Keyingi",10.99,11.20),
  ("videolarımızda",11.20,12.00),("hár",12.00,12.40),("bir",12.40,12.82),("ónimimizdi",12.82,13.40),("jaqınnan",13.40,13.96),("tanıstıramız",13.96,14.45)]:
    words.append({"w":w,"t0":m(a),"t1":m(b)})
json.dump(words,open("words.json","w"),ensure_ascii=False,indent=0)
GROUPS=[[0,1],[2,3],[4,5],[6,7],[8,9],[10,11],[12],[13,14,15],[16,17],[18,19],
 [20,21],[22,23,24],[25,26],[27],
 [28],[29,30],[31],[32,33],[34,35,36],
 [37,38],[39,40],[41,42],[43,44],[45,46],
 [47,48],[49,50],[51],[52],[53],[54,55,56],[57],[58,59,60],
 [61,62,63],[64,65],[66,67],[68],[69,70],
 [71,72],[73,74],[75,76],[77],[78,79,80],[81],[82],[83,84],[85,86,87],[88,89],[90,91,92],[93,94]]
BIG={2,5,7,8,10,12,16,19,20,23,25,27,28,29,31,32,34,38,40,42,44,46,48,50,51,52,53,56,57,59,61,65,66,68,70,72,74,75,77,80,81,82,84,87,89,92,94}
assert [i for g in GROUPS for i in g]==list(range(len(words))),len(words)
S=[]
for k,g in enumerate(GROUPS):
    ph=[words[i] for i in g]; nx=words[GROUPS[k+1][0]]["t0"] if k+1<len(GROUPS) else None
    t1=nx if nx is not None and nx-ph[-1]["t1"]<0.4 else ph[-1]["t1"]+0.15
    S.append({"t0":ph[0]["t0"],"t1":t1,"words":[{"w":words[i]["w"],"big":words[i]["w"] in ("Mehrjon","1997","11","MDF"),"t":words[i]["t0"]} for i in g]})
def R(lines,y,t1,**kw):
    return dict(lines=[[{"w":words[i]["w"],"k":k,"t":words[i]["t0"]} for i,k in L] for L in lines],y=y,t1=t1,**kw)
rich=[R([[(8,"s"),(9,"b")],[(10,"b"),(11,"s")],[(12,"s")]],0.62,8.05),
      R([[(15,"s"),(16,"b"),(17,"s")],[(18,"s"),(19,"s")]],0.56,11.75),
      R([[(23,"b"),(24,"s")],[(25,"s"),(26,"b")],[(27,"s")]],0.58,15.45),
      R([[(29,"b"),(30,"s"),(31,"s")],[(32,"b"),(33,"s")]],0.58,19.55),
      R([[(43,"s"),(44,"b")],[(45,"s"),(46,"b")]],0.56,26.70),
      R([[(49,"s"),(50,"b")],[(51,"s")]],0.60,29.75),
      R([[(54,"s"),(55,"s"),(56,"b")],[(57,"s")],[(58,"s"),(59,"b"),(60,"s")]],0.60,35.90),
      R([[(64,"s"),(65,"b")],[(66,"b"),(67,"s")],[(68,"s"),(69,"s"),(70,"s")]],0.56,40.80)]
rich.append(R([[(83,"s"),(84,"b")],[(85,"s"),(86,"s"),(87,"b")]],0.56,49.20))
rich.append(R([[(88,"s"),(89,"b")],[(90,"s"),(91,"s"),(92,"b")],[(93,"s"),(94,"b")]],0.70,53.40,bs=128))
behind=[{"t0":0.90,"t1":3.36,"text":"MEHRJON","y":0.305,"maxw":0.90}]
endcard={"duration":2.8,"fade_out":10,"lines":[{"text":"MEHRJON","font":"anton","size":190,"y":880,"delay":0.15},
   {"text":"qurılıs hám remont ushın","size":50,"wght":600,"y":1010,"delay":0.45},
   {"text":"eń isenimli sheshim","size":50,"wght":600,"y":1075,"delay":0.65}]}
plan={"theme":"lux","sub_size":44,"dim":0.40,"grade":{"contrast":1.08,"saturation":1.0,"tint":1.0},"sub_y":1400,"grain":5.0,"segments":segs,"subs":S,"glow":[],"rich":rich,
      "behind":behind,"fade_out":18}
json.dump(plan,open("plan7.json","w"),ensure_ascii=False,indent=1)
TOTAL=END
ev=[["772",0.25,0.248,0.9]]; alt=0
for t,tr in cuts:
    if t==0: continue
    if tr=="flash": ev+=[["2608",t,0.231],["1133",t+0.01,0.165]]
    elif tr=="glitch": ev+=[["2946",t,0.22,1.2]]
    else: ev.append(["3115",t,0.198] if alt%2==0 else ["166",t,0.165]); alt+=1
for r in rich:
    t0=min(w["t"] for L in r["lines"] for w in L); ev+=[["3005",t0,0.176],["2586",t0+0.15,0.077,1.3]]
for b in behind: ev.append(["2902",b["t0"],0.187,1.2])
json.dump(ev,open("sfx.json","w"))
print(len(segs),"segs",sum(s["n"] for s in segs)/FPS,"+ endcard ->",TOTAL)
for s in S: print(f'{s["t0"]:.2f}-{s["t1"]:.2f}'," ".join(("*"+w["w"]) if w["big"] else w["w"] for w in s["words"]))
