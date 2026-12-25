/* BOYAW («краска»): стиль Музаффара. Всё рисуется на одном холсте и считается только от времени t (секунды),
   поэтому любой кадр можно снять отдельно. Слои: wall (стена и всё, что за головой) → человек → front → субтитры → top. */
const W=1080,H=1920,X=document.getElementById('c').getContext('2d');
const BL='#1440e6',YE='#ffc21a',RD='#ff2a12',DK='#10131c',CR='#d8cfc0',COL={blue:BL,yellow:YE,red:RD,white:'#e9ecf2'},INK=c=>c==YE||c==COL.white?DK:'#fff';
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),pr=(t,a,d)=>cl((t-a)/d),lerp=(a,b,k)=>a+(b-a)*k;
const out=x=>1-Math.pow(1-x,3),io=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2,inn=x=>x*x*x;
const back=(x,s=1.6)=>x<=0?0:x>=1?1:1+(s+1)*Math.pow(x-1,3)+s*Math.pow(x-1,2);
const rnd=(i,s=0)=>{const v=Math.sin(i*127.1+s*311.7+.5)*43758.5453;return v-Math.floor(v)};
const noise=(x,s=0)=>{const i=Math.floor(x),f=x-i,u=f*f*(3-2*f);return lerp(rnd(i,s),rnd(i+1,s),u)};
const cv=()=>{const c=document.createElement('canvas');c.width=W;c.height=H;return c.getContext('2d')};
const font=(c,w,s,ls=0)=>{c.font=`${w} ${s}px M`;c.letterSpacing=ls+'px'};
const rr=(c,x,y,w,h,r)=>{c.beginPath();c.roundRect(x,y,w,h,r)};
const cover=(c,i,x,y,w,h,z=1,oy=.5)=>{if(!i)return;const k=Math.max(w/i.width,h/i.height)*z,a=i.width*k,b=i.height*k;c.save();c.beginPath();c.rect(x,y,w,h);c.clip();c.drawImage(i,x+(w-a)/2,y+(h-b)*oy,a,b);c.restore()};
const seed=s=>[...s].reduce((a,c)=>(a*31+c.charCodeAt(0))%997,7);
const mk=cv(),sh=cv();

/* ---------- мазок краски ---------- */
function strokePath(c,x0,x1,y0,y1,s,k){          // рваный край; k: сколько уже закрашено слева направо
  const xe=lerp(x0,x1,k),st=14;c.beginPath();
  for(let x=x0;x<=xe;x+=st)c.lineTo(x,y0+(noise(x/38,s)-.5)*16+(noise(x/9,s+1)-.5)*5);
  for(let y=y0;y<=y1;y+=10)c.lineTo(xe+(noise(y/16,s+5)-.5)*(k>=1?46:10),y);
  for(let x=xe;x>=x0;x-=st)c.lineTo(x,y1+(noise(x/42,s+2)-.5)*18+(noise(x/8,s+3)-.5)*5);
  for(let y=y1;y>=y0;y-=10)c.lineTo(x0+(noise(y/15,s+4)-.5)*42,y);c.closePath()}
function streaks(c,x0,x1,y0,y1,s,k){c.save();c.globalCompositeOperation='destination-out';for(let i=0;i<26;i++){const y=lerp(y0,y1,rnd(i,s)),L=60+rnd(i,s+1)*170,e=i%2?x0-20:lerp(x0,x1,k)+20;if(!(i%2)&&k<1)continue;c.globalAlpha=.35+.5*rnd(i,s+2);c.beginPath();const d=i%2?1:-1;c.moveTo(e,y-1);c.lineTo(e+d*L,y);c.lineTo(e,y+2+rnd(i,s+3)*4);c.fill()}c.restore()}
// o:{x0,x1,y0,y1,s,k, col|img, v:вертикальный, drip:[[x,длина,когда]], bg:кадр стены (рейки видны сквозь краску)}
function paint(t,o){
  if(o.k<=0)return;const m=mk;m.setTransform(1,0,0,1,0,0);m.globalAlpha=1;m.globalCompositeOperation='source-over';m.clearRect(0,0,W,H);m.save();if(o.v){m.translate(o.x0,o.y0);m.rotate(Math.PI/2);m.scale(1,-1)}
  const a=o.v?[0,o.y1-o.y0,0,o.x1-o.x0]:[o.x0,o.x1,o.y0,o.y1];m.fillStyle='#fff';strokePath(m,...a,o.s,o.k);m.fill();streaks(m,...a,o.s,o.k);m.restore();
  if(o.drip)for(const [x,l,d] of o.drip){const q=out(pr(t,d,1.1))*l;if(q>2){m.fillStyle='#fff';rr(m,x-6,o.y1-12,12,q+12,6);m.fill();m.beginPath();m.arc(x,o.y1+q,9,0,7);m.fill()}}
  m.globalCompositeOperation='source-in';
  if(o.img)cover(m,o.img,...(o.ir||[o.x0-30,o.y0-30,o.x1-o.x0+60,o.y1-o.y0+60]),o.z||1.02+.05*o.k,o.ir?.5:.62);
  else{m.fillStyle=o.col;m.fillRect(0,0,W,H);m.globalCompositeOperation='source-atop';for(let i=0;i<34;i++){const y=lerp(o.y0,o.y1,rnd(i,o.s+9));m.fillStyle=i%2?'rgba(255,255,255,.05)':'rgba(0,0,30,.07)';o.v?m.fillRect(lerp(o.x0,o.x1,rnd(i,o.s+9)),0,3+rnd(i,3)*14,H):m.fillRect(0,y,W,3+rnd(i,3)*14)}
   if(o.bg){m.globalAlpha=.42;m.globalCompositeOperation='multiply';const s=sh;s.globalCompositeOperation='copy';s.filter='grayscale(1) brightness(3.1) contrast(1.25)';s.drawImage(o.bg,0,0,W,H);s.filter='none';s.globalCompositeOperation='destination-in';s.drawImage(m.canvas,0,0);m.drawImage(s.canvas,0,0);m.globalAlpha=1}}
  X.save();X.shadowColor='rgba(0,0,0,.35)';X.shadowBlur=14;X.shadowOffsetY=5;X.drawImage(m.canvas,0,0);X.restore()}
