"""comp.py: кадры ролика в стиле Makute (чертёж ↔ живая картинка, человек, надписи). Что и когда, написано в plan.py, вид здесь: его не менять.
  python3 comp.py s 0,30,60 лист.jpg    посмотреть кадры (надписи должны быть уже сняты: node ovr.js 0,30,60)
  python3 comp.py r 0 200               кусок out/00000.mp4 (весь ролик собирает build.sh)"""
import cv2,numpy as np,json,os,sys
from plan import SEG,IMP,WH,N,GAMMA,COOL
cv2.setNumThreads(1); FPS=30; W,H=1080,1920
TR=json.load(open("track.json"))
ss=lambda x:(lambda x:x*x*(3-2*x))(min(1,max(0,x))); eo=lambda x:1-(1-min(1,max(0,x)))**3
lerp=lambda a,b,k:a+(b-a)*k
Y,X=np.mgrid[0:H,0:W].astype(np.float32); BLUE=np.float32([130,52,28])
rad=np.hypot((X-540)/900,(Y-820)/1300); BGB=BLUE*(1.16-.42*np.clip(rad,0,1.2))[...,None]
g=np.zeros((H,W),np.float32); 
for s,v in((60,.09),(300,.13)): g[::s,:]=np.maximum(g[::s,:],v); g[1::s,:]=np.maximum(g[1::s,:],v); g[:,::s]=np.maximum(g[:,::s],v); g[:,1::s]=np.maximum(g[:,1::s],v)
GRID=g[...,None]; VIG=(1-.38*np.clip(rad-.45,0,1)**1.3)[...,None]
def lines(im):
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY); g=cv2.createCLAHE(2.5,(8,8)).apply(g); g=cv2.bilateralFilter(g,9,45,7).astype(np.float32)
    a=cv2.GaussianBlur(g,(0,0),1.3); m=cv2.magnitude(cv2.Sobel(a,5,1,0),cv2.Sobel(a,5,0,1)); mb=cv2.GaussianBlur(m,(0,0),2.2)
    r=np.clip((m-mb*1.02)/(mb*.25+9),0,1)*np.clip((m-22)/40,0,1)
    k,l,st,_=cv2.connectedComponentsWithStats((r>.25).astype(np.uint8),connectivity=8)
    ext=np.maximum(st[:,2],st[:,3]); w=np.clip((ext-22)/50,0,1).astype(np.float32); w[0]=0; lab=cv2.dilate(l.astype(np.float32),np.ones((3,3))).astype(int)
    r=r*w[lab]; dens=cv2.blur(r,(61,61)); r*=np.clip(1.25-dens*2.2,.3,1); return cv2.GaussianBlur(r,(0,0),.6)
def grade(f,k=1): 
    f=f/255; f=np.clip(f,0,1); f=f+.10*k*(f*f*(3-2*f)-f)*2; m=f.mean(2,keepdims=True); return np.clip(m+(f-m)*1.08,0,1)*255
def rd(c,i):
    n=len(os.listdir(f"src/{c}")); return cv2.imread(f"src/{c}/{min(n,max(1,i+1)):04d}.jpg")
