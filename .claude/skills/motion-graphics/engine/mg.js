/* motion-graphics: движок моушн-графики. Всё считается от времени t (сек), поэтому любой кадр
   можно снять отдельно и сколько угодно раз. Никаких CSS-transition и setTimeout. */
const $=i=>document.getElementById(i),cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),r=(t,a,b)=>cl((t-a)/(b-a)),mix=(a,b,x)=>a+(b-a)*x;
// пружина: w — скорость (9 мягко … 19 резко), z — затухание (.45 прыгает … .85 почти без перелёта)
const sp=(t,w=13,z=.66)=>{if(t<=0)return 0;const d=w*Math.sqrt(1-z*z);return 1-Math.exp(-z*w*t)*(Math.cos(d*t)+z*w/d*Math.sin(d*t))};
const eo=x=>x<=0?0:x>=1?1:1-2**(-10*x),ei=x=>x<=0?0:x>=1?1:2**(10*x-10),es=x=>(x=cl(x),x<.5?4*x*x*x:1-(2-2*x)**3/2);
const win=(t,a,b,i=.18,o=.18)=>Math.min(eo(r(t,a,a+i)),1-es(r(t,b-o,b)));
const S=(e,o)=>{if(o.o!==undefined){const v=o.o>.004;e.style.display=v?'':'none';if(!v)return;e.style.opacity=o.o>.996?1:o.o}
 let T=o.center?'translate(-50%,-50%) ':'';if(o.x!==undefined||o.y!==undefined)T=`translate(${o.x||0}px,${o.y||0}px) `+T;if(o.p)T+=`perspective(${o.p}px) `;
 if(o.rx)T+=`rotateX(${o.rx}deg) `;if(o.ry)T+=`rotateY(${o.ry}deg) `;if(o.r)T+=`rotate(${o.r}deg) `;if(o.k)T+=`skewX(${o.k}deg) `;if(o.s!==undefined)T+=`scale(${o.s}) `;if(o.sx!==undefined||o.sy!==undefined)T+=`scale(${o.sx??1},${o.sy??1})`;
 e.style.transform=T;if(o.b!==undefined)e.style.filter=o.b>.3?`blur(${o.b}px)`:'none';if(o.w!==undefined)e.style.width=o.w+'px';if(o.h!==undefined)e.style.height=o.h+'px';if(o.R!==undefined)e.style.borderRadius=o.R+'px';if(o.clip!==undefined)e.style.clipPath=o.clip};
const el=(p,h)=>{const d=document.createElement('div');d.innerHTML=h.trim();const n=d.firstChild;(typeof p=='string'?$(p):p).appendChild(n);return n};
const letters=s=>[...s].map(c=>`<span class=w>${c}</span>`).join('');
const rnd=(a,b)=>{const x=Math.sin(a*127.1+b*311.7)*43758.5453;return x-Math.floor(x)};
const circ=(p,x,y)=>p>=1?'none':`circle(${p*2300}px at ${x}px ${y}px)`;
const MG={dur:5,fps:30,L:[],cues:[],hot:[],foot:null,IM:{},
 // звук: каждый эффект сам кладёт свои звуки в MG.cues, scripts/sfx.py их синтезирует
 cue(t,k,g=1,o={}){this.cues.push({t:+t.toFixed(3),k,g,...o})},
 // где движение быстрое, там больше подкадров для размытия
 heat(t,d,n){this.hot.push([t,t+d,n])},sub(t){let n=3;for(const [a,b,k] of this.hot)if(t>=a-.02&&t<b)n=Math.max(n,k);return n},
 on(a,b,e,fn){this.L.push({a,b,e,fn})},
 config(o){Object.assign(this,o);if(o.vars)for(const k in o.vars)document.documentElement.style.setProperty('--'+k,o.vars[k])},
 async boot(){for(const n of(this.preload||[]))await this.img(n);for(const n of(this.preloadCss||[])){const i=new Image();i.src='f/'+n;await i.decode();(this.keepCss??=[]).push(i)}this.ready=true},
 async img(n){if(!this.IM[n])this.IM[n]=await createImageBitmap(await(await fetch('f/'+n)).blob());return this.IM[n]},
 draw(c,n){const i=this.IM[n];if(!i)return;const x=c.getContext('2d'),s=Math.max(c.width/i.width,c.height/i.height),w=c.width/s,h=c.height/s;x.imageSmoothingQuality='high';x.clearRect(0,0,c.width,c.height);x.drawImage(i,(i.width-w)/2,(i.height-h)/2,w,h,0,0,c.width,c.height)}};
