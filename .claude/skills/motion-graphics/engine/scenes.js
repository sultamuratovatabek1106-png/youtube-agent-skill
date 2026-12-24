/* ДЕМО: все приёмы за 32 секунды, без съёмки. 0–14 с приёмы mg.js, дальше pro.js. Скопируйте проект (scripts/new.sh) и замените этот файл. */
MG.config({dur:32,fps:30});
document.getElementById('bgc').style.background='radial-gradient(90% 60% at 50% 40%,#3a3834,#0d0c0b)';
MG.cam([[0,1],[1.6,1.05],[5.6,1],[7.2,1.06]]);
const USER='<svg viewBox="0 0 48 48"><circle cx=24 cy=16 r=9 fill="currentColor"/><path d="M6 44c0-11 8-16 18-16s18 5 18 16z" fill="currentColor"/></svg>';
const PLAY='<svg viewBox="0 0 48 48"><path d="M15 8 40 24 15 40z" fill="currentColor"/></svg>';
MG.title(.1,1.7,'MOTION',{at:.2});
MG.captions([[1.65,[[.25,'bir'],[.6,'eki',1],[.95,'úsh']]],[3.3,[[1.8,'karta'],[2.2,'arqada',1]]],[7.0,[[5.75,'sóz'],[6.1,'basıladı',1]]],[10.8,[[9.4,'tayın',1]],{y:1512,size:90}]]);
MG.card(1.6,3.4,null,{fill:'linear-gradient(135deg,#5b6b78,#c9b48c)',dim:2.1});
MG.title(2.05,3.4,'100+',{fx:'hot',hi:1,at:2.1});MG.negative(2.1333);MG.dots(2.12);
MG.panel([[0,540,1345,860,250,70],[2.4,540,1345,640,190,95],[5.6,540,1375,820,130,65]],[[.7,3.35],[5.7,7.15]]);
MG.inPanel(.75,2.4,860,250,`<div style="display:flex;gap:26px;height:250px;align-items:center;justify-content:center">${[0,1,2,3,4].map(()=>`<div class="icon q" style="width:124px;height:124px;border-radius:50%;padding:24px">${USER}</div>`).join('')}</div>`,(t,e)=>e.querySelectorAll('.q').forEach((q,i)=>S(q,{y:(1-sp(t-.85-i*.085,15,.48))*-150,s:mix(.3,1,sp(t-.85-i*.085,15,.48)),o:r(t,.85+i*.085,.9+i*.085)})));
MG.inPanel(2.45,3.3,640,190,'<div style="text-align:center;font-size:92px;font-weight:800;line-height:190px">+48 %</div>');
MG.inPanel(5.8,7.1,820,130,'<div style="position:absolute;left:30px;top:40px;width:760px;height:50px;border-radius:25px;background:rgba(255,255,255,.16)"></div><div class=b style="position:absolute;left:30px;top:40px;height:50px;border-radius:25px;background:linear-gradient(90deg,var(--hi3),var(--hi1));box-shadow:0 0 34px var(--hi2)"></div>',(t,e)=>e.querySelector('.b').style.width=mix(50,760,es(r(t,5.95,6.9)))+'px');
MG.wheel(3.3,5.6,t=>2016+6*es(r(t,3.35,3.95))+sp(t-4.4,16,.6)+sp(t-4.9,16,.6),{});
MG.title(5.55,7.2,'NEW NAME',{fx:'type',at:5.65});
MG.title(7.2,8.4,'BIG IDEA',{fx:'plaque',at:7.26,late:[4,7.6]});
MG.title(7.75,8.4,'WOW',{fx:'bounce',at:7.8,y:1400,hi:1,on:'top'});
let F;MG.scene(8.35,11.1,'',t=>F(t),{out:0});F=MG.folder(MG.L.at(-1).e,8.45,9.3,PLAY);
MG.title(8.45,11.1,'START',{at:8.6,on:MG.L.at(-1).e,y:320});
MG.cursor([[9.75,10.3,10.9,540,1000]]);
MG.fan(11,14,['linear-gradient(160deg,#d9dde2,#6b7480)','linear-gradient(160deg,#f2a65a,#7a2e1d)','linear-gradient(160deg,#3a3f4a,#0e1014)'],{fan:11.8,out:12.7});
/* ---- pro.js ---- */
// вместо вырезанных людей: силуэты. В ролике сюда идут png/webp с прозрачным фоном из web/f
const MAN=(c,d,h='#caa58a')=>`<svg viewBox="0 0 400 500" preserveAspectRatio="xMidYMax meet"><defs><linearGradient id="m${c.slice(1)}" x1=0 y1=0 x2=1 y2=1><stop offset=0 stop-color="${c}"/><stop offset=1 stop-color="${d}"/></linearGradient></defs><path d="M158 250h84v84q-42 44-84 0z" fill="${h}" style="filter:brightness(.8)"/><path d="M20 500C20 372 92 330 156 318q44 46 88 0c64 12 136 54 136 182z" fill="url(#m${c.slice(1)})"/><ellipse cx=200 cy=182 rx=82 ry=104 fill="${h}"/><path d="M112 176C104 84 150 50 206 52c62 2 92 46 82 124-10-40-30-58-60-62-46 8-92 4-116 62z" fill="#1c1714"/></svg>`;
{const e=MG.scene(13.9,19.6,'<div class=f style="background:radial-gradient(70% 45% at 20% 12%,#cfe6ff,transparent),radial-gradient(70% 45% at 90% 80%,#d9e9ff,transparent),#f6f9fd"></div>',null,{y:500,out:0});
MG.notify(14.1,15.5,{on:e,y:520,title:'Motion Graphics',text:'jańa xabar',icon:`<div class="icon f" style="padding:26px">${PLAY}</div>`});
MG.tabs(15.4,17.2,['Oqıw','Test','Nátiyje'],[[15.4,0],[16,1],[16.6,2]],{on:e,y:620});
const T=(s,c='#fff',z=64)=>`<div style="width:100%;height:100%;display:flex;align-items:center;justify-content:center;color:${c};font-size:${z}px;font-weight:800">${s}</div>`;
MG.morph(15.5,17.72,[[15.5,540,1080,460,150,75,'#1688ff',T('Baslaw')],[16.5,540,1080,760,300,60,'#101828',T('98 %','#fff',150)],[17.3,190,1420,52,52,26,'#1688ff']],{on:e,press:[16.4]});
MG.graph(17.6,19.6,[[190,1420],[360,1340],[520,1370],[700,1110],[890,860]],{on:e,flag:'260K+',labels:[[190,1530,'avg'],[430,1530,'sen'],[660,1530,'okt'],[890,1530,'noy']]});}
MG.poster(19.1,22,{hero:MAN('#7b2a1c','#2a0f0b'),back:'WOW',small:'bir ideya',big:'JAŃA',hand:'ómirdi ózgertedi',tag:'MOTION 2026'});
MG.depth(21.68,28.1,[[21.8,MAN('#6a3fa0','#1d1033'),'BIRINSHI'],[24,MAN('#1f7a6d','#08231f','#d9b396'),'EKINSHI'],[26,MAN('#d29a1e','#4a2f05','#b98a6c'),'ÚSHINSHI']]);
MG.quote(27.9,32,{img:MAN('#8a8a8a','#2c2c2c','#c9c9c9'),name:'Atı\nFamiliyası',lines:['Eń úlken qátelik:',['baslamay qalıw',1]],at:29.1});
MG.leaks([1.7,3.4,5.65,8.4,11.05]);
