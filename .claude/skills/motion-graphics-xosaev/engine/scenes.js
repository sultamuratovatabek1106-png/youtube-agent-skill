/* ДЕМО стиля «Ахмед Хосаев» + моушн-графика, 15 секунд, без съёмки. Замените своими сценами. */
XO.config({dur:15,fps:30});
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
XO.profile(12.7,{nick:'@nick',name:'Atı Familiyası'});
MG.leaks([1.8,4.2,6.6,9.3,12.65]);
