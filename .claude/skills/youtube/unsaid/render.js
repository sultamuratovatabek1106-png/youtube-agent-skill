// node render.js <from> <to> <out.mp4> : scene.glsl + captions, 1080x1920, 30 fps
const {chromium}=require('playwright');const fs=require('fs');const {spawn}=require('child_process');
(async()=>{const a=+process.argv[2],b=+process.argv[3],out=process.argv[4];
const br=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const pg=await br.newPage({viewport:{width:400,height:400}});
const font=fs.readFileSync(__dirname+'/edit/NovaSquare.ttf').toString('base64');
await pg.setContent(`<style>@font-face{font-family:N;src:url(data:font/ttf;base64,${font})}</style><p style="font-family:N">A</p>`);
await pg.evaluate(async([src,T])=>{await document.fonts.load('40px N');await document.fonts.ready;
const c=document.createElement('canvas');c.width=1080;c.height=1920;const g=c.getContext('webgl',{preserveDrawingBuffer:true});
const s=(t,x)=>{const o=g.createShader(t);g.shaderSource(o,x);g.compileShader(o);if(!g.getShaderParameter(o,g.COMPILE_STATUS))throw new Error(g.getShaderInfoLog(o));return o};
const p=g.createProgram();g.attachShader(p,s(g.VERTEX_SHADER,'attribute vec2 a;void main(){gl_Position=vec4(a,0.,1.);}'));
g.attachShader(p,s(g.FRAGMENT_SHADER,'precision highp float;uniform vec2 u_resolution;uniform float u_time;\n'+src+'\nvoid main(){vec2 uv=gl_FragCoord.xy/u_resolution;uv.y=1.-uv.y;gl_FragColor=pixel(uv);}'));g.linkProgram(p);g.useProgram(p);
const bf=g.createBuffer();g.bindBuffer(g.ARRAY_BUFFER,bf);g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),g.STATIC_DRAW);const l=g.getAttribLocation(p,'a');g.enableVertexAttribArray(l);g.vertexAttribPointer(l,2,g.FLOAT,false,0,0);
g.viewport(0,0,1080,1920);g.uniform2f(g.getUniformLocation(p,'u_resolution'),1080,1920);const ut=g.getUniformLocation(p,'u_time');
const o=document.createElement('canvas');o.width=1080;o.height=1920;const x=o.getContext('2d');const cl=v=>Math.max(0,Math.min(1,v));const TURN=T.turn;
window.draw=async f=>{g.uniform1f(ut,f/30);g.drawArrays(g.TRIANGLES,0,3);x.globalAlpha=1;x.drawImage(c,0,0);
const line=(L,al,glow)=>{x.font=L.size+'px N';x.fillStyle='#fff';x.shadowColor=glow?'#ffffff44':'transparent';x.shadowBlur=glow?14:0;for(const h of L.chars){const v=al(h.i);if(v>0){x.globalAlpha=v;x.fillText(h.c,h.x,L.base);}}x.shadowBlur=0;x.shadowColor='transparent';};
line(T.l1,()=>1-.4*cl((f-TURN)/9),1);line(T.l2,i=>{const q=TURN+1+i/1.45;return f<q-.6?0:f<q?.4*(f-q+.6)/.6:.4+.6*cl((f-q)/3)},1);line(T.wm,()=>.42,0);
let e=cl((f-T.fade)/12);e=e*e*(3-2*e);if(e>0){x.globalAlpha=e;x.fillStyle='#000';x.fillRect(0,0,1080,1920);}
const bl=await new Promise(r=>o.toBlob(r,'image/png'));const u=new Uint8Array(await bl.arrayBuffer());let z='';for(let i=0;i<u.length;i+=32768)z+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return btoa(z)};
},[fs.readFileSync(__dirname+'/edit/scene.glsl','utf8'),JSON.parse(fs.readFileSync(__dirname+'/edit/captions.json'))]);
const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-framerate','30','-c:v','png','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','15','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-r','30',out],{stdio:['pipe','inherit','inherit']});
for(let f=a;f<b;f++){const d=Buffer.from(await pg.evaluate(n=>window.draw(n),f),'base64');if(!ff.stdin.write(d))await new Promise(r=>ff.stdin.once('drain',r));}
ff.stdin.end();await new Promise(r=>ff.on('close',r));await br.close()})();
