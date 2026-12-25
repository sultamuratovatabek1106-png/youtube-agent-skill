// node shoot.js ПРОЕКТ still ПАПКА 0.5,1.2   — отдельные кадры для просмотра
// node shoot.js ПРОЕКТ plan                  — cues.json (звуки) и plan.json, показывает ошибки страницы
// node shoot.js ПРОЕКТ part НОМЕР ВСЕГО      — часть кадров в fx/, по 3 подкадра (готовые пропускает, можно продолжать)
const {chromium}=require('playwright'),fs=require('fs'),http=require('http'),path=require('path');
const [,,P,m,...a]=process.argv,W=path.resolve(P,'web'),FX=path.join(P,'fx'),SUB=3;
const MIME={html:'text/html',js:'text/javascript',webp:'image/webp',png:'image/png',ttf:'font/ttf',json:'application/json'};
const ls=d=>{try{return fs.readdirSync(d)}catch{return[]}};
// число кадров съёмки и клипов считается при запуске, вручную ничего писать не надо
const IDX={'/f/index.json':()=>({n:Math.min(...['b','p'].map(k=>ls(W+'/f').filter(f=>RegExp(`^${k}\\d{4}\\.`).test(f)).length))}),'/clips/index.json':()=>Object.fromEntries(ls(W+'/clips').map(d=>[d,{n:ls(`${W}/clips/${d}`).length}]).filter(x=>x[1].n))};
(async()=>{
 const srv=http.createServer((q,r)=>{const u=decodeURIComponent(q.url.split('?')[0]);if(IDX[u]){r.writeHead(200,{'Content-Type':MIME.json});return r.end(JSON.stringify(IDX[u]()))}
  const f=path.join(W,u);if(!f.startsWith(W+path.sep)||!fs.existsSync(f)||u=='/favicon.ico'){r.writeHead(u=='/favicon.ico'?204:404);return r.end()}r.writeHead(200,{'Content-Type':MIME[f.split('.').pop()]||'image/jpeg'});fs.createReadStream(f).pipe(r)}).listen(0,'127.0.0.1');
 await new Promise(r=>srv.on('listening',r));let bad=0;
 const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
 p.on('pageerror',e=>{bad=1;console.log('ОШИБКА',e.message)});p.on('console',e=>{const s=e.text();if(s.startsWith('НЕТ')){bad=1;console.log(s)}});
 try{
 await p.goto(`http://127.0.0.1:${srv.address().port}/index.html`);await p.waitForFunction(()=>BO.ready,null,{timeout:60000});
 const shot=async(t,out)=>{const s=await p.evaluate(async t=>{await need(t);render(t);return document.getElementById('c').toDataURL('image/jpeg',.95)},t);fs.writeFileSync(out+'.tmp',Buffer.from(s.slice(23),'base64'));fs.renameSync(out+'.tmp',out)};
 if(m==='still'){fs.mkdirSync(a[0],{recursive:true});for(const t of a[1].split(','))await shot(+t,`${a[0]}/${(+t).toFixed(2)}.jpg`)}
 else if(m==='plan'){const d=await p.evaluate(()=>({dur:BO.dur,fps:BO.fps,n:BO.n,cues:BO.cues,miss:BO.CAP.filter(c=>c[0]>BO.dur).length}));const N=Math.round(d.dur*d.fps);
  fs.writeFileSync(path.join(P,'plan.json'),JSON.stringify({dur:d.dur,fps:d.fps,frames:N,sub:SUB}));fs.writeFileSync(path.join(P,'cues.json'),JSON.stringify({dur:d.dur,cues:d.cues.sort((x,y)=>x.t-y.t)}));
  console.log(`кадров ${N}, снимков ${N*SUB}, звуков ${d.cues.length}, съёмка ${d.n||'НЕТ (демо-фигура)'}${d.miss?`, субтитров после конца ролика: ${d.miss}`:''}`)}
 else if(m==='part'){const {fps,frames}=JSON.parse(fs.readFileSync(path.join(P,'plan.json'))),k=+a[0],n=+a[1],q=Math.ceil(frames/n);fs.mkdirSync(FX,{recursive:true});
  for(let i=k*q;i<Math.min(frames,(k+1)*q);i++)for(let s=0;s<SUB;s++){const f=`${FX}/${i}_${s}.jpg`;if(!fs.existsSync(f))await shot((i+s/SUB*.5)/fps,f)}}
 else{console.log('режимы: still, plan, part');bad=1}
 }catch(e){bad=1;console.log('ОШИБКА',e.message.split('\n')[0])}finally{await b.close();srv.close()}
 process.exit(bad)})();
