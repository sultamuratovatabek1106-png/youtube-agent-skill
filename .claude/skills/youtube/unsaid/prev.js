const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const frames=process.argv[2].split(',').map(Number);const out=process.argv[3];const scale=+(process.argv[4]||0.5);
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const W=Math.round(1080*scale),H=Math.round(1920*scale);const pg=await b.newPage({viewport:{width:W,height:H}});
const font=fs.readFileSync(__dirname+'/edit/NovaSquare.ttf').toString('base64');
await pg.setContent(`<style>@font-face{font-family:N;src:url(data:font/ttf;base64,${font})}body{margin:0;background:#000}</style><canvas id=c width=${W} height=${H}></canvas>`);
const src=fs.readFileSync(__dirname+'/edit/scene.glsl','utf8');
const err=await pg.evaluate(([src,W,H])=>{const g=document.getElementById('c').getContext('webgl',{preserveDrawingBuffer:true});if(!g)return 'nogl';
const s=(t,x)=>{const o=g.createShader(t);g.shaderSource(o,x);g.compileShader(o);if(!g.getShaderParameter(o,g.COMPILE_STATUS))throw new Error(g.getShaderInfoLog(o));return o};
try{const p=g.createProgram();g.attachShader(p,s(g.VERTEX_SHADER,'attribute vec2 a;void main(){gl_Position=vec4(a,0.,1.);}'));
g.attachShader(p,s(g.FRAGMENT_SHADER,'precision highp float;uniform vec2 u_resolution;uniform float u_time;\n'+src+'\nvoid main(){vec2 uv=gl_FragCoord.xy/u_resolution;uv.y=1.-uv.y;gl_FragColor=pixel(uv);}'));g.linkProgram(p);g.useProgram(p);
const bf=g.createBuffer();g.bindBuffer(g.ARRAY_BUFFER,bf);g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),g.STATIC_DRAW);g.enableVertexAttribArray(0);g.bindAttribLocation(p,0,'a');g.vertexAttribPointer(0,2,g.FLOAT,false,0,0);
g.viewport(0,0,W,H);g.uniform2f(g.getUniformLocation(p,'u_resolution'),W,H);window.G=[g,g.getUniformLocation(p,'u_time')];return ''}catch(e){return e.message}},[src,W,H]);
if(err){console.log(err);process.exit(1)}
for(const f of frames){await pg.evaluate(t=>{const[g,u]=window.G;g.uniform1f(u,t);g.drawArrays(g.TRIANGLES,0,3);g.finish()},f/30);await pg.locator('#c').screenshot({path:`${out}/p${String(f).padStart(3,'0')}.png`});}
await b.close()})();