function roller(x,y,L,rot,col,spin=0){X.save();X.translate(x,y);X.rotate(rot);X.shadowColor='rgba(0,0,0,.5)';X.shadowBlur=30;X.shadowOffsetX=-14;X.shadowOffsetY=16;
  X.strokeStyle='#c9ced6';X.lineWidth=13;X.lineJoin='round';X.beginPath();X.moveTo(0,L/2);X.lineTo(0,L/2+34);X.lineTo(92,L/2+34);X.lineTo(92,40);X.lineTo(150,40);X.stroke();
  X.fillStyle=YE;rr(X,140,14,210,52,24);X.fill();X.fillStyle='rgba(0,0,0,.18)';for(let i=0;i<5;i++)X.fillRect(180+i*28,14,8,52);
  const g=X.createLinearGradient(-44,0,44,0);g.addColorStop(0,'rgba(0,0,0,.45)');g.addColorStop(.35,'rgba(255,255,255,.28)');g.addColorStop(1,'rgba(0,0,0,.5)');
  X.fillStyle=col;rr(X,-44,-L/2,88,L,20);X.fill();X.shadowColor='transparent';X.fillStyle=g;X.fill();X.save();X.clip();for(let i=0;i<150;i++){X.fillStyle=i%2?'rgba(255,255,255,.16)':'rgba(0,0,20,.16)';const u=((rnd(i,1)*88+spin)%88+88)%88-44;X.beginPath();X.arc(u,(rnd(i,2)-.5)*L,2+rnd(i,3)*3,0,7);X.fill()}X.restore();X.restore()}
function wipe(q,f){if(q<=0)return f();if(q>=1)return;X.save();X.beginPath();const x=lerp(-60,1140,io(q));X.moveTo(1200,0);for(let y=0;y<=H;y+=16)X.lineTo(x+(noise(y/20,77)-.5)*70,y);X.lineTo(1200,H);X.closePath();X.clip();f();X.restore()}
function brushLine(x0,y0,x1,y1,w,k,col,s){if(k<=0)return;const L=Math.hypot(x1-x0,y1-y0);X.save();X.translate(x0,y0);X.rotate(Math.atan2(y1-y0,x1-x0));X.shadowColor='rgba(0,0,0,.3)';X.shadowBlur=12;X.fillStyle=col;strokePath(X,0,L,-w/2,w/2,s,k);X.fill();X.restore()}

/* ---------- предметы ---------- */
function badge(x,y,r,k,kind,col){if(k<=0)return;const z=back(k,2.4);X.save();X.translate(x,y);X.scale(z,z);X.shadowColor='rgba(0,0,0,.4)';X.shadowBlur=22;X.fillStyle=col;X.beginPath();X.arc(0,0,r,0,7);X.fill();X.shadowColor='transparent';X.strokeStyle=X.fillStyle=col==YE?DK:'#fff';X.lineWidth=r*.24;X.lineCap='round';X.lineJoin='round';
  if(kind=='='||kind=='≠'){X.fillRect(-r*.5,-r*.32,r,r*.21);X.fillRect(-r*.5,r*.11,r,r*.21);if(kind=='≠'){X.rotate(.5);X.fillRect(-r*.1,-r*.7,r*.2,r*1.4)}}
  else if(kind=='?'){font(X,900,r*1.35);X.textAlign='center';X.fillText('?',0,r*.48)}
  else{X.beginPath();if(kind=='v'){X.moveTo(-r*.42,r*.02);X.lineTo(-r*.1,r*.34);X.lineTo(r*.45,-r*.32)}else{X.moveTo(-r*.34,-r*.34);X.lineTo(r*.34,r*.34);X.moveTo(r*.34,-r*.34);X.lineTo(-r*.34,r*.34)}X.stroke()}X.restore()}
function bucket(x,y,col,num,k,name,hop=0){if(k<=0)return;const z=back(k,1.4);X.save();X.translate(x,y+(1-z)*300-hop*46);X.rotate((1-z)*.25+hop*.05);X.scale(1.02,1.02);X.globalAlpha*=cl(k*3);X.shadowColor='rgba(0,0,0,.5)';X.shadowBlur=34;X.shadowOffsetY=16;
  X.strokeStyle='#aeb4bf';X.lineWidth=9;X.beginPath();X.ellipse(0,-92,112,96,0,Math.PI,0);X.stroke();
  const g=X.createLinearGradient(-122,0,122,0);g.addColorStop(0,'#b9bfca');g.addColorStop(.3,'#fff');g.addColorStop(.75,'#e4e7ee');g.addColorStop(1,'#a2a9b6');X.fillStyle=g;X.beginPath();X.moveTo(-122,-92);X.lineTo(122,-92);X.lineTo(100,112);X.quadraticCurveTo(0,142,-100,112);X.closePath();X.fill();X.shadowColor='transparent';
  X.fillStyle='#9aa1ae';X.beginPath();X.ellipse(0,-92,126,32,0,0,7);X.fill();X.fillStyle=col;X.beginPath();X.ellipse(0,-90,112,25,0,0,7);X.fill();X.fillStyle='rgba(255,255,255,.28)';X.beginPath();X.ellipse(-34,-97,44,7,-.08,0,7);X.fill();
  X.fillStyle=col;X.beginPath();X.moveTo(-104,-78);[[-86,30],[-62,-34],[-40,10],[-14,-50],[14,-8],[40,-54],[66,24],[90,-30],[106,-78]].forEach(([a,b],i,A)=>{const q=A[i-1]||[-104,-78];X.quadraticCurveTo(a,q[1]*.2+b,a,b);X.quadraticCurveTo(a+8,-64,a+12,-62)});X.ellipse(0,-86,112,27,0,0,Math.PI);X.closePath();X.fill();
  X.fillStyle=DK;X.textAlign='center';font(X,900,name?96:122,-4);X.fillText(num,0,name?64:96);if(name){let s=40;font(X,800,s,-1);const w=X.measureText(name).width;if(w>186)font(X,800,s*186/w,-1);X.fillText(name,0,108)}X.restore()}
