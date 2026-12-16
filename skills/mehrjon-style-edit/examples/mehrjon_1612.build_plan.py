import json
FPS=30
NEW="/home/user/work/src/new.mov"; BIG="/home/user/work/src2/big.mov"
fr=lambda t:int(round(t*FPS))
# voice timeline: talk pieces (id, src_in, out_t0, out_t1) -- from segs.json / voice.timeline.json
VO=[("A",809.45,0.0,11.9),("B",822.55,11.9,18.5667),("C",829.45,18.5667,29.8667),("D",841.45,29.8667,39.6),("E",851.60,39.6,44.4667)]
END=45.30
def src_at(t):
    for sid,sin,a,b in VO:
        if a-1e-6<=t<b+1e-6 or sid=="E": 
            if t<b+1e-6 or sid=="E": return sin+(t-a)
# talk looks: (t0,t1,zoom,cy)
TALK=[(0.0,1.0,[1.10,1.16],0.30),(3.42,5.60,[1.24,1.30],0.28),(8.10,11.9,[1.04,1.11],0.30),(11.9,13.44,[1.30,1.36],0.27),
      (15.86,18.5667,[1.12,1.18],0.29),(18.5667,19.24,[1.40,1.44],0.26),(21.90,23.50,[1.06,1.12],0.30),(29.8667,32.22,[1.20,1.26],0.28),
      (37.62,39.6,[1.02,1.08],0.30),(39.6,40.84,[1.34,1.40],0.26)]
TTRANS={0.0:"hook",3.42:"kick",8.10:"kick",11.9:"kick",15.86:"kick",18.5667:"kick",21.90:"kick",29.8667:"flash",37.62:"kick",39.6:"flash"}
PUNCH={8.10:[(10.88,1.30,0.27)],15.86:[(17.30,1.32,0.27)],37.62:[(38.52,1.30,0.27)]}
# inserts: (t0,t1,big_in,opts)
INS=[(1.0,3.42,368.6,dict(zoom=[1.04,1.14],trans="glitch")),
     (5.60,8.10,342.0,dict(zoom=[1.04,1.14],fx=["bw","halftone"],trans="flash")),
     (13.44,15.86,0.6,dict(zoom=[1.06,1.14],pan=[-30,30],trans="kick")),
     (19.24,21.90,146.0,dict(zoom=[1.04,1.12],pan=[30,-30],trans="kick")),
     (23.50,26.40,110.3,dict(zoom=[1.06,1.14],trans="kick")),
     (26.40,29.8667,39.0,dict(zoom=[1.04,1.12],trans="kick")),
     (32.22,34.60,25.8,dict(zoom=[1.06,1.14],pan=[-25,25],trans="glitch")),
     (34.60,37.62,91.0,dict(zoom=[1.04,1.12],trans="kick")),
     (40.84,42.90,66.0,dict(zoom=[1.06,1.14],trans="kick")),
     (42.90,END,76.6,dict(zoom=[1.04,1.12],trans="kick"))]
pieces=[]
for t0,t1,z,cy in TALK: pieces.append(("T",t0,t1,dict(zoom=z,cy=cy,trans=TTRANS[t0])))
for t0,t1,bi,o in INS: pieces.append(("I",t0,t1,dict(o,bin=bi)))
pieces.sort(key=lambda p:p[1])
for a,b in zip(pieces,pieces[1:]): assert abs(a[2]-b[1])<1e-3,(a,b)
assert pieces[0][1]==0 and abs(pieces[-1][2]-END)<1e-6
segs=[]; cuts=[]
for kind,t0,t1,o in pieces:
    # split talk pieces that cross a voice-cut boundary (source jumps)
    bnds=[t0]+[a for _,_,a,_ in VO if t0<a<t1]+[t1]
    for j,(a,b) in enumerate(zip(bnds,bnds[1:])):
        n=fr(b)-fr(a)
        if kind=="I":
            seg=dict(src=BIG,n=n,zoom=o["zoom"],cx=0.5,cy=o.get("cy",0.45),pan=o.get("pan",[0,0]),fx=o.get("fx",[]),sharpen=True,trans=o["trans"])
            seg["in"]=o["bin"]
        else:
            span=t1-t0; z=o["zoom"]
            seg=dict(src=NEW,sharpen=True,n=n,zoom=[z[0]+(z[1]-z[0])*(a-t0)/span,z[0]+(z[1]-z[0])*(b-t0)/span],cx=0.47,cy=o["cy"],fx=[],
                     trans=o["trans"] if j==0 else "kick")
            seg["in"]=src_at(a+1e-4)
            seg["punch"]=[{"t":max(0,pt-a),"z":pz,"cy":pcy} for pt,pz,pcy in PUNCH.get(t0,[]) if pt<b]
        segs.append(seg); cuts.append((fr(a)/FPS,seg["trans"]))
# ---------------- words ----------------
W=json.load(open("words_kk.json"))
fix=["Búgin sizlerdi Mehrjon bizneslerimen jaqınnan tanıstıramız",
     "Bul bizneslerdiń tiykarshısı ákem 1997 jılı baslaǵan",
     "Házir kúnde bul Mehrjon biznesin men júrgizemen",
     "Mehrjon bul qurılısta sapalı",
     "hámde remontıńız ushın isenimli sheshim",
     "Mehrjon 11 túrli ónimlerdiń",
     "diler sıpatında fáaliyat alıp baradı",
     "Bul ónimler eń sapalı qurılıs materialları hámde kraskalar Mehrjon kraskaları",
     None,
     "Ustalarımız ushın ese dúnya reytinginde joqarı turıwshı instrumentlerdi alıp kelemiz"]