/* ---------- съёмка: фон-кадр + вырезанный человек поверх «back» (слова и карточки уходят за голову) ---------- */
MG.footage=o=>{MG.foot={from:1,...o}};          // {bg:n=>`b${n}.jpg`, cut:n=>`p${n}.webp`, count, from}
MG.cam=k=>{MG.ck=k};                             // [[t,zoom],…] пружинные наезды
MG.camAt=t=>{const k=MG.ck||[[0,1]];let v=k[0][1];for(let i=1;i<k.length;i++)v+=(k[i][1]-k[i-1][1])*sp(t-k[i][0],10,.8);return v+Math.sin(t*.9)*.004};
/* ---------- крупное слово ----------
 fx: grow — буквы вырастают сверху из размытия; hot — раскалённая цифра из точки; type — печать с кареткой;
     plaque — цветная плашка, потом буквы; bounce — буквы падают волной и прыгают
 at — когда слово звучит; late:[номер буквы, время] — вторая часть слова выходит позже */
MG.title=(a,b,txt,o={})=>{const O={fx:'grow',at:a+.06,y:300,size:292,max:910,on:'back',sg:.034,...o};
 const e=el(O.on,`<div class="c title ${O.hi?'hi':''}"><div style="font-size:${O.size}px;left:${O.x||540}px;top:${O.y}px">${O.fx=='plaque'?'<i class=pq></i>':''}${letters(txt)}${O.fx=='type'?'<i class=ct></i>':''}</div></div>`),n=e.firstChild,L=[...n.querySelectorAll('.w')];
 const T0=j=>O.late&&j>=O.late[0]?O.late[1]+(j-O.late[0])*O.sg:O.at+j*O.sg;if(O.fx=='type')O.sg=o.sg||.085;
 if(O.fx=='hot'){MG.cue(O.at,'riser',.8);MG.cue(O.at,'boom',1);MG.cue(O.at+.04,'shimmer',.8);MG.heat(O.at,.35,12);if(O.shards!==false)MG.shards(O.at,540,O.y+20,O.sx||360,190,O.color)}
 else if(O.fx=='type')L.forEach((_,j)=>txt[j]!=' '&&MG.cue(T0(j),'key',1,{n:j}));
 else{if(O.fx=='plaque')MG.cue(a,'whoosh',1);L.forEach((_,j)=>txt[j]!=' '&&MG.cue(T0(j),'chirp',.62,{f:1500+60*j,p:j%2?.4:-.4}))}
 MG.heat(O.at,.5,6);if(O.late)MG.heat(O.late[1],.4,6);MG.heat(b-.16,.16,12);let fx=0;
 MG.on(a,b,e,t=>{if(!fx)fx=Math.min(1,O.max/n.offsetWidth);const out=ei(r(t,b-.24,b)),u0=t-O.at;let sx=fx,sy=1,bl=out*14,heat=0,op=1-out;
  if(O.fx=='hot'){const p=sp(u0,15,.58);sx*=mix(.18,1,p);sy=mix(.18,1,p);bl+=(1-cl(p))*22;op*=r(u0,0,.05);heat=1-r(u0,.08,.95)}
  if(O.squeeze){const k=sp(t-O.squeeze,12,.38);sx*=mix(1.12,.66,k);sy*=mix(.94,1.16,k)}
  n.style.transform=`translate(-50%,-50%) translateY(${-out*230}px) scale(${sx},${sy})`;n.style.opacity=op;
  n.style.filter=(bl>.4?`blur(${bl}px) `:'')+(heat>.01?`brightness(${1+heat*.55}) drop-shadow(0 0 ${18+50*heat}px rgba(255,120,30,${heat}))`:'')||'none';
  let li=-1;L.forEach((l,j)=>{const u=t-T0(j);if(u>=0)li=j;if(O.fx=='hot')return;
   if(O.fx=='type'){l.style.opacity=u>=0?1:0;l.style.transform=`scale(${mix(1.16,1,eo(r(u,0,.16)))})`;return}
   if(O.fx=='bounce'){const p=sp(u,15,.42),v=sp(u+.02,15,.42)-sp(u-.02,15,.42),k=cl(v*.9,-.22,.3);l.style.opacity=r(u,0,.06);l.style.transform=`translateY(${(1-p)*-260}px) scale(${1-k*.55},${1+k})`;return}
   const q=O.fx=='plaque'?.16:0,p=sp(u-q,q?16:12.5,.7);l.style.opacity=r(u-q,0,.07);l.style.transformOrigin='50% 12%';l.style.transform=q?`translateX(${(1-p)*70}px)`:`translateY(${(1-p)*-46}px) scale(${mix(.12,1,p)},${mix(.05,1,p)})`;const z=(1-cl(p))*12;l.style.filter=z>.4?`blur(${z}px)`:'none'});
  if(O.fx=='type'){const c=n.querySelector('.ct'),l=L[Math.max(0,li)];c.style.left=(li<0?0:l.offsetLeft+l.offsetWidth+8)+'px';c.style.opacity=t<T0(L.length-1)+.3||(t*2.2%1)<.55?1:0}
  if(O.fx=='plaque')n.querySelector('.pq').style.clipPath=`inset(0 ${100-100*es(r(t,a+.02,a+.26))}% 0 0)`})};