// карточка-образец краски: белая рамка, внутри f(x,y,w,h), снизу подпись
function swatch(x,y,w,h,name,f,ap,rot=0){if(ap<=0)return;const k=back(ap,1.3),bh=h-(name?96:20);X.save();X.translate(x+w/2,y+h/2+(1-k)*260);X.rotate(rot+(1-k)*.12);X.globalAlpha*=cl(ap*3);X.translate(-w/2,-h/2);X.shadowColor='rgba(0,0,0,.45)';X.shadowBlur=36;X.shadowOffsetY=16;X.fillStyle='#fff';rr(X,0,0,w,h,16);X.fill();X.shadowColor='transparent';X.save();rr(X,10,10,w-20,bh,9);X.clip();f(10,10,w-20,bh);X.restore();
  if(name){X.fillStyle=DK;font(X,900,46,-1);X.textAlign='left';const q=X.measureText(name).width;if(q>w-48)font(X,900,46*(w-48)/q,-1);X.fillText(name,24,h-32)}X.restore()}
function concrete(x,y,w,h,c='#a6a8ae'){X.fillStyle=c;X.fillRect(x,y,w,h);for(let i=0;i<110;i++){X.fillStyle=i%2?'rgba(0,0,0,.08)':'rgba(255,255,255,.12)';X.beginPath();X.arc(x+rnd(i,7)*w,y+rnd(i,8)*h,2+rnd(i,9)*8,0,7);X.fill()}}
function peelOff(x,y,w,h,p,s=5){                 // дешёвая краска: трескается и отваливается, под ней бетон
  concrete(x,y,w,h,'#8d9098');const n=Math.round(w/42),m=Math.round(h/42),cw=w/n,ch=h/m;const V=(i,j)=>[x+i*cw+(i>0&&i<n?(rnd(i*31+j,s)-.5)*cw*.8:0),y+j*ch+(j>0&&j<m?(rnd(i*17+j,s+1)-.5)*ch*.8:0)];
  for(let j=0;j<m;j++)for(let i=0;i<n;i++){const d=rnd(i*13+j*7,s+2)*.72,q=pr(p,d,.26);if(q>=1)continue;const P=[V(i,j),V(i+1,j),V(i+1,j+1),V(i,j+1)],cx=x+(i+.5)*cw,cy=y+(j+.5)*ch;X.save();X.translate(cx,cy+inn(q)*h*1.1);X.rotate(q*(rnd(i+j,s+3)-.5)*3);X.scale(1,1-q*.4);if(p>0){X.shadowColor='rgba(0,0,0,.5)';X.shadowBlur=q>0?12:2;X.shadowOffsetY=q>0?8:1}
   X.fillStyle=CR;X.beginPath();P.forEach((v,k)=>k?X.lineTo(v[0]-cx,v[1]-cy):X.moveTo(v[0]-cx,v[1]-cy));X.closePath();X.fill();if(p<=0){X.strokeStyle=CR;X.lineWidth=2;X.stroke()}X.restore()}}
function panel(x,y,w,h,k,f,o=0){if(k<=0||o>=1)return;const z=back(k,1.2);X.save();X.globalAlpha=cl(k*3)*(1-o);X.translate(x+w/2,y+h/2+(1-z)*260+inn(o)*200);X.rotate((1-z)*.05);X.translate(-w/2,-h/2);X.shadowColor='rgba(0,0,0,.45)';X.shadowBlur=36;X.shadowOffsetY=16;X.fillStyle='#fff';rr(X,0,0,w,h,18);X.fill();X.shadowColor='transparent';f(w,h);X.restore()}
function ribbon(t,a,d,S){                         // росчерк из логотипа Mehrjon: синяя лента с тёплой кромкой
  const p=pr(t,a,d);if(p<=0||p>=1)return;const L=[[RD,300],['#ff8a00',262],[YE,214],['#fff',128],[BL,98]],h=out(cl(p*1.75)),e=inn(cl((p-.4)/.6));if(h<=e)return;
  const Q=u=>[-420+u*1980,1560-u*1250+Math.sin(u*Math.PI)*430],wd=u=>S*Math.pow(Math.sin(Math.PI*cl((u-e)/(h-e))),.62);X.save();X.shadowColor='rgba(0,0,20,.35)';X.shadowBlur=40;
  L.forEach(([c,o])=>{X.fillStyle=c;X.beginPath();const A=[],B=[];for(let j=0;j<=60;j++){const u=lerp(e,h,j/60),[x,y]=Q(u),[x2,y2]=Q(u+.01),l=Math.hypot(x2-x,y2-y),nx=-(y2-y)/l,ny=(x2-x)/l,w=wd(u);A.push([x+nx*o*w*1.15,y+ny*o*w*1.15]);B.unshift([x-nx*330*w*1.15*2.05,y-ny*330*w*1.15*2.05])}[...A,...B].forEach((v,i)=>i?X.lineTo(...v):X.moveTo(...v));X.closePath();X.fill();X.shadowColor='transparent'});X.restore()}