HL={"Mehrjon","1997","11","MDF"}
words=[]
for i,s in enumerate(W):
    ws=s["words"]
    if i==8:
        # whisper: Онынан тек тұсқары біздерде декоратив бойылар ата -чентылар каферлар бамбук әмдеп панелларыны кең асортименті бар
        T=[(w["s"],w["e"]) for w in ws]
        mid=(T[11][0]+T[11][1])/2
        tl=[("Onnan",*T[0]),("tek",*T[1]),("tısqarı",*T[2]),("bizlerde",*T[3]),("dekorativ",*T[4]),("boyawlar",*T[5]),
            ("atachentalar",T[6][0],T[7][1]),("kafeller",*T[8]),("bambuk",*T[9]),("hámde",T[10][0],mid),("MDF",mid,T[10][1]),
            ("panelleriniń",*T[11]),("keń",*T[12]),("assortimenti",*T[13]),("bar",*T[14])]
        # fix: whisper merged 'hámde MDF' into one token at index 10 -> split it
        tl[9]=("hámde",T[10][0],(T[10][0]+T[10][1])/2); tl[10]=("MDF",(T[10][0]+T[10][1])/2,T[10][1])
    else:
        f=fix[i].split(); assert len(f)==len(ws),(i,f,len(ws))
        tl=[(x,w["s"],w["e"]) for x,w in zip(f,ws)]
    for k,(x,a,b) in enumerate(tl):
        words.append({"w":x,"t0":a,"t1":b,"hl":x in HL,"start":k==0})
json.dump(words,open("words.json","w"),ensure_ascii=False,indent=0)
subs=[];cur=[]
for w in words:
    if cur and (w["start"] or w["t0"]-cur[-1]["t1"]>0.3 or len(cur)>=3 or sum(len(x["w"]) for x in cur)+len(w["w"])>20):
        subs.append(cur); cur=[]
    cur.append(w)
subs.append(cur)
S=[]
for k,ph in enumerate(subs):
    t0=ph[0]["t0"]; t1=subs[k+1][0]["t0"] if k+1<len(subs) and subs[k+1][0]["t0"]-ph[-1]["t1"]<0.4 else ph[-1]["t1"]+0.15
    big=[w["hl"] for w in ph]
    if not any(big) and len(ph)>=2:
        L=max(range(len(ph)),key=lambda j:len(ph[j]["w"]))
        if len(ph[L]["w"])>=6: big[L]=True
    S.append({"t0":t0,"t1":t1,"words":[{"w":w["w"],"big":b} for w,b in zip(ph,big)]})
M=lambda t,s,w=700:{"text":t,"size":s,"wght":w}
A=lambda t,s:{"text":t,"size":s,"font":"anton"}
glow=[{"t0":1.00,"t1":3.36,"lines":[M("búgin sizlerdi",54),A("MEHRJON",170),M("bizneslerimen tanıstıramız",46)],"y":0.56},
      {"t0":5.70,"t1":8.04,"lines":[M("tiykarshısı ákem",54),A("1997",230),M("jılı baslaǵan",52)],"y":0.55},
      {"t0":17.10,"t1":18.40,"lines":[M("remontıńız ushın",50),A("ISENIMLI",150),A("SHESHIM",124)],"y":0.71},
      {"t0":19.24,"t1":21.18,"lines":[A("11",260),M("túrli ónimlerdiń",54)],"y":0.55},
      {"t0":21.18,"t1":23.40,"lines":[A("DILER",170),M("sıpatında",54)],"y":0.71},
      {"t0":27.76,"t1":29.70,"lines":[M("Mehrjon",58),A("KRASKALARÍ",150)],"y":0.56},
      {"t0":35.76,"t1":37.55,"lines":[M("bambuk hámde",52),A("MDF",230),M("panelleri",52)],"y":0.55},
      {"t0":41.20,"t1":44.40,"lines":[M("dúnya reytinginde",50),A("JOQARÍ",170),M("instrumentler",54)],"y":0.56}]
behind=[{"t0":8.55,"t1":10.85,"text":"MEHRJON","y":0.305,"maxw":0.90}]
plan={"grade":{"contrast":1.07,"saturation":1.04},"sub_y":1400,"grain":5.0,"segments":segs,"subs":S,"glow":glow,"behind":behind,"fade_out":14}
json.dump(plan,open("plan.json","w"),ensure_ascii=False,indent=1)
# ---------------- SFX (yesterday's scheme x0.55) ----------------
ev=[["772",0.25,0.248,0.9]]; alt=0
for t,tr in cuts:
    if t==0: continue
    if tr=="flash": ev+= [["2608",t,0.231],["1133",t+0.01,0.165]]
    elif tr=="glitch": ev+= [["2946",t,0.22,1.2]]
    else: ev.append(["3115",t,0.198] if alt%2==0 else ["166",t,0.165]); alt+=1
for g in glow: ev+= [["3005",g["t0"],0.176],["2586",g["t0"]+0.15,0.077,1.3]]
for b in behind: ev.append(["2902",b["t0"],0.187,1.2])
json.dump(ev,open("sfx.json","w"))
print(len(segs),"segments",sum(s["n"] for s in segs)/FPS,"s;",len(S),"phrases")
for s in segs: print(f'{s["src"].split("/")[-1]:8s} in={s["in"]:7.2f} n={s["n"]:3d} {s["trans"]:6s} z={s["zoom"][0]:.2f}-{s["zoom"][1]:.2f} fx={s.get("fx")} punch={s.get("punch")}')
for s in S: print(f'{s["t0"]:.2f}-{s["t1"]:.2f}', " ".join(("*"+w["w"]) if w["big"] else w["w"] for w in s["words"]))
