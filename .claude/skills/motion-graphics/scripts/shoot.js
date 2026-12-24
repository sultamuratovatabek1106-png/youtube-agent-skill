// node shoot.js ПРОЕКТ still ПАПКА 0.5,1.2      — отдельные кадры для просмотра
// node shoot.js ПРОЕКТ plan                     — cues.json (звуки) и plan.json (подкадры), показывает ошибки страницы
// node shoot.js ПРОЕКТ part НОМЕР ВСЕГО         — часть подкадров в fx/ (готовые пропускает, можно продолжать)
const {chromium}=require('playwright'),fs=require('fs'),http=require('http'),path=require('path');
const [,,P,m,...a]=process.argv,W=path.resolve(P,'web'),FX=path.join(P,'fx');
const MIME={html:'text/html',js:'text/javascript',css:'text/css',webp:'image/webp',png:'image/png',svg:'image/svg+xml',otf:'font/otf',ttf:'font/ttf'};
(async()=>{
 const srv=http.createServer((q,r)=>{const f=path.join(W,decodeURIComponent(q.url.split('?')[0]));if(!f.startsWith(W+path.sep)||!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'Content-Type':MIME[f.split('.').pop()]||'image/jpeg'});fs.createReadStream(f).pipe(r)}).listen(0,'127.0.0.1');
 await new Promise(r=>srv.on('listening',r));let bad=0;
 const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
 p.on('pageerror',e=>{bad=1;console.log('ОШИБКА',e.message)});p.on('response',r=>{if(r.status()>=400&&!r.url().endsWith('favicon.ico')){bad=1;console.log('НЕТ ФАЙЛА',r.url().split('/').slice(3).join('/'))}});
 await p.goto(`http://127.0.0.1:${srv.address().port}/index.html`);
 await p.waitForFunction(()=>MG.ready,null,{timeout:60000});await p.evaluate(()=>Promise.all([document.fonts.load('10px Title'),document.fonts.load('700 10px Hand'),document.fonts.load('800 10px Wide'),document.fonts.load('600 10px UI'),document.fonts.load('800 10px UI')]));
 const c=await p.context().newCDPSession(p);
 const shot=async(t,out)=>{await p.evaluate(async t=>{await need(t);render(t);await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))},t);const s=await c.send('Page.captureScreenshot',{format:'jpeg',quality:96,optimizeForSpeed:true});fs.writeFileSync(out+'.tmp',Buffer.from(s.data,'base64'));fs.renameSync(out+'.tmp',out)};
 try{
 if(m==='still'){fs.mkdirSync(a[0],{recursive:true});for(const t of a[1].split(','))await shot(+t,`${a[0]}/${(+t).toFixed(2)}.jpg`)}
 else if(m==='plan'){const d=await p.evaluate(()=>{const n=Math.round(MG.dur*MG.fps);return{dur:MG.dur,fps:MG.fps,from:Math.round((MG.keep||0)*MG.fps),sub:Array.from({length:n},(_,i)=>MG.sub(i/MG.fps)),cues:MG.cues}});
  fs.writeFileSync(path.join(P,'plan.json'),JSON.stringify({dur:d.dur,fps:d.fps,from:d.from,sub:d.sub}));fs.writeFileSync(path.join(P,'cues.json'),JSON.stringify({dur:d.dur,mute:d.from/d.fps,cues:d.cues.sort((x,y)=>x.t-y.t)},null,0));
  console.log(`кадров ${d.sub.length}, снимков ${d.sub.slice(d.from).reduce((x,y)=>x+y,0)}, звуков ${d.cues.length}, исходник без изменений до кадра ${d.from}`)}
 else if(m==='part'){const d=JSON.parse(fs.readFileSync(path.join(P,'plan.json'))),J=[];d.sub.forEach((n,i)=>{if(i>=d.from)for(let k=0;k<n;k++)J.push([i,k,n])});const k=+a[0],n=+a[1],q=Math.ceil(J.length/n);fs.mkdirSync(FX,{recursive:true});
  for(const [i,s,N] of J.slice(k*q,(k+1)*q)){const f=`${FX}/${i}_${String(s).padStart(2,'0')}_${N}.jpg`;if(!fs.existsSync(f))await shot((i+s/N*.5)/d.fps,f)}}
 else{console.log('режимы: still, plan, part');bad=1}
 }finally{await b.close();srv.close()}process.exitCode=bad})();