/* ---------- субтитры: слова выходят по одному, строка сама центрируется ---------- [конец,[[t,слово,ключевое?],…],{y,size}] */
MG.captions=rows=>rows.forEach(([b,ws,o={}])=>{const fs=o.size||62,e=el('caps',`<div class="c"><div style="left:540px;top:${o.y||1118}px;font-size:${fs}px;text-shadow:0 3px 16px rgba(0,0,0,.75)">${ws.map(w=>`<span class=w style="margin:0 .13em;${w[2]?'color:var(--key)':''}">${w[1]}</span>`).join('')}</div></div>`),L=[...e.firstChild.children];let W;
 MG.on(ws[0][0]-.02,b,e,t=>{W=W||L.map(l=>l.offsetWidth+fs*.26);const q=ei(r(t,b-.13,b));let x=0;L.forEach((l,i)=>x+=W[i]*(1-es(r(t,ws[i][0]-.1,ws[i][0]+.14)))/2);e.style.transform=`translateX(${x}px)`;
  L.forEach((l,i)=>{const u=t-ws[i][0]+.03,p=sp(u,17,.72);l.style.opacity=r(u,0,.12)*(1-q);l.style.transform=`translateY(${(1-p)*38-q*18}px) scale(${mix(.94,1,p)})`;const z=(1-r(u,0,.16))*9+q*6;l.style.filter=z>.3?`blur(${z}px)`:'none'})})});
/* ---------- фото-карточка за головой ---------- src: картинка f/… или массив кадров */
MG.card=(a,b,src,o={})=>{const O={x:540,y:400,w:980,h:550,r:-1.8,on:'back',...o},F=Array.isArray(src)?src:[src];
 const e=el(O.on,`<div class=a style="width:${O.w}px;height:${O.h}px;border-radius:34px;overflow:hidden;background:${O.fill||'#222'};box-shadow:0 26px 60px rgba(0,0,0,.6)"><canvas width=${O.w} height=${O.h}></canvas><div style="position:absolute;inset:0;background:#0a0908"></div><div style="position:absolute;inset:0;border-radius:34px;box-shadow:inset 0 0 0 6px #e3e5e8"></div></div>`),cv=e.firstChild,dk=e.children[1];
 const at=t=>F[cl(Math.floor((t-a)*MG.fps),0,F.length-1)];MG.cue(a,'whoosh',.8);MG.cue(a+.06,'chirp',1,{f:1700});MG.heat(a,.25,12);MG.heat(a,.5,6);MG.heat(b-.2,.2,12);
 MG.on(a,b,e,t=>{if(src)MG.draw(cv,at(t));const p=sp(t-a,O.side?19:13,.84),q=ei(r(t,b-.28,b)),d=O.side||0;
  S(e,{x:O.x-O.w/2+(d?((1-p)*620+q*700)*d:0),y:O.y-O.h/2+(d?0:(1-p)*330-q*560),r:O.r+(1-p)*(d?d*9:O.r>0?-9:9)+(t-a)*(O.r>0?.25:-.25),s:mix(d?1:.62,1,p),o:r(t,a,a+.1)});dk.style.opacity=.56*(O.dim?es(r(t,O.dim,O.dim+.24)):0)});if(src)MG.L.at(-1).need=t=>[at(t)]};