/* ================= то, чем пишутся сцены ================= */
const BO={dur:10,fps:30,n:0,cues:[],L:[],CAP:[],ck:[[0,1]],grade:{wall:'brightness(.9) saturate(.88)',man:'brightness(1.04) contrast(1.02)'},clips:{},IM:{},bad:[],
 config(o){Object.assign(this,o)},
 cue(t,k,g=.3,o={}){this.cues.push({t:+t.toFixed(3),k,g,...o})},
 on(z,a,b,draw,need){this.L.push({z,a,b,draw,need})},
 cam(k){this.ck=k},                               // [[время,масштаб,центр x,центр y],…]; две строки с одним временем: резкая смена
 frame(t){let k=Math.floor(t*this.fps+1e-6);const n=this.n;if(n){if(k>=n)k=2*n-2-k;k=cl(k,0,n-1)}return k+1},   // после конца записи кадры идут назад: он «улыбается» под концовкой
 clipUrl(n,t,sp=1){if(!n)return null;const c=this.clips[n];if(!c){if(!this.bad.includes(n)){this.bad.push(n);console.log('НЕТ КЛИПА '+n+': scripts/clip.sh')}return null}return `clips/${n}/${String(Math.min(c.n-1,Math.max(0,Math.floor(t*30*sp)))).padStart(3,'0')}.jpg`},
 load(u){return this.IM[u]||(this.IM[u]=new Promise((r,j)=>{const i=new Image;i.onload=()=>{this.IM[u].v=i;r(i)};i.onerror=()=>j(Error('нет файла '+u));i.src=u}))},
 im(u){return u&&this.IM[u]&&this.IM[u].v},
 async boot(){try{this.clips=await(await fetch('clips/index.json')).json()}catch{}try{this.n=(await(await fetch('f/index.json')).json()).n}catch{}await Promise.all(['900','800','700'].map(w=>document.fonts.load(w+' 50px M','aǵıÍЯӨ')));this.ready=true}};
const src=(n,a,sp=1)=>typeof n=='function'?n:Object.assign((x,y,w,h,t,z=1,oy=.5)=>{const i=BO.im(BO.clipUrl(n,t-a,sp));if(i)cover(X,i,x,y,w,h,z,oy);else ph(x,y,w,h)},{url:t=>BO.clipUrl(n,t-a,sp)});
const ph=(x,y,w,h)=>{const g=X.createLinearGradient(x,y,x+w,y+h);g.addColorStop(0,'#8f97a6');g.addColorStop(1,'#4b5160');X.fillStyle=g;X.fillRect(x,y,w,h)};   // место под клип в демо
const dripSet=(s,x0,x1)=>[[.08,120,.24],[.14,54,.3],[.83,150,.5],[.89,70,.6],[.96,104,.6]].map(([u,l,d],i)=>[lerp(x0,x1,(s%2?1-u:u)),l*(.85+.3*rnd(i,s)),d]);

/* титр валиком за головой. o: col blue|yellow|red, y (середина), h, size, x0, x1, d, drip, clip+clipAt (сначала валик «открывает» видео, потом слово его закрашивает), speed, ruler, front */
BO.title=(a,b,txt,o={})=>{const O={col:'blue',y:270,h:326,size:212,x0:36,x1:1044,d:.5,speed:.8,wipe:1,...o},c=COL[O.col],s=O.seed??seed(txt),y0=O.y-O.h/2,y1=O.y+O.h/2,ia=O.clip!==undefined?(O.clipAt??a-.7):null,sr=ia!=null&&src(O.clip,ia,O.speed),dr=(O.drip??O.col!='yellow')&&dripSet(s,O.x0,O.x1).map(v=>[v[0],v[1],a+v[2]]);
 BO.cue(a,'roll',.32,{d:O.d+.05});if(ia!=null)BO.cue(ia,'roll',.3,{d:.6});
 BO.on(O.front?'front':'wall',ia??a,b+.3,t=>{const bg=O.front?null:BO.wallNow;wipe(O.wipe?pr(t,b,.28):t>=b?1:0,()=>{const my=O.y;
  if(ia!=null){const p=io(pr(t,ia,.55)),u=sr.url&&BO.im(sr.url(t));paint(t,{x0:O.x0,x1:O.x1,y0:y0+6,y1:y1-6,s:s+20,k:p,img:u,col:'#7c8494'});if(p>0&&p<1)roller(lerp(O.x0,O.x1,p),my,O.h+12,0,COL.white,p*900)}
  const k=io(pr(t,a,O.d));if(k<=0)return;paint(t,{x0:O.x0,x1:O.x1,y0,y1,s,k,col:c,drip:dr,bg});
  X.save();X.beginPath();X.rect(0,0,lerp(O.x0,O.x1+20,k)-40,H);X.clip();X.fillStyle=INK(c);font(X,900,O.size,-O.size*.043);X.textAlign='center';const w0=X.measureText(txt).width,z=Math.min(1,(O.x1-O.x0-56)/w0);X.translate((O.x0+O.x1)/2,my+O.size*z*.355);X.scale(z,z);X.fillText(txt,0,0);X.restore();
  if(O.ruler){X.save();X.strokeStyle='rgba(255,255,255,.9)';for(let i=0;i<=40;i++){const q=pr(t,a+.3+i*.012,.12);if(q<=0)continue;X.lineWidth=i%5?3:5;X.beginPath();X.moveTo(70+i*23.5,y1-14);X.lineTo(70+i*23.5,y1-14-(i%5?20:40)*q);X.stroke()}X.restore()}
  if(k<1)roller(lerp(O.x0,O.x1,k),my,O.h+24,0,c,k*900)})},t=>[ia!=null&&t<a+O.d+.1&&sr.url&&sr.url(t)]);
 if(O.ruler)for(let i=0;i<8;i++)BO.cue(a+.3+i*.06,'tick',.09)};
