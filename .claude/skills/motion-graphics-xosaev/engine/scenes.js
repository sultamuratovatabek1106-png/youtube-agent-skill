/* ДЕМО стиля «Ахмед Хосаев» + моушн-графика, 24 секунды, без съёмки. Замените своими сценами. */
XO.config({dur:24,fps:30});
document.getElementById('bgc').style.background='radial-gradient(90% 60% at 50% 40%,#4a463f,#12100e)';
{const x=$('cut').getContext('2d');x.fillStyle='#23262c';x.beginPath();x.ellipse(540,640,165,215,0,0,7);x.fill();x.fillRect(470,800,140,160);x.beginPath();x.roundRect(170,910,740,1100,210);x.fill()} // вместо человека
MG.cam([[0,1],[1.8,1.04],[4.2,1],[6.6,1.05],[9.4,1],[11,1.05]]);
XO.captions([[1.7,[[.3,'eń'],[.6,'úlken']]],[4,[[2,'tez'],[2.6,'kóp'],[3.1,'boldı',1]]],[6.4,[[4.4,'juwap'],[5.4,'qáte',1]]],[9.1,[[6.9,'eki'],[7.4,'tárep',1]]],[10.9,[[9.6,'nátiyje',1]]],[12.4,[[11.3,'anıq',1]]]]);
XO.plaque(.05,1.8,'QÁTELIK',{at:.15});XO.sides(.7,1.75,'birinshi','eń úlken');
XO.stack([[1.8,null,'linear-gradient(135deg,#5b6b78,#c9b48c)'],[2.2,null,'linear-gradient(135deg,#7b4b3a,#e0b070)'],[2.6,null,'linear-gradient(135deg,#31506b,#9fc0d0)']],4.1,{word:'TEZ',wordAt:2.75,cross:3.3});
XO.word(4.2,6.5,'JUWAP',{at:4.35});XO.task(4.4,6.5,{q:'2 + 2 × 2 =',bad:'8',good:'6',tBad:4.9,tCross:5.3,tGood:5.8});
XO.pair(6.6,9.2,null,null,{atR:7.3,fill:'linear-gradient(160deg,#8b7355,#2b2520)'});
XO.count(9.3,10.95,95,{suf:'%',line:.95});
XO.plaque(11,12.6,'ANÍQ',{at:11.1});XO.flash(11.7);
// вместо вырезанных людей силуэты; в ролике сюда идут png/webp с прозрачным фоном из web/f
const MAN=(c,h='#b98f74')=>`<svg viewBox="0 0 400 500" preserveAspectRatio="xMidYMax meet"><path d="M158 250h84v84q-42 44-84 0z" fill="${h}" style="filter:brightness(.8)"/><path d="M20 500C20 372 92 330 156 318q44 46 88 0c64 12 136 54 136 182z" fill="${c}"/><ellipse cx=200 cy=182 rx=82 ry=104 fill="${h}"/><path d="M112 176C104 84 150 50 206 52c62 2 92 46 82 124-10-40-30-58-60-62-46 8-92 4-116 62z" fill="#1c1714"/></svg>`;
XO.poster(12.5,15,{hero:MAN('#1d1f24'),back:'BILIM',small:'eń úlken',big:'QÁDEM',hand:'búginnen baslanadı',tag:'2026'});
XO.people(14.7,18.6,[[14.85,MAN('#34506b'),'OQÍWSHÍ'],[16.1,MAN('#7a2a22','#d3ab8d'),'USTAZ'],[17.3,MAN('#6b5a34','#a87f64'),'ATA-ANA']]);
XO.quote(18.5,21.7,{img:MAN('#333'),name:'Atı\nFamiliyası',lines:['Eń úlken qátelik:',['baslamay qalıw',1]],at:19.4});
XO.profile(21.7,{nick:'@nick',name:'Atı Familiyası'});
MG.leaks([1.8,4.2,6.6,9.3,12.5,21.7]);