/* ---------- одна стеклянная панель, которая живёт весь ролик и меняет форму ----------
 keys: [[t,cx,cy,w,h,радиус],…]; show: [[от,до],…]; содержимое — MG.inPanel */
MG.panel=(keys,show)=>{MG.pk=keys;MG.ps=show;keys.slice(1).forEach(k=>MG.heat(k[0],.35,6));show.forEach(([a])=>MG.cue(a,'chirp',.9,{f:1500}))};
MG.pv=(t,i)=>{let v=MG.pk[0][i];for(let n=1;n<MG.pk.length;n++)v+=(MG.pk[n][i]-MG.pk[n-1][i])*sp(t-MG.pk[n][0],14,.72);return v};
MG.pc=[];MG.inPanel=(a,b,w,h,html,fn)=>{const e=el('P',`<div style="position:absolute;left:50%;top:50%;width:${w}px;height:${h}px;margin:${-h/2}px 0 0 ${-w/2}px">${html}</div>`);MG.pc.push({a,b,e,fn});return e};
MG.panelAt=t=>{const P=$('P');let o=0;for(const [a,b] of MG.ps||[])o=Math.max(o,Math.min(r(t,a,a+.12),1-r(t,b-.14,b)));if(o<=.004){P.style.display='none';return}const w=MG.pv(t,3),h=MG.pv(t,4);S(P,{x:MG.pv(t,1)-w/2,y:MG.pv(t,2)-h/2,w,h,R:Math.min(MG.pv(t,5),h/2),o});P.style.setProperty('--a',`${t*75%360}deg`);P.style.backgroundColor='rgba(var(--tint),.42)';
 for(const c of MG.pc){const v=win(t,c.a,c.b,.16,.14),on=t>c.a-.01&&t<c.b;c.e.style.display=on?'':'none';if(on){c.e.style.opacity=v;const z=(1-v)*14;c.e.style.filter=z>.4?`blur(${z}px)`:'none';c.fn&&c.fn(t,c.e)}}};