// мазок с живым видео без слова; слова поверх ставь обычным BO.title
BO.strip=(a,b,clip,o={})=>{const O={y:251,h:346,x0:36,x1:1044,speed:.8,...o},sr=src(clip,a,O.speed);BO.cue(a,'roll',.32,{d:.55});BO.on('wall',a,b+.3,t=>wipe(pr(t,b,.28),()=>{const k=io(pr(t,a,.5)),u=sr.url&&BO.im(sr.url(t));paint(t,{x0:O.x0,x1:O.x1,y0:O.y-O.h/2,y1:O.y+O.h/2,s:O.seed??41,k,img:u,col:'#7c8494'});if(k<1)roller(lerp(O.x0,O.x1,k),O.y,O.h+14,0,COL.white,k*900)}),t=>[sr.url&&sr.url(t)])};
// слова закрашивают друг друга на одном месте: BO.over(b,[[t,'1-qátelik','yellow'],[t,'Rejesiz','blue',{…}]],{y})
BO.over=(b,L,o={})=>L.forEach(([a,s,col,p={}],i)=>{const nx=L[i+1];BO.title(a,nx?nx[0]+.75:b,s,{...o,col,wipe:nx?0:1,...p})});
// красная черта по титру
BO.strike=(a,b,y=270,o={})=>{const O={x0:70,x1:1010,w:40,tilt:36,z:'wall',...o};BO.cue(a-.02,'whoosh',.26,{d:.22,lo:500,hi:5200});BO.on(O.z,a,b,t=>{X.save();X.globalAlpha=1-pr(t,b-.2,.2);brushLine(O.x0,y+O.tilt/2,O.x1,y-O.tilt/2,O.w,out(pr(t,a,.2)),RD,O.seed??4);X.restore()})};
// столбик рядом с головой: BO.side(b,[[t,'1×','yellow'],[t,'2×','blue','qárejet']]); right:false ставит слева
BO.side=(b,L,o={})=>{const O={x0:738,x1:1058,y0:70,y1:812,size:268,...o};if(O.left){const w=O.x1-O.x0;O.x0=22;O.x1=22+w}const cx=(O.x0+O.x1)/2;L.forEach(([a,s,col,sub],i)=>{const nx=L[i+1],c=COL[col],e=nx?nx[0]+.6:b;BO.cue(a,'roll',.32,{d:.44});
 BO.on('wall',a,e,t=>{const k=io(pr(t,a,.42)),q=nx?0:pr(t,b-.26,.26),y1=O.y1+i*14,X0=O.x0-i*6,X1=O.x1+i*6;X.save();if(q>0){X.beginPath();X.rect(0,lerp(-10,1000,io(q)),W,H);X.clip()}paint(t,{x0:X0,x1:X1,y0:O.y0,y1,v:1,s:21+i*6,k,col:c,bg:BO.wallNow,drip:nx?null:[[cx-105,130,a+.4],[cx+105,90,a+.45],[cx+52,180,a+.4]]});
  X.save();X.beginPath();X.rect(X0-40,0,X1-X0+80,lerp(O.y0,y1,k)-30);X.clip();X.fillStyle=INK(c);X.textAlign='center';font(X,900,O.size,-14);let w=X.measureText(s).width,z=Math.min(1,(X1-X0-24)/w);font(X,900,O.size*z,-14*z);X.fillText(s,cx,400);if(sub){font(X,800,66,-2);w=X.measureText(sub).width;if(w>X1-X0-24)font(X,800,66*(X1-X0-24)/w,-2);X.fillStyle=c==BL?YE:INK(c);X.fillText(sub,cx,496)}X.restore();
  if(k<1)roller(cx,lerp(O.y0,y1,k),X1-X0+8,Math.PI/2,c,k*900);X.restore()})})};
/* карточка-образец с живым видео. slot: 'l' | 'r' | 'c'. o: speed, gray:t (посерело), mark:[[t,'?','yellow'],[t,'?','red']], cross:t (крест), line:t (одна черта) */
const SLOT={l:[120,410,-.022],r:[552,410,.022],c:[330,420,-.015],w:[120,840,0]};
BO.card=(a,b,name,clip,o={})=>{const O={slot:'c',y:1286,speed:.8,...o},[x,w,rot]=SLOT[O.slot],sr=src(clip,a,O.speed),hh=O.h||340;BO.cue(a+.04,'pop',.24,{f:390});(O.mark||[]).forEach(([t,k])=>BO.cue(t,'pop',k=='x'||k=='≠'?.27:.18,{f:k=='x'||k=='≠'?210:640}));if(O.gray)BO.cue(O.gray,'pop',.3,{f:200,d:.2});for(const t of [O.cross,O.cross&&O.cross+.14,O.line])if(t)BO.cue(t-.02,'whoosh',.26,{d:.22,lo:500,hi:5200});
 BO.on('front',a,b,t=>{const q=pr(t,b-.2,.2);X.save();X.globalAlpha=1-q;X.translate(0,inn(q)*200);const g=O.gray?pr(t,O.gray,.2):0;if(g)X.filter=`grayscale(${g}) brightness(${1-.25*g})`;swatch(x,O.y,w,hh,name,(x1,y1,w1,h1)=>sr(x1,y1,w1,h1,t,1.02+.07*pr(t,a,3)),pr(t,a,.42),rot);X.filter='none';
  if(O.line)brushLine(x+20,O.y+44,x+w-20,O.y+hh-46,34,out(pr(t,O.line,.18)),RD,5);if(O.cross){brushLine(x+20,O.y+34,x+w-20,O.y+hh-106,36,out(pr(t,O.cross,.16)),RD,5);brushLine(x+20,O.y+hh-106,x+w-20,O.y+34,36,out(pr(t,O.cross+.14,.16)),RD,12)}
  const M=(O.mark||[]).filter(m=>t>=m[0]);if(M.length){const [mt,mk,mc]=M.at(-1),n=M.length>1;badge(x+w-22,O.y+14,48*(n?1+.3*Math.sin(pr(t,mt,.2)*Math.PI):1),n?1:pr(t,mt,.26),mk,COL[mc]||(mk=='?'?YE:mk=='v'?BL:RD))}X.restore()},t=>[sr.url&&sr.url(t)])};
