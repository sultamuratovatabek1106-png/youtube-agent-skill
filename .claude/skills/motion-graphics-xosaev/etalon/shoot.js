// node shoot.js still out.png t1,t2,...   |   node shoot.js seq dir from to sub
const {chromium}=require('playwright');const fs=require('fs');const http=require('http'),path=require('path');
const W=path.join(__dirname,'web');
(async()=>{
 const srv=http.createServer((q,r)=>{const f=path.join(W,decodeURIComponent(q.url.split('?')[0]));if(!f.startsWith(W)||!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'Content-Type':({html:'text/html',js:'text/javascript',webp:'image/webp',png:'image/png',otf:'font/otf',ttf:'font/ttf'})[f.split('.').pop()]||'image/jpeg'});fs.createReadStream(f).pipe(r)}).listen(0);
 await new Promise(r=>srv.on('listening',r));
 const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
 p.on('pageerror',e=>console.log('ERR',e.message));
 await p.goto(`http://127.0.0.1:${srv.address().port}/index.html`);await p.evaluate(()=>document.fonts.ready);
 const c=await p.context().newCDPSession(p);
 const shot=async(t,out)=>{await p.evaluate(async t=>{await need(t);render(t);await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))},t);const s=await c.send('Page.captureScreenshot',{format:'jpeg',quality:96,optimizeForSpeed:true});fs.writeFileSync(out,Buffer.from(s.data,'base64'))};
 const T0=+(process.env.T0||0);const [,,m,o,...a]=process.argv;const t0=Date.now();
 if(m==='still'){fs.mkdirSync(o,{recursive:true});for(const t of a[0].split(','))await shot(+t,`${o}/${(+t).toFixed(2)}.jpg`)}
 else if(m==='list'){const n=+a[1];for(const i of a[0].split(',').map(Number))for(let k=0;k<n;k++)await shot(T0+(i+k/n*.5)/30,`${o}/${i}_${String(k).padStart(2,'0')}.jpg`)}
 else{const [f,t,n]=a.map(Number);for(let i=f;i<t;i++)for(let k=0;k<n;k++)await shot(T0+(i+k/n*.5)/30,`${o}/${String(i*n+k).padStart(6,'0')}.jpg`)}
 console.log('done',(Date.now()-t0)/1000);await b.close();srv.close()})();