/* ---------- удары ---------- */
MG.shards=(a,cx,cy,rx,ry,c='#f6b83c',on='back')=>{const e=el(on,'<canvas class=a width=1080 height=1920></canvas>'),s=MG.L.length;MG.cue(a+.03,'glitch',.9);MG.on(a,a+.62,e,t=>{const x=e.getContext('2d'),u=t-a,k=Math.floor(u*20),g=34;x.clearRect(0,0,1080,1920);for(let i=0;i<9;i++){if(rnd(i+s*9,k+3)<.18)continue;const an=(i+rnd(i,s))/9*6.283,q=mix(.7,1.35,eo(u*1.6)),X=cx+Math.cos(an)*rx*q,Y=cy+Math.sin(an)*ry*q;for(let j=0;j<5;j++){x.globalAlpha=(1-u/.62)*mix(.35,1,rnd(i+j,k));x.fillStyle=rnd(j,i+s)>.75?'#fff1d8':c;x.fillRect(Math.round(X/g+(rnd(i*7+j,s)-.5)*3)*g,Math.round(Y/g+(rnd(i*5+j,s+9)-.5)*3)*g,g,g)}}})};
MG.dots=(a,x=540,y=330,c='var(--key)',o=.5,on='back')=>{const e=el(on,`<div class=f style="background-image:radial-gradient(circle,${c} 0 28%,transparent 34%);background-size:24px 24px"></div>`);MG.cue(a,'dots',.9);MG.on(a,a+.85,e,t=>{const u=r(t,a,a+.85),R=eo(u*.8)*1500;e.style.maskImage=`radial-gradient(circle at ${x}px ${y}px,transparent ${Math.max(0,R-420)}px,#000 ${Math.max(1,R-130)}px,transparent ${R}px)`;e.style.opacity=o*(1-u*u)})};
MG.negative=(a,on='back')=>{const f=Math.round(a*MG.fps)/MG.fps,e=el(on,'<div class=f style="-webkit-mask-image:linear-gradient(#000 55%,transparent 72%);backdrop-filter:invert(1) grayscale(1) contrast(1.15)"></div>');MG.on(f-.0002,f+1/MG.fps-.0004,e,()=>{})}; // ровно один кадр; не чаще 2–3 на ролик
MG.leaks=(times,A='255,150,50',B='150,40,255')=>{const L=$('leak');L.innerHTML=[A,B].map(c=>`<div class=a style="width:1500px;height:1500px;background:radial-gradient(closest-side,rgba(${c},.9),rgba(${c},.32) 50%,transparent)"></div>`).join('');MG.lk=t=>{let v=0,u=0,i=0;times.forEach((e,k)=>{const q=(t-e+.16)/.62;if(q>0&&q<1){const w=Math.sin(Math.PI*q)**1.5;if(w>v){v=w;u=q;i=k}}});L.style.display=v>.01?'':'none';if(v<=.01)return;const d=i%2?1:-1;L.style.opacity=v*.72;S(L.children[0],{x:-210+d*mix(-650,650,u),y:-300});S(L.children[1],{x:-210-d*mix(-520,420,u),y:820})}};
/* ---------- полноэкранная сцена: открывается кругом, уходит вверх ---------- */
MG.scene=(a,b,html,fn,o={})=>{const e=el('stages',`<div class="f ${o.cls??'bg'}">${html}</div>`);MG.cue(a-.06,'whoosh',1);if(o.out!==0)MG.cue(b-.28,'whoosh',.9);MG.heat(a,.35,6);MG.heat(b-.3,.3,12);MG.on(a,b,e,t=>{e.style.clipPath=circ(eo(r(t,a,a+.42)),o.x||540,o.y||1300);S(e,{y:o.out===0?0:-1980*es(r(t,b-.24,b))});fn&&fn(t,e)});return e};
/* барабан чисел в стеклянной линзе. v(t) — дробное значение, удобно складывать из sp()/es() */
MG.wheel=(a,b,v,o={})=>{const n=9;MG.scene(a,b,`${Array.from({length:n},()=>`<div class="a far" style="font-family:Title;letter-spacing:0;font-size:210px;color:var(--hi2)"></div>`).join('')}<div class="a g lens" style="width:820px;height:290px;border-radius:145px;overflow:hidden">${[0,1,2].map(()=>`<div class="a near" style="font-family:Title;letter-spacing:0;font-size:250px;color:var(--hi1)"></div>`).join('')}</div>`,(t,e)=>{const V=v(t),c=Math.round(V);e.querySelectorAll('.far').forEach((q,i)=>{const y=c+i-4,d=y-V,k=d*21*Math.PI/180,z=Math.cos(k);q.textContent=y;S(q,{x:540,y:900+Math.sin(k)*690,center:1,sy:z,s:mix(.7,1,z),o:cl(z*1.15-.1)*(Math.abs(d)<.5?.15:.62)})});const l=e.querySelector('.lens');S(l,{x:130,y:755});l.style.setProperty('--a',`${t*160%360}deg`);l.querySelectorAll('.near').forEach((q,i)=>{const y=c+i-1,d=y-V;q.textContent=y;S(q,{x:410,y:141+d*300,center:1,sy:1-Math.min(.5,Math.abs(d)*.4)})})},o);
 let last=Math.round(v(a));for(let t=a;t<b;t+=1/120){const c=Math.round(v(t));if(c!=last){MG.cue(t,'tick',.9);last=c;MG.heat(t-.06,.12,12)}}};