// «равно» → «не равно» между левой и правой карточкой
BO.equal=(a,b,neAt)=>{BO.cue(a,'pop',.2,{f:620});if(neAt){BO.cue(neAt,'pop',.28,{f:210})}BO.on('front',a,b,t=>{const n=neAt?pr(t,neAt,.2):0;X.save();X.globalAlpha=1-pr(t,b-.2,.2);badge(540,1424,66*(1+.35*Math.sin(n*Math.PI)),pr(t,a,.26),n>0?'≠':'=',n>0?RD:YE);X.restore()})};
// плохая краска: трескается, потом осыпается за dur. wide:[t,'новая подпись'] растягивает карточку на всю ширину
BO.peel=(a,b,name,o={})=>{const O={slot:'w',crack:a+.6,fall:a+1.2,dur:1,y:1286,...o},[x0,w0,r0]=SLOT[O.slot],h0=O.h||(O.slot=='w'?300:330);BO.cue(a+.04,'pop',.24,{f:380});if(O.wide)BO.cue(O.wide[0],'whoosh',.18,{d:.3,lo:300,hi:2600});BO.cue(O.crack,'grains',.34,{d:.18,n:26});BO.cue(O.fall,'grains',.32,{d:O.dur+.05,n:90});
 BO.on('front',a,b,t=>{const q=pr(t,b-.2,.2),m=O.wide?io(pr(t,O.wide[0],.42)):0;X.save();X.globalAlpha=1-q;X.translate(0,inn(q)*160);swatch(lerp(x0,120,m),O.y,lerp(w0,840,m),lerp(h0,300,m),m>.5?O.wide[1]:name,(x1,y1,w1,h1)=>peelOff(x1,y1,w1,h1,.16*pr(t,O.crack,.3)+.68*pr(t,O.fall,O.dur)),pr(t,a,.42),lerp(r0,0,m));X.restore()})};
// список-чеклист: BO.checks(a,b,[[t,t_галочки,'Sapası'],…]) до 3 строк
BO.checks=(a,b,R)=>{BO.cue(a+.04,'pop',.24,{f:390});R.forEach(([t,v])=>{BO.cue(t,'roll',.22,{d:.45});BO.cue(v,'pop',.2,{f:760})});const h=46+R.length*142;BO.on('front',a,b,t=>panel(120,1280,840,h,pr(t,a,.4),()=>R.forEach(([t0,v,s],i)=>{const y=34+i*142,c=[BL,YE,RD][i%3],k=pr(t,t0,.45);if(k<=0)return;X.fillStyle=c;strokePath(X,34,806,y,y+124,61+i*2,io(k));X.fill();X.save();X.beginPath();X.rect(34,y-20,772*io(k)-20,164);X.clip();X.fillStyle=INK(c);font(X,900,62,-2);X.textAlign='left';const w=X.measureText(s).width;if(w>600)font(X,900,62*600/w,-2);X.fillText(s,74,y+84);X.restore();badge(740,y+62,40,pr(t,v,.24),'v',c==BL?YE:BL)}),pr(t,b-.2,.2)))};
// стена и количество краски: ровно → over (лишнее вылезает) → under (не хватает)
BO.wall=(a,b,o={})=>{const O={fill:a+.15,label:'? m',...o};BO.cue(a+.04,'pop',.24,{f:390});BO.cue(O.fill,'roll',.3,{d:.72});if(O.over){BO.cue(O.over,'whoosh',.24,{d:.3,lo:300,hi:2600});BO.cue(O.over+.07,'pop',.24,{f:230,d:.2})}if(O.under){BO.cue(O.under,'roll',.2,{d:.42});BO.cue(O.under+.31,'pop',.26,{f:220,d:.2})}
 BO.on('front',a,b,t=>{panel(110,1290,860,320,pr(t,a,.42),(w,h)=>{const x=24,y=62,ww=w-48,hh=h-86;concrete(x,y,ww,hh);X.strokeStyle=DK;X.lineWidth=5;X.beginPath();X.moveTo(x+4,34);X.lineTo(x+ww-4,34);X.moveTo(x+4,20);X.lineTo(x+4,48);X.moveTo(x+ww-4,20);X.lineTo(x+ww-4,48);X.stroke();font(X,900,44);X.textAlign='center';const lw=X.measureText(O.label).width+40;X.fillStyle='#fff';X.fillRect(w/2-lw/2,14,lw,40);X.fillStyle=DK;X.fillText(O.label,w/2,49);
  const f1=io(pr(t,O.fill,.7)),ov=O.over?io(pr(t,O.over,.35)):0,bk=O.under?io(pr(t,O.under,.42)):0,k=lerp(f1,.52,bk),xe=x+ww*k;X.save();X.beginPath();X.rect(x,y,ww+(ov>0?300:0),hh);X.clip();X.fillStyle=BL;strokePath(X,x-40,x+ww*Math.max(.02,k),y-14,y+hh+14,bk>0?53:51,bk>0?1:Math.min(k,.999));X.fill();X.restore();
  if(ov>0&&bk<1){X.save();X.globalAlpha*=1-bk;X.fillStyle=RD;X.shadowColor='rgba(0,0,0,.35)';X.shadowBlur=14;strokePath(X,x+ww-24,x+ww+118,y+6,y+hh+10,57,ov);X.fill();for(const [dx,l,d]of[[30,90,.1],[72,150,.2],[104,60,.25]]){const q=out(pr(t,O.over+.12+d,.8))*l;rr(X,x+ww+dx-24,y+hh-10,12,q+16,6);X.fill();X.beginPath();X.arc(x+ww+dx-18,y+hh+q,9,0,7);X.fill()}X.restore()}
  if(bk>0){const m=pr(t,O.under+.29,.3);X.save();X.globalAlpha*=m;X.setLineDash([16,12]);X.strokeStyle=RD;X.lineWidth=7;X.strokeRect(xe+34,y+12,x+ww-xe-46,hh-24);X.restore();badge((xe+34+x+ww-12)/2,y+hh/2,52,m,'x',RD)}},pr(t,b-.2,.2));
  const f1=io(pr(t,O.fill,.7));if(f1>0&&f1<1)roller(134+812*f1,1469,250,0,BL,f1*900)})};