def frame(i):
    T=i/FPS+1e-4; S=next(s for s in SEG if s["a"]<=T<s["b"]); k=(T-S["a"])/(S["b"]-S["a"]); k=.55*k+.45*ss(k); c=S["c"]
    if "z" in S:
        d=S["b"]-S["a"]; im=rd(c,int(round((S["s"]+(S["sp"]*d*eo((T-S["a"])/(d*.94)) if S.get("ease") else (T-S["a"])*S["sp"]))*30))); z=lerp(*S["z"],k); M=np.float32([[z,0,540-540*z],[0,z,960-960*z]]); per=None
    else:
        si=int(round((T-S["a"]+S["s"])*30)); si=min(len(TR[c])-1,max(0,si)); im=rd(c,si); top,cx,w=TR[c][si]; ew=lerp(*S["W"],k); ey=lerp(*S["eye"],k)
        if "mv" in S:
            q=ss((T-S["mv"][0])/S["mv"][1]); ew=lerp(ew,lerp(*S["mv"][2],k),q); ey=lerp(ey,lerp(*S["mv"][3],k),q)
        z=max(ew/w,1); z*=1+.05*(1-eo((T-S["a"])/.25)); e0=top+.66*w; M=np.float32([[z,0,540-cx*z],[0,z,ey-e0*z]])
        a=cv2.imread(f"mat/{c}/{si+1:04d}a.png",0); f=cv2.imread(f"mat/{c}/{si+1:04d}f.jpg"); af=a.astype(np.float32)[...,None]/255; f=np.where(af>.97,im,f)
        pa=cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_CUBIC).astype(np.float32)[...,None]/255; pf=cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        gm=GAMMA.get(c,.96); pf=255*(np.clip(pf,0,255)/255)**gm; pg=grade(pf,.5 if c in COOL else 1.1)
        if c in COOL:
            m=pg@np.float32([.114,.587,.299]); rs=np.clip((pg[...,2]-np.maximum(pg[...,1],pg[...,0])-18)/60,0,1)[...,None]; pg=pg*(1-.3*rs)+(m[...,None]*np.float32([.93,.99,1.06]))*.3*rs; pg[...,1:2]+=5*rs
        per=(pg,np.clip((pa-.06)/.9,0,1))
    # scan state
    st=S.get("bp",0); reg=None; glow=None
    for t0,d,ang,to in S.get("scan",[]):
        if T>=t0+d: st=1-to
        elif T>=t0:
            r=np.deg2rad(ang); nx,ny=-np.sin(r),np.cos(r)
            if ny<0 or(abs(ny)<.3 and nx<0): nx,ny=-nx,-ny
            D=(X-540)*nx+(Y-960)*ny; L=abs(540*nx)+abs(960*ny)+30; p=lerp(-L,L,ss((T-t0)/d)); reg=np.clip((p-D)/4+.5,0,1)[...,None]; reg=reg if to else 1-reg; reg_real=reg
            dd=abs(D-p); glow=(np.clip(1-dd/5,0,1)+.55*np.exp(-dd/22)+.22*np.exp(-dd/90))[...,None]
    needB=st==1 or reg is not None; needR=st==0 or reg is not None
    Mb=M.copy(); Mb[1,2]=min(0,Mb[1,2]); Mb[0,2]=min(0,max(W-W*Mb[0,0],Mb[0,2])) if Mb[0,0]>=1 else Mb[0,2]
    wa=lambda m,fl:cv2.warpAffine(m,M,(W,H),flags=fl,borderMode=cv2.BORDER_REFLECT_101)
    if needB:
        src=im
        if per is not None: # erase person from line-art: soft-fill
            ln=lines(im); aa=cv2.dilate(a,np.ones((9,9))).astype(np.float32)/255; ln=ln*(1-aa)
        else: ln=lines(im)
        wb=lambda m:cv2.warpAffine(m,Mb,(W,H),flags=1,borderMode=cv2.BORDER_REFLECT_101)
        L=np.clip(wb(ln)*1.15,0,1)[...,None]; lum=wb(cv2.GaussianBlur(cv2.cvtColor(im,6),(0,0),3)).astype(np.float32)[...,None]/255
        B=BGB*(.86+.3*lum); B=B+(255-B)*GRID; B=B+(255-B)*L*(.62 if per is not None else .92)
    if needR:
        R=grade(wa(im,cv2.INTER_LANCZOS4).astype(np.float32))
        R=wa(im,cv2.INTER_LANCZOS4).astype(np.float32) if S.get("raw") else R*S.get("dk",1)*VIG
    O=B if not needR else R if not needB else B*(1-reg_real)+R*reg_real
    if glow is not None: O=O+(np.float32([255,250,240])-O)*np.clip(glow,0,1)
    def ov(O,s):
        p=f"ov/{i:04d}{s}.png"
        if not os.path.exists(p): return O
        q=cv2.imread(p,-1).astype(np.float32); al=q[...,3:]/255; return O*(1-al)+q[...,:3]*al
    O=ov(O,"b")
    if per is not None:
        sh=cv2.GaussianBlur(cv2.resize(per[1][...,0],(270,480)),(0,0),9); sh=cv2.resize(sh,(W,H))[...,None]; O=O*(1-.42*sh); O=O*(1-per[1])+per[0]*per[1]
        O=O*(1-.34*np.clip((Y-1050)/700,0,1)[...,None])   # низ темнее под субтитры
    O=ov(O,"f")
    # impacts & whips
    dx=dy=0;zz=1
    for t0,am in IMP:
        u=T-t0
        if 0<=u<.3: e=np.exp(-u*14); dx+=am*e*np.cos(u*95); dy+=am*e*np.sin(u*80+1); zz+=am*.0012*e
    if abs(dx)+abs(dy)>.4: O=cv2.warpAffine(O.astype(np.float32),np.float32([[zz,0,540-540*zz+dx],[0,zz,960-960*zz+dy]]),(W,H),flags=1,borderMode=cv2.BORDER_REFLECT_101)
    for t0 in WH:
        u=(T-t0)*30
        if -2.2<u<3: n=int({-2:50,-1:130,0:190,1:90,2:36}.get(int(np.floor(u+.01)),0)); 
        else: n=0
        if n: O=cv2.blur(O.astype(np.float32),(n|1,1))
    return np.clip(O,0,255).astype(np.uint8)
if __name__=="__main__":
    if sys.argv[1]=="s":
        from concurrent.futures import ProcessPoolExecutor as P
        L=[int(x) for x in sys.argv[2].split(",")]
        with P(4) as ex: R=list(ex.map(frame,L))
        R=[cv2.resize(r,(360,640),interpolation=3) for r in R]; n=7; R+=[R[0]*0]*(-len(R)%n)
        cv2.imwrite(sys.argv[3],np.vstack([np.hstack(R[j:j+n]) for j in range(0,len(R),n)]))
    else:
        import subprocess
        a,b=int(sys.argv[2]),int(sys.argv[3]); os.makedirs("out",exist_ok=True); o=f"out/{a:05d}.mp4"
        p=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30 -i - -c:v libx264 -preset veryfast -crf 8 -threads 1 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf scale=out_color_matrix=bt709 {o}.tmp.mp4".split(),stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(frame(i).tobytes())
        p.stdin.close(); assert p.wait()==0; os.replace(o+".tmp.mp4",o)