/* папка: контур рисуется, стеклянная крышка открывается, вылетает светящаяся иконка */
MG.folder=(host,a,open,icon,o={})=>{const X=o.x||540,Y=o.y||1190,e=el(host,`<div class=a><div class="a gl" style="width:1100px;height:1100px;margin:-550px;border-radius:50%;background:radial-gradient(closest-side,rgba(250,190,80,.85),rgba(200,120,20,.25) 55%,transparent)"></div><svg class=a style="left:-330px;top:-250px;overflow:visible" width=660 height=500><path d="M40 30H230Q256 30 270 54L292 90H600Q640 90 640 130V440Q640 480 600 480H60Q20 480 20 440V60Q20 30 50 30Z" fill="rgba(214,150,50,.22)" stroke="var(--key)" stroke-width=7 pathLength=1 stroke-linejoin=round /></svg><div class="a icon ic" style="width:320px;height:320px;margin:-160px;padding:52px;box-shadow:0 0 120px rgba(250,190,80,.9),inset 0 4px 6px rgba(255,255,255,.8)">${icon}</div><div class="a g ff" style="left:-330px;top:-60px;width:660px;height:300px;border-radius:44px;transform-origin:50% 100%"></div></div>`),q=s=>e.querySelector(s);
 MG.cue(open,'riser',.7);MG.cue(open,'boom',.8);MG.cue(open+.05,'ripple',1);MG.cue(open+.08,'shimmer',1);MG.heat(open,.4,12);
 return t=>{const A=sp(t-a,11,.62),k=sp(t-open,12,.5),u=sp(t-open-.04,11,.52);S(e,{x:X,y:Y+(1-A)*500,s:mix(.7,1.08,A)});q('path').style.strokeDasharray=`${es(r(t,a,a+.5))} 2`;S(q('.ff'),{sy:mix(1,.78,k),k:mix(0,-9,k),o:r(t,a+.15,a+.4)});S(q('.ic'),{y:mix(70,-235,u),s:mix(.5,1.02,u),r:mix(-14,4,u),o:r(t,open,open+.06)});S(q('.gl'),{y:mix(10,-220,u),s:mix(.45,1.15,u),o:mix(.35,1,cl(u))})}};
/* веер карточек (урок 9): пустая карточка встаёт из глубины, становится фото, раскрывается на три, боковые улетают, средняя растёт.
   src: 3 картинки f/… или CSS-фон; тень берёт цвет у средней карточки. fan — раскрытие, out — разлёт боковых */