// вёдра с краской: BO.buckets(a,b,['Reje','Sapa','Ólshem'] | 3, {hop:[t,…], step})
BO.buckets=(a,b,names,o={})=>{const N=Array.isArray(names)?names:Array(names).fill(''),O={step:.13,hop:[],y:1468,...o},n=N.length,xs=n==1?[540]:n==2?[390,690]:n==3?[250,540,830]:N.map((_,i)=>lerp(170,910,i/(n-1)));N.forEach((_,i)=>BO.cue(a+i*O.step+.08,'pop',.27,{f:300+80*(i%3),d:.16}));O.hop.forEach((t,i)=>BO.cue(t,'pop',.2,{f:420+110*(i%3)}));
 BO.on('front',a,b,t=>{const q=pr(t,b-.24,.24);X.save();X.translate(0,inn(q)*640);N.forEach((s,i)=>bucket(xs[i],O.y,[BL,YE,RD][i%3],i+1,pr(t,a+i*O.step,.36),s,O.hop[i]?Math.sin(pr(t,O.hop[i],.34)*Math.PI):0));X.restore()})};
// видео на весь экран: три прохода валиком. o: word, at (титр по центру), speed
BO.full=(a,b,clip,o={})=>{const sr=src(clip,a,o.speed||1);for(let j=0;j<3;j++)BO.cue(a+j*.13,'roll',.26,{d:.36});
 BO.on('full',a,b,t=>{const u=sr.url&&BO.im(sr.url(t)),z=1+.05*pr(t,a,2.4);for(let j=0;j<3;j++){const p=io(pr(t,a+j*.13,.3));if(p<=0)continue;const x0=-40+j*360;paint(t,{x0,x1:x0+420,y0:-60,y1:1990,v:1,s:31+j*7,k:p,img:u,col:'#7c8494',ir:[-20,-20,W+40,H+40],z});if(p<1)roller(x0+200,lerp(-60,1990,p),420,Math.PI/2,j%2?YE:BL,p*1400)}
  const q=pr(t,a+.5,.1);if(q>0){X.save();X.globalAlpha=q;sr(-20,-20,W+40,H+40,t,z);X.restore()}},t=>[sr.url&&sr.url(t)]);
 if(o.word){BO.title(o.at||a+.46,b,o.word,{y:850,d:.42,front:1,...o.title});BO.L.at(-1).z='full'}};
// переход между частями: лента логотипа. t: миг, когда экран закрыт целиком, склейку в видео ставь сюда
BO.swoosh=t=>{BO.cue(t-.36,'whoosh',.34,{d:.72});BO.on('top',t-.34,t+.38,u=>ribbon(u,t-.33,.7,2.35))};
// субтитры на груди: [[t,'слово слово',1 ключевое],…,[t,'']]
BO.captions=L=>{BO.CAP.push(...L);BO.CAP.sort((a,b)=>a[0]-b[0])};
function caption(t){let i=-1;const C=BO.CAP;while(C[i+1]&&C[i+1][0]<=t)i++;if(i<0||!C[i][1])return;const [a,s,hi]=C[i],b=C[i+1]?C[i+1][0]:BO.dur,p=pr(t,a,.16),q=pr(t,b-.07,.07);X.save();X.globalAlpha=out(p)*(1-q);X.translate(540,1218+(1-back(p))*34);X.scale(lerp(.9,1,back(p)),lerp(.9,1,back(p)));let z=hi?72:62;font(X,800,z,-1.5);X.textAlign='center';let w=X.measureText(s).width;if(w>900){z*=900/w;w=900;font(X,800,z,-1.5)}
  if(hi){X.save();X.rotate(-.018);X.fillStyle=BL;strokePath(X,-w/2-44,w/2+44,-66,24,i+40,out(pr(t,a,.24)));X.fill();X.restore()}else{X.shadowColor='rgba(0,0,0,.75)';X.shadowBlur=20;X.shadowOffsetY=3}X.fillStyle='#fff';X.fillText(s,0,0);X.restore()}
