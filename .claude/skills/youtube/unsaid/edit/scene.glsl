// UNSAID 03 "Last time". Scene units = 1080x1920 px, y down, timed in frames (30 fps).
float F, Z;
vec3 C;
float sat(float x){ return clamp(x,0.0,1.0); }
float E(float a, float b){ float t=sat((F-a)/(b-a)); return t*t*(3.0-2.0*t); }
float aa(float d){ return sat(0.5-d*Z); }
float cap(vec2 p, vec2 a, vec2 b, float r){ vec2 pa=p-a, ba=b-a; float h=sat(dot(pa,ba)/max(dot(ba,ba),1e-3)); return length(pa-ba*h)-r; }
float box(vec2 p, vec2 c, vec2 h, float r){ vec2 q=abs(p-c)-h+r; return length(max(q,0.0))+min(max(q.x,q.y),0.0)-r; }
float hash1(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
float hit(float f0, float dec){ return F<f0 ? 0.0 : sat((F-f0+1.0)/2.0)*exp(-(F-f0)/dec); }
void fillc(float d, vec3 c){ C=mix(C,c,aa(d)); }
const vec3 INK=vec3(0.075,0.075,0.085);
const vec3 GOLD=vec3(1.0,0.72,0.26);
const vec3 GOLDW=vec3(1.0,0.90,0.66);
const float D=76.0;
const float FL=1370.0;
const float FX=496.0;                 // father
const vec2 ST=vec2(590.0,640.0);      // the paper star
const float DX=932.0;                 // doorway

float PX,PY,DIR,SQ,LEAN,SC; vec2 HO,HN,HF,FN,FF; vec3 TONE;

// ---------- the boy: size, height above the floor, place
float kidS(){ return 0.46+0.10*E(23.0,38.0)+0.10*E(59.0,75.0)+0.12*E(124.0,148.0); }
float fall(float a, float b, float y0, float y1){ float t=sat((F-a)/(b-a)); return mix(y0,y1,t*t); }
float rise(float a, float b, float y0, float y1){ float t=sat((F-a)/(b-a)); return mix(y0,y1,1.0-(1.0-t)*(1.0-t)); }
float kidY(){
  float y;
  if(F<10.0) y=fall(0.0,10.0,800.0,922.0);
  else if(F<16.0) y=rise(10.0,16.0,922.0,962.0);
  else if(F<22.0) y=fall(16.0,22.0,962.0,908.0);
  else if(F<32.0) y=rise(22.0,32.0,908.0,827.0);
  else if(F<43.0) y=fall(32.0,43.0,827.0,926.0);
  else if(F<50.0) y=rise(43.0,50.0,926.0,972.0);
  else if(F<58.0) y=fall(50.0,58.0,972.0,910.0);
  else if(F<68.0) y=rise(58.0,68.0,910.0,854.0);
  else if(F<78.0) y=fall(68.0,78.0,854.0,928.0);
  else y=mix(928.0,FL-211.0*kidS(),E(78.0,104.0));
  y=mix(y,887.0,E(122.0,150.0)); if(F>150.0&&F<162.0) y+=2.0*sin(F*2.3);
  return mix(y,FL-211.0*kidS(),E(162.0,188.0));
}
float kidX(){ return ST.x+38.0*smoothstep(960.0,1190.0,kidY()); }
vec2 walk(float dist, float S, float off){      // planted feet for a given travelled distance, local units
  float ph=dist/(2.0*S)+off; float n=floor(ph), fr=ph-n; float x=(n-off)*2.0*S+0.5*S-dist; float t=sat((fr-0.5)*2.0);
  return vec2(x+2.0*S*t*t*(3.0-2.0*t),-20.0*sin(3.1416*t));
}
void poseKid(){
  SC=kidS(); SQ=1.0;
  float tn=sat((F-191.0)/7.0); DIR=tn<0.5?-1.0:1.0; SQ=mix(0.35,1.0,abs(tn-0.5)*2.0);
  float go=sat((F-197.0)/31.0); go=mix(go*go,go,0.65);
  PX=kidX()+430.0*go; PY=kidY();
  float air=1.0-E(92.0,104.0)+E(122.0,130.0); air*=1.0-E(180.0,188.0);
  float up=(1.0-E(4.0,9.0))+hit(24.0,30.0)*E(23.0,28.0)*(1.0-E(35.0,42.0))*1.6+E(59.0,64.0)*(1.0-E(71.0,77.0)); up=sat(up);
  float ask=E(106.0,113.0)*(1.0-E(122.0,128.0));
  float star=E(134.0,147.0)*(1.0-E(162.0,172.0));
  float a=sat(max(max(up,ask),star));
  LEAN=0.03+0.10*(1.0-a)*air+0.09*sat(go*8.0)*step(0.001,go);
  HO=vec2(5.0,-2.0); HO=mix(HO,vec2(-3.0,-8.0),a);
  HN=mix(vec2(20.0,12.0),vec2(78.0,-90.0),air); HF=mix(vec2(-10.0,14.0),vec2(70.0,-100.0),air);
  HN=mix(HN,vec2(66.0+6.0*sin(F*0.9)*ask,-240.0),a); HF=mix(HF,vec2(-10.0,-272.0),a); HF=mix(HF,vec2(20.0,-272.0),star); HN=mix(HN,vec2(70.0,-120.0),star);
  float k=sin(F*0.55);
  FN=mix(vec2(10.0,197.0),vec2(52.0+20.0*k,158.0),air); FF=mix(vec2(-10.0,197.0),vec2(4.0-20.0*k,176.0),air);
  if(go>0.0){ float dist=430.0*go/SC; vec2 w1=walk(dist,98.0,0.12), w2=walk(dist,98.0,0.62); float b=sat(go*7.0); FN=mix(FN,vec2(w1.x,197.0+w1.y*1.4),b); FF=mix(FF,vec2(w2.x,197.0+w2.y*1.4),b); float sw=48.0*sin(3.1416*dist/98.0); HN=mix(HN,vec2(20.0-sw,6.0-abs(sw)*0.25),b); HF=mix(HF,vec2(20.0+sw,6.0-abs(sw)*0.25),b); PY-=4.0*abs(sin(3.1416*dist/98.0))*b; }
  TONE=vec3(0.985,0.985,0.985);
}
float liftD(){ return E(352.0,377.0); }
void poseDad(){
  float old=E(262.0,300.0), up=liftD(); SC=1.0-0.05*old; SQ=1.0; DIR=1.0; PX=FX+10.0*up;
  float ky=kidY(), kx=kidX();
  float held=1.0-E(188.0,192.0);
  // knees: dip before every throw, deep before the last lift, soft when he puts him down
  float dip=22.0*(E(9.0,16.0)-E(16.0,22.0))+26.0*(E(42.0,50.0)-E(50.0,58.0))+16.0*(E(77.0,84.0)-E(84.0,92.0))+74.0*(E(90.0,106.0)-E(124.0,144.0))+58.0*(E(166.0,186.0)-E(196.0,214.0));
  if(F>126.0&&F<162.0) dip+=1.8*sin(F*2.1);
  PY=FL-211.0*SC+dip;
  float bend=E(88.0,104.0)-E(122.0,146.0)+0.92*(E(164.0,187.0)-E(200.0,218.0));
  PX-=24.0*bend; LEAN=0.02+0.27*bend+0.17*old*(1.0-E(318.0,346.0))+0.03*up;
  HO=vec2(4.0,-1.0); float look=(1.0-E(80.0,96.0))+E(130.0,146.0)*(1.0-E(166.0,180.0)); HO=mix(HO,vec2(-2.0,-7.0),sat(look)); HO=mix(HO,vec2(6.0,4.0),bend);
  HO=mix(HO,vec2(26.0,18.0),E(246.0,268.0)*(1.0-E(308.0,322.0))); HO=mix(HO,vec2(-2.0,-7.0),E(356.0,372.0));
  vec2 t=vec2(kx-24.0*kidS()-PX,max(ky,900.0)-2.0-PY);
  vec2 empty=vec2(118.0,-62.0+3.0*sin(F*0.12));
  HN=mix(t,empty,E(190.0,206.0)); HF=mix(t+vec2(12.0,-10.0),empty+vec2(14.0,-14.0),E(190.0,206.0));
  float dr=E(244.0,266.0); HN=mix(HN,vec2(20.0,16.0),dr); HF=mix(HF,vec2(-6.0,16.0),dr);
  float hug=E(330.0,346.0); HN=mix(HN,vec2(98.0,-96.0),hug); HF=mix(HF,vec2(100.0,-110.0),hug);
  HN=mix(HN,vec2(92.0,-40.0),up); HF=mix(HF,vec2(96.0,-232.0),E(358.0,378.0));
  float st=6.0*dip/44.0;
  FN=vec2(8.0+st,(FL-14.0-PY)/SC); FF=vec2(-14.0-st,(FL-14.0-PY)/SC);
  PY=mix(PY,906.0,up); float sw=9.0*sin((F-352.0)*0.17)*E(362.0,380.0);
  FN=mix(FN,vec2(16.0+sw,190.0),up); FF=mix(FF,vec2(-12.0-sw*0.7,184.0),up);
  float w=1.0-E(238.0,266.0)+E(320.0,340.0);
  TONE=vec3(mix(0.50,0.985,sat(w))); TONE.z+=0.010*(1.0-sat(w));
}
void poseSon(){
  SC=1.06; SQ=1.0; DIR=-1.0; float go=sat((F-303.0)/33.0); go=1.0-(1.0-go)*(1.0-go)*0.45-(1.0-go)*0.55;
  float tr=388.0*go; PX=1006.0-tr; float cr=24.0*(E(344.0,352.0)-E(352.0,366.0)); PY=FL-211.0*SC+cr;
  float hug=E(328.0,344.0), up=liftD();
  LEAN=0.05*(1.0-go)+0.10*hug*(1.0-up)-0.05*up; HO=vec2(6.0,0.0); HO=mix(HO,vec2(12.0,8.0),hug*(1.0-up)); HO=mix(HO,vec2(-2.0,-8.0),up);
  float dist=tr/SC; vec2 w1=walk(dist,104.0,0.1), w2=walk(dist,104.0,0.6); float b=1.0-E(328.0,338.0);
  FN=mix(vec2(6.0,(FL-14.0-PY)/SC),vec2(w1.x,197.0+w1.y),b); FF=mix(vec2(-16.0,(FL-14.0-PY)/SC),vec2(w2.x,197.0+w2.y),b);
  float sw=34.0*sin(3.1416*dist/104.0); HN=vec2(16.0-sw,12.0-abs(sw)*0.2); HF=vec2(10.0+sw,12.0-abs(sw)*0.2);
  vec2 h1=vec2((PX-474.0)/SC,(1078.0-PY)/SC), h2=vec2((PX-474.0)/SC,(985.0-PY)/SC); HN=mix(HN,mix(h1,h2,up),hug); HF=mix(HF,mix(h1+vec2(2.0,-30.0),h2+vec2(0.0,-22.0),up),hug);
  TONE=vec3(0.985);
}

vec2 ik(vec2 a, vec2 t, float l, float bend){ vec2 d=t-a; float L=max(length(d),1.0); vec2 n=d/L; float m=min(L,2.0*l-0.5); float h=sqrt(max(l*l-m*m*0.25,0.0)); return a+n*m*0.5+vec2(-n.y,n.x)*h*bend; }
vec2 reach(vec2 a, vec2 t, float l){ vec2 d=t-a; float L=max(length(d),1.0); return a+d/L*min(L,2.0*l-0.5); }
void part(float d, vec3 c, float ow){ C=mix(C,INK,aa(d-ow)); C=mix(C,c,aa(d)); }

void figure(vec2 p, float pack){
  vec2 q=vec2((p.x-PX)*DIR/SQ,p.y-PY)/SC;
  if(abs(q.x)>330.0||q.y<-420.0||q.y>330.0) return;
  float z0=Z; Z*=SC;
  float s=sin(LEAN), c=cos(LEAN); vec2 u=vec2(s,-c); float hk=mix(1.30,1.0,sat((SC-0.46)/0.50));
  vec2 neck=u*1.80*D, sh=u*1.66*D, hd=u*(2.20+0.5*hk)*D+HO;
  float la=0.97*D, ll=1.3*D;
  vec2 hn=reach(sh,HN,la), hf=reach(sh,HF,la), en=ik(sh,hn,la,1.0), ef=ik(sh,hf,la,1.0);
  vec2 fn=reach(vec2(0.0),FN,ll), ff=reach(vec2(0.0),FF,ll), kn=ik(vec2(0.0),fn,ll,-1.0), kf=ik(vec2(0.0),ff,ll,-1.0);
  float ra=0.195*D, rl=0.21*D, ow=0.095*D/sqrt(SC);
  float dfa=min(cap(q,sh,ef,ra),cap(q,ef,hf,ra));
  float dfl=min(min(cap(q,vec2(0.0),kf,rl),cap(q,kf,ff,rl)),cap(q,ff,ff+vec2(0.40*D,1.5),0.18*D));
  float dt=min(cap(q,vec2(0.0),neck-u*0.18*D,0.27*D),min(min(cap(q,vec2(0.0),kn,rl),cap(q,kn,fn,rl)),cap(q,fn,fn+vec2(0.40*D,1.5),0.18*D)));
  float dh=length(q-hd)-0.5*D*hk;
  float dna=min(cap(q,sh,en,ra),cap(q,en,hn,ra));
  float all=min(min(min(dfa,dfl),min(dt,dna)),dh);
  C+=vec3(0.13)*TONE.x*TONE.x*exp(-max(all-ow,0.0)/13.0);
  part(dfa,TONE*0.82,ow); part(dfl,TONE*0.82,ow);
  if(pack>0.5){ vec2 b=u*1.02*D-vec2(0.44*D,0.0); float dp=box(q,b,vec2(0.27*D,0.52*D),0.16*D); part(dp,vec3(0.36,0.35,0.36),ow); fillc(box(q,b+vec2(-3.0,12.0),vec2(0.16*D,0.16*D),5.0),vec3(0.27,0.262,0.27)); }
  part(dt,TONE,ow); part(dh,TONE,ow);
  part(dna,TONE,ow);
  Z=z0;
}

// ---------- star
float star5(vec2 p, float r, float rf){ vec2 k1=vec2(0.80901699,-0.58778525), k2=vec2(-0.80901699,-0.58778525); p.y=-p.y; p.x=abs(p.x); p-=2.0*max(dot(k1,p),0.0)*k1; p-=2.0*max(dot(k2,p),0.0)*k2; p.x=abs(p.x); p.y-=r; vec2 ba=rf*vec2(-k1.y,k1.x)-vec2(0.0,1.0); float h=clamp(dot(p,ba)/dot(ba,ba),0.0,r); return length(p-ba*h)*sign(p.y*ba.x-p.x*ba.y); }
float starL(){ return 0.72+0.42*hit(1.0,9.0)+0.42*hit(31.0,9.0)+0.42*hit(67.0,9.0)+0.36*hit(149.0,10.0)-0.62*E(228.0,292.0)+1.05*E(377.0,384.0)+0.45*hit(378.0,12.0); }
float starA(){ return 0.20*(hit(1.0,17.0)*cos((F-1.0)*0.36)+hit(31.0,17.0)*cos((F-31.0)*0.36)+hit(67.0,17.0)*cos((F-67.0)*0.36)+0.45*hit(149.0,14.0)*cos((F-149.0)*0.36)+0.9*hit(378.0,20.0)*sin((F-378.0)*0.33)); }

float doorO(){ return E(178.0,192.0)*(1.0-sat((F-220.0)/8.0)*sat((F-220.0)/8.0))+E(296.0,304.0)*(1.0-E(328.0,342.0)); }

void room(vec2 p){
  float L=starL(); float yrs=(F>262.0&&F<301.0)?0.5-0.5*cos((F-262.0)*0.4833):0.0; float gy=E(22.0,30.0)*(1.0-E(32.0,40.0))+E(58.0,66.0)*(1.0-E(68.0,76.0))+E(122.0,134.0)*(1.0-E(138.0,150.0));
  float day=max(yrs,gy*0.8);
  float r=length((p-ST)*vec2(1.0,0.92));
  vec3 base=vec3(0.026,0.025,0.032)+vec3(0.105,0.100,0.098)*(0.55+0.45*sat(L))*(1.0-0.45*smoothstep(700.0,1370.0,p.y));
  C=base+GOLD*0.30*L*exp(-r/230.0)+vec3(0.10,0.085,0.055)*L*exp(-r/520.0);
  C+=vec3(0.060,0.064,0.078)*day;
  fillc(box(p,vec2(540.0,1361.0),vec2(392.0,9.0),0.0),C*0.72);
  // window
  { vec2 c=vec2(758.0,838.0); float d=box(p,c,vec2(66.0,92.0),3.0); fillc(d-7.0,vec3(0.22,0.213,0.215)*(0.6+0.5*L)); vec3 sky=mix(vec3(0.016,0.017,0.030),vec3(0.34,0.36,0.41),day); if(hash1(floor((p-c)/11.0))>0.93) sky+=vec3(0.20)*(1.0-day)*aa(length(p-c-(floor((p-c)/11.0)+0.5)*11.0)-0.9); fillc(d,sky); fillc(max(d,abs(p.x-c.x)-2.5),vec3(0.24,0.23,0.23)*(0.6+0.5*L)); fillc(max(d,abs(p.y-c.y)-2.5),vec3(0.24,0.23,0.23)*(0.6+0.5*L)); fillc(box(p,c+vec2(0.0,102.0),vec2(82.0,5.0),1.0),vec3(0.33,0.32,0.315)*(0.6+0.5*L)); }
  // clock: its hands run when years pass
  { vec2 c=vec2(292.0,800.0); float d=length(p-c); fillc(d-46.0,vec3(0.36,0.345,0.34)*(0.6+0.5*L)); fillc(d-40.0,vec3(0.085,0.082,0.088)); float an=atan(p.y-c.y,p.x-c.x); float tk=abs(fract(an/0.5235988)-0.5); if(d>30.0&&d<36.0) C=mix(C,vec3(0.42)*(0.6+0.5*L),smoothstep(0.42,0.46,tk));
    float t=F*0.0035+6.2832*(1.0*E(22.0,42.0)+1.0*E(58.0,78.0)+2.0*E(122.0,150.0)+7.0*E(262.0,301.0)); vec2 a=vec2(sin(t),-cos(t)), b=vec2(sin(t/12.0+4.4),-cos(t/12.0+4.4)); fillc(cap(p,c,c+a*30.0,1.7),vec3(0.86)*(0.6+0.4*sat(L))); fillc(cap(p,c,c+b*19.0,2.4),vec3(0.86)*(0.6+0.4*sat(L))); fillc(d-3.5,vec3(0.86)); }
  // armchair
  { float k=0.55+0.55*L; fillc(box(p,vec2(196.0,1232.0),vec2(27.0,98.0),20.0),vec3(0.20,0.192,0.194)*k); fillc(box(p,vec2(262.0,1300.0),vec2(84.0,28.0),13.0),vec3(0.245,0.235,0.236)*k); fillc(box(p,vec2(258.0,1240.0),vec2(66.0,12.0),11.0),vec3(0.285,0.272,0.27)*k); fillc(box(p,vec2(200.0,1348.0),vec2(7.0,22.0),2.0),vec3(0.13)*k); fillc(box(p,vec2(326.0,1348.0),vec2(7.0,22.0),2.0),vec3(0.13)*k); }
  // growth marks beside the door
  { float k=0.55+0.5*L; fillc(box(p,vec2(868.0,1130.0),vec2(1.3,240.0),0.0),vec3(0.24,0.23,0.23)*k);
    for(int i=0;i<5;i++){ float s=i==0?0.46:(i==1?0.56:(i==2?0.66:(i==3?0.78:1.06))); float on=i==0?1.0:(i==1?E(43.0,49.0):(i==2?E(79.0,85.0):(i==3?E(152.0,158.0):E(386.0,393.0)))); float y=FL-450.0*s; float x1=mix(850.0,886.0,on); if(on>0.0) fillc(cap(p,vec2(850.0,y),vec2(x1,y),1.9),mix(vec3(0.66,0.64,0.62)*k,GOLDW,i==4?0.8:0.0)); } }
  // school bag waits by the door until he takes it
  if(F<213.0) { float k=0.6+0.5*L; vec2 c=vec2(806.0,1330.0); fillc(box(p,c+vec2(0.0,-38.0),vec2(9.0,12.0),8.0),vec3(0.26)*k); fillc(box(p,c+vec2(0.0,-36.0),vec2(5.0,8.0),5.0),C*0.4); fillc(box(p,c,vec2(23.0,38.0),12.0),vec3(0.36,0.35,0.36)*k); fillc(box(p,c+vec2(0.0,12.0),vec2(14.0,14.0),5.0),vec3(0.27,0.262,0.27)*k); }
  // star on its thread
  float A=starA(); vec2 pv=vec2(ST.x,522.0); vec2 sc=pv+vec2(sin(A),cos(A))*(ST.y-522.0);
  fillc(cap(p,pv,sc-vec2(sin(A),cos(A))*30.0,0.9),vec3(0.42,0.40,0.38));
  float dl=length(p-sc); C+=GOLD*L*(0.42*exp(-dl/34.0)+0.14*exp(-dl/90.0));
  vec2 q=p-sc; float ca=cos(-A), sa=sin(-A); q=mat2(ca,-sa,sa,ca)*q; float ds=star5(q,34.0,0.50)-3.0;
  fillc(ds-3.0,vec3(0.16,0.12,0.06)); fillc(ds,mix(vec3(0.34,0.27,0.16),mix(GOLD,GOLDW,sat(L*0.62+0.25*exp(-dl/14.0))),sat(0.22+L)));
}
void people(vec2 p){
  if(F<231.0){ poseKid(); figure(p,F>=213.0?1.0:0.0); }
  poseDad(); figure(p,0.0);
  if(F>=302.0){ poseSon(); figure(p,0.0); }
}

vec4 pixel(vec2 uv){
  F=floor(u_time*30.0+0.5);
  float push=E(338.0,392.0);
  Z=1.0+0.028*F/425.0+0.085*push;
  vec2 cc=vec2(540.0,mix(1040.0,960.0,push));
  // opening close-up on the boy and the star, then one slow pull back to the full room
  float m=exp(0.6931*(1.0-E(42.0,112.0))), near=sat((m-1.0)*6.0);
  vec2 scr=uv*vec2(1080.0,1920.0), fx=vec2(590.0,534.0);
  vec2 w=cc+(fx+(scr-fx)/m-cc)/Z; Z*=m;
  float L=starL(), dO=doorO(); vec3 edge=vec3(0.46,0.445,0.45), wall=vec3(0.125,0.120,0.128);
  C=vec3(0.004,0.0,0.008);
  // night outside
  { vec2 gi=floor(w/58.0), gf=w-gi*58.0; float h=hash1(gi); if(h>0.84&&w.y<1200.0){ vec2 sp=vec2(10.0+36.0*hash1(gi+3.1),10.0+36.0*hash1(gi+7.7)); C+=vec3(0.30,0.31,0.36)*(h-0.78)*3.4*aa(length(gf-sp)-1.1); } }
  if(w.x>950.0&&w.y>860.0&&w.y<FL+60.0){ float dx=w.x-950.0; C+=mix(vec3(0.9,0.85,0.78),GOLDW,0.5)*0.17*dO*(0.5+0.5*L)*exp(-dx/60.0)*smoothstep(900.0-dx*0.1,925.0,w.y)*smoothstep(FL+30.0,FL-20.0,w.y); if(w.y>FL) C=mix(C,vec3(0.05,0.049,0.055)*exp(-(w.y-FL)/40.0),0.8); C=mix(C,edge*0.55*exp(-dx/90.0),aa(abs(w.y-FL-1.0)-1.0)); }
  bool inx=w.x>148.0&&w.x<DX;
  if(w.x>128.0&&w.x<952.0&&w.y>500.0){
    if(inx&&w.y>522.0&&w.y<FL) room(w);
    else if(inx&&w.y>=FL&&w.y<FL+50.0){ float dy=w.y-FL; vec2 m=vec2(w.x+0.8*sin(w.y*0.9),FL-dy*1.15); room(m); people(m); vec3 rf=C; vec3 fl=mix(vec3(0.085,0.080,0.080),vec3(0.03,0.028,0.030),dy/50.0)*(0.5+0.5*L)+GOLD*0.06*L*exp(-abs(w.x-ST.x)/200.0)*(1.0-dy/50.0); C=fl+rf*0.34*exp(-dy/38.0); }
    else { float dk=1.0-smoothstep(1420.0,1530.0,w.y); C=wall*(w.y>FL?0.6:1.0)*dk; if(w.y>FL+50.0) C=wall*0.42*dk; if(w.x>=DX&&w.y>902.0&&w.y<FL) C=vec3(0.035,0.036,0.045)+vec3(0.20,0.185,0.165)*dO*(0.5+0.5*L); }
    float in1=box(w,vec2(540.0,946.0),vec2(392.0,424.0),0.0); C=mix(C,edge*(0.55+0.35*L),aa(abs(in1)-1.3)*(w.x>926.0&&w.y>902.0&&w.y<FL-3.0?0.0:1.0));
    C=mix(C,edge*0.55,aa(abs(w.y-(FL+50.0))-1.0));
    float ow=max(max(128.0-w.x,w.x-952.0),500.0-w.y); C=mix(C,edge*1.2*(1.0-smoothstep(1420.0,1530.0,w.y)),aa(abs(ow+1.4)-1.4)*(w.x>944.0&&w.y>902.0&&w.y<FL-1.0?0.0:1.0));
  }
  fillc(box(w,vec2(540.0,497.0),vec2(432.0,7.0),1.0),wall*1.3); fillc(box(w,vec2(540.0,490.6),vec2(432.0,1.3),0.0),edge*1.05);
  // door leaf: swings outwards, seen edge-on when shut
  { float wd=112.0*sin(1.5708*dO); vec3 fr=vec3(0.80,0.78,0.76)*(0.55+0.35*L); fillc(box(w,vec2(941.0,898.0),vec2(15.0,5.0),1.0),fr*0.8);
    if(wd>1.0&&w.x>941.0){ float d=box(w,vec2(941.0+0.5*wd,1137.0),vec2(0.5*wd,232.0),1.0); fillc(d,vec3(0.155,0.148,0.148)*(0.55+0.45*L)); C=mix(C,edge*0.7,aa(abs(d+1.0)-1.0)); fillc(length((w-vec2(941.0+wd*0.86,1150.0))/vec2(0.3+0.7*dO,1.0))-5.0,fr); }
    float sh=1.0-sat(dO*3.0); C=mix(C,mix(C,fr*0.62,aa(box(w,vec2(941.0,1136.0),vec2(4.5,234.0),0.0))),sh); C=mix(C,mix(C,vec3(0.90,0.87,0.80)*(0.5+0.5*sat(L)),aa(box(w,vec2(941.0,1136.0),vec2(1.6,232.0),0.0))),sh); }
  vec3 bg=C; if(w.y<FL+40.0) { people(w); C=mix(C,bg,smoothstep(962.0,1034.0,w.x)); }
  C+=GOLD*0.05*sat(L-0.6)*exp(-length(w-ST)/300.0);
  C=mix(C,vec3(0.004,0.0,0.008),near*smoothstep(1340.0,1535.0,scr.y));
  C+=(hash1(floor(uv*vec2(1080.0,1920.0))+fract(F*0.137)*61.0)-0.5)*0.0055;
  return vec4(clamp(C,vec3(0.004,0.0,0.008),vec3(1.0)),1.0);
}