MG.fan=(a,b,src,o={})=>{const O={x:540,y:820,w:560,h:740,fan:a+.9,out:a+1.9,on:'stages',...o},pic=s=>/^(linear|radial|conic|#)/.test(s)?s:`url(f/${s}) center/cover`;
 const e=el(O.on,`<div class=f><div class="a sh" style="width:${O.w*1.3}px;height:${O.h*1.25}px;margin:${-O.h*.625}px 0 0 ${-O.w*.65}px;background:${pic(src[1])};filter:blur(90px)"></div>${[0,2,1].map(i=>`<div class="a k" data-i=${i} style="width:${O.w}px;height:${O.h}px;margin:${-O.h/2}px 0 0 ${-O.w/2}px;border-radius:52px;overflow:hidden;background:${pic(src[i])};box-shadow:0 30px 70px rgba(0,0,0,.45),inset 0 0 0 3px rgba(255,255,255,.35)"><div class=f style="background:#e6e7dd"></div></div>`).join('')}</div>`);
 MG.cue(a,'whoosh',1);MG.cue(a+.45,'ripple',.8);MG.cue(O.fan,'whoosh',1);[0,1].forEach(i=>MG.cue(O.fan+.05+i*.06,'chirp',.9,{f:1600+300*i,p:i?.5:-.5}));MG.cue(O.out,'whoosh',1);MG.cue(O.out+.12,'boom',.5);[a,O.fan,O.out].forEach(t=>MG.heat(t,.4,12));MG.heat(b-.3,.3,12);
 MG.on(a,b,e,t=>{const A=sp(t-a,10,.72),f=sp(t-O.fan,12,.6),u=es(r(t,O.out,O.out+.42)),z=ei(r(t,b-.28,b));
  e.querySelectorAll('.k').forEach(c=>{const i=+c.dataset.i,d=i-1;S(c,{p:1500,x:O.x+d*(f*O.w*.52+u*1150),y:O.y+(1-A)*1250-z*1700+(d?-d*f*50-d*u*620:0)+Math.sin(t*1.6+i)*7,rx:(1-A)*-58,r:d*(f*8+u*16)+Math.sin(t*1.1+i)*.7,s:d?mix(.94,.86,f):mix(1,mix(1.04,1.2,u),f),o:d?r(t,O.fan-.05,O.fan):1});c.firstChild.style.opacity=1-es(r(t,a+.42,a+.72))});
  S(e.querySelector('.sh'),{x:O.x,y:O.y+(1-A)*1250-z*1700+40,s:mix(.7,1.1,u),o:.75*es(r(t,O.fan,O.fan+.5))*(1-z)})});
 if(src.some(s=>!/^(linear|radial|conic|#)/.test(s)))MG.preloadCss=(MG.preloadCss||[]).concat(src.filter(s=>!/^(linear|radial|conic|#)/.test(s)))};
/* курсор: влетает по дуге, нажимает (кольцо), улетает. [[появился,нажал,исчез,x,y],…] */
MG.cursor=k=>{const h=el('top',`<div class=a style="width:84px;height:109px"><svg viewBox="0 0 40 52"><path d="M4 2v38l10-9 7 17 8-3-7-17h14z" fill="#fff" stroke="#0b0b0c" stroke-width=3 stroke-linejoin=round /></svg></div>`),c=el('top','<div class=a style="border-radius:50%;border:6px solid #fff"></div>');k.forEach(([a,p,b])=>{MG.cue(p,'key',2.2);MG.cue(p+.04,'ripple',.9)});
 MG.cur=t=>{let on=0,rp=0;for(const [a,p,b,x,y] of k)if(t>a&&t<b){on=1;const q=es(r(t,a,p-.1)),o=t>p+.12?sp(t-p-.12,8,.9):0;S(h,{x:mix(x+260,x,q)+o*70,y:mix(1760,y,q)-Math.sin(q*3.14)*60+o*170,s:1-.2*Math.sin(Math.PI*r(t,p-.07,p+.12)),r:-8*(1-q),o:r(t,a,a+.12)*(1-r(t,b-.14,b))});if(t>p){rp=1;const d=mix(20,230,eo(r(t,p,p+.45)));S(c,{x:x-d/2,y:y-d/2,w:d,h:d,o:(1-r(t,p,p+.4))*.9})}}if(!on)S(h,{o:0});if(!rp)S(c,{o:0})}};
/* ---------- кадр ---------- */
const fkeys=t=>{const F=MG.foot;if(!F)return[];const n=F.from+cl(Math.floor(t*MG.fps+1e-4),0,F.count-1);return[F.bg(n),F.cut&&F.cut(n)]};
let last=[];async function need(t){const k=fkeys(t).filter(Boolean),keep=new Set(MG.preload||[]);for(const l of MG.L)if(l.need&&t>=l.a&&t<l.b)k.push(...l.need(t));await Promise.all(k.map(n=>MG.img(n)));for(const o of last)if(!k.includes(o)&&!keep.has(o)){MG.IM[o]?.close?.();delete MG.IM[o]}last=k}
function render(t){const [b,p]=fkeys(t);if(b)MG.draw($('bgc'),b);if(p)MG.draw($('cut'),p);const c=$('cam');c.style.transformOrigin='540px 760px';c.style.transform=`scale(${MG.camAt(t)})`;
 const dim=Math.max(0,...MG.L.filter(l=>l.e.parentNode.id=='back').map(l=>win(t,l.a,l.b,.3,.3)));$('shade').style.background=`linear-gradient(rgba(10,9,8,${.5*dim}),transparent 62%)`;
 for(const l of MG.L){const on=t>=l.a&&t<l.b;l.e.style.display=on?'':'none';if(on)l.fn(t,l.e)}if(MG.lk)MG.lk(t);MG.panelAt(t);if(MG.cur)MG.cur(t)}