// концовка: карточка аккаунта, кнопку красит валик. avatar: файл в web/ (квадратное фото), около 3,3 с
BO.profile=(a,o)=>{const O={btn:'Jazılıw',done:'Jazıldıńız',name:'',click:a+1.72,...o},P=O.click;BO.cue(a-.16,'whoosh',.2,{d:.3,lo:300,hi:2600});BO.cue(a+.04,'pop',.27,{f:360,d:.16});BO.cue(a+.62,'roll',.3,{d:.48});BO.cue(P+.06,'pop',.3,{f:1100,d:.06});BO.cue(P+.1,'roll',.32,{d:.44});BO.cue(P+.5,'pop',.2,{f:760});
 BO.on('front',a,BO.dur+9,t=>{const w=900,h=404,k=pr(t,a,.44),z=back(k,1.2),push=Math.sin(pr(t,P,.22)*Math.PI);X.save();X.globalAlpha=cl(k*3);X.translate(540,1206+h/2+(1-z)*300);X.rotate((1-z)*.06);X.translate(-w/2,-h/2);X.shadowColor='rgba(0,0,0,.5)';X.shadowBlur=44;X.shadowOffsetY=18;X.fillStyle='#fff';rr(X,0,0,w,h,30);X.fill();X.shadowColor='transparent';
  const ax=146,ay=134,r=100,c=BO.im(O.avatar);X.lineCap='round';[[BL,0,2.35],[YE,2.35,1.95],[RD,4.3,1.98]].forEach(([col,s0,l],i)=>{const q=out(pr(t,a+.26+i*.12,.34));if(q<=0)return;X.strokeStyle=col;X.lineWidth=15;X.beginPath();X.arc(ax,ay,r+13,-2.2+s0,-2.2+s0+l*q);X.stroke()});X.lineCap='butt';
  X.save();X.beginPath();X.arc(ax,ay,r,0,7);X.clip();c?cover(X,c,ax-r-3,ay-r-3,2*r+6,2*r+6):ph(ax-r,ay-r,2*r,2*r);X.restore();
  const row=(s,wt,sz,ls,x,y,q,al)=>{if(!s)return;font(X,wt,sz,ls);const m=X.measureText(s).width;if(m>576)font(X,wt,sz*576/m,ls*576/m);X.globalAlpha=q*al;X.fillText(s,x+(1-q)*40,y)};X.save();X.textAlign='left';X.fillStyle=DK;row(O.nick,900,64,-2,290,O.name?122:156,out(pr(t,a+.3,.3)),1);row(O.name,700,40,-.6,290,180,out(pr(t,a+.4,.3)),.72);X.restore();
  const x0=40,x1=w-40,y0=268,y1=372,m=(y0+y1)/2,p1=io(pr(t,a+.62,.44)),p2=io(pr(t,P+.1,.4)),lab=(s,col,e,dx=0)=>{X.save();X.beginPath();X.rect(0,y0-20,e,y1-y0+40);X.clip();X.fillStyle=col;font(X,900,58,-1);X.textAlign='center';X.fillText(s,w/2+dx,m+20);X.restore()};
  X.save();X.translate(w/2,m);X.scale(1-.045*push,1-.045*push);X.translate(-w/2,-m);if(p1>0){X.fillStyle=YE;strokePath(X,x0,x1,y0,y1,71,p1);X.fill();lab(O.btn,DK,lerp(x0,x1,p1)-(p1<1?30:0))}
  if(p2>0){X.fillStyle=BL;strokePath(X,x0-6,x1+6,y0-6,y1+6,75,p2);X.fill();const e=lerp(x0,x1,p2)-(p2<1?30:-20);lab(O.done,'#fff',e,-34);font(X,900,58,-1);const vx=w/2-34+X.measureText(O.done).width/2+48;X.save();X.beginPath();X.rect(0,y0-20,e,y1-y0+40);X.clip();X.strokeStyle=YE;X.lineWidth=11;X.lineCap=X.lineJoin='round';X.beginPath();X.moveTo(vx-20,m);X.lineTo(vx-4,m+17);X.lineTo(vx+26,m-20);X.stroke();X.restore()}X.restore();
  if(p1>0&&p1<1)roller(lerp(x0,x1,p1),m,y1-y0+30,0,YE,p1*900);if(p2>0&&p2<1)roller(lerp(x0,x1,p2),m,y1-y0+36,0,BL,p2*900);
  const c1=io(pr(t,P-.5,.46)),c2=pr(t,P+.28,.2);if(c1>0&&c2<1){X.save();X.globalAlpha=cl(c1*4)*(1-c2);X.translate(lerp(840,560,c1),lerp(520,m+8,c1));const s=1.5-.22*push;X.scale(s,s);X.shadowColor='rgba(0,0,0,.45)';X.shadowBlur=14;X.shadowOffsetY=6;X.fillStyle='#fff';X.strokeStyle=DK;X.lineWidth=5;X.lineJoin='round';X.beginPath();[[0,0],[0,62],[15,48],[26,74],[39,68],[28,43],[48,43]].forEach((v,i)=>i?X.lineTo(...v):X.moveTo(...v));X.closePath();X.fill();X.shadowColor='transparent';X.stroke();X.restore()}X.restore()},()=>[O.avatar])};

/* ---------- кадр ---------- */
function camAt(t){const K=BO.ck;let i=0;while(K[i+1]&&K[i+1][0]<=t)i++;const [a,z,x=540,y=760]=K[i],n=K[i+1];if(!n)return[z,x,y];const q=pr(t,a,Math.max(1e-3,n[0]-a));return[lerp(z,n[1],q),lerp(x,n[2]??540,q),lerp(y,n[3]??760,q)]}
const view=(t,f)=>{const [z,x,y]=camAt(t);X.save();X.translate(x,y);X.scale(z,z);X.translate(-x,-y);f();X.restore()};
const gr=(g,t)=>typeof g=='function'?g(t):g;
function demoWall(){X.fillStyle='#4a4f55';X.fillRect(0,0,W,H);for(let i=0;i<15;i++){X.fillStyle='rgba(0,0,0,.45)';X.fillRect(20+i*76,0,14,H)}}
function demoMan(){X.fillStyle='#c9ccd4';X.beginPath();X.ellipse(540,1700,560,640,0,Math.PI,0);X.lineTo(1100,H);X.lineTo(-20,H);X.fill();X.fillStyle='#9aa0ac';X.fillRect(455,900,170,220);X.beginPath();X.ellipse(540,720,215,285,0,0,7);X.fill()}
const wn=cv();
async function need(t){const u=[];if(BO.n){const k=String(BO.frame(t)).padStart(4,'0');u.push(`f/b${k}.jpg`,`f/p${k}.webp`)}for(const l of BO.L)if(l.need&&t>=l.a-.01&&t<l.b)u.push(...l.need(t).filter(Boolean));await Promise.all(u.map(x=>BO.load(x)));for(const x in BO.IM)if(!u.includes(x))delete BO.IM[x]}
function render(t){const k=String(BO.frame(t)).padStart(4,'0'),bg=BO.n&&BO.im(`f/b${k}.jpg`),p=BO.n&&BO.im(`f/p${k}.webp`),run=z=>{for(const l of BO.L)if(l.z==z&&t>=l.a&&t<l.b)l.draw(t)};X.setTransform(1,0,0,1,0,0);X.globalAlpha=1;X.filter='none';X.globalCompositeOperation='source-over';
  X.filter=gr(BO.grade.wall,t);view(t,()=>bg?X.drawImage(bg,0,0,W,H):demoWall());X.filter='none';wn.drawImage(X.canvas,0,0);BO.wallNow=wn.canvas;run('wall');
  X.filter=gr(BO.grade.man,t);view(t,()=>p?X.drawImage(p,0,0,W,H):BO.n?0:demoMan());X.filter='none';
  const g=X.createLinearGradient(0,1100,0,H);g.addColorStop(0,'rgba(6,10,30,0)');g.addColorStop(1,'rgba(6,10,34,.62)');X.fillStyle=g;X.fillRect(0,1100,W,H-1100);
  run('front');run('full');caption(t);run('top')}
