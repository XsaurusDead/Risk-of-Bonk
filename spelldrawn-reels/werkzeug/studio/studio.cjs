// Aufnahmestudio: node studio.cjs <port> <level 0-5> <seed> <var|-> <w> <h>
const http=require('http'),fs=require('fs'),path=require('path');
const {chromium}=require('playwright');
const [port,level,seed,vari,w,h]=process.argv.slice(2).map((v,i)=>i==3?v:+v);
const ROOT=process.env.SPIEL,NPM=__dirname+'/npm';
const MIME={html:'text/html',js:'text/javascript',mjs:'text/javascript',css:'text/css',json:'application/json',glb:'model/gltf-binary',webp:'image/webp',jpg:'image/jpeg',png:'image/png',ogg:'audio/ogg',mp3:'audio/mpeg',woff2:'font/woff2',bin:'application/octet-stream',wasm:'application/wasm'};
const files=http.createServer((q,r)=>{const p=path.normalize(decodeURIComponent(new URL(q.url,'http://x').pathname));const f=path.join(ROOT,p.endsWith('/')?p+'index.html':p);
  if(!f.startsWith(ROOT)||!fs.existsSync(f)||fs.statSync(f).isDirectory()){r.writeHead(404);return r.end()}
  r.writeHead(200,{'content-type':MIME[f.split('.').pop()]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(port+1);
(async()=>{
  const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--mute-audio','--autoplay-policy=no-user-gesture-required']});
  const c=await b.newContext({viewport:{width:w,height:h},deviceScaleFactor:1});const p=await c.newPage();
  const log=[];p.on('console',m=>{if(['error','warning'].includes(m.type())&&!/GPU stall|parallel_shader/.test(m.text()))log.push(m.text().slice(0,300))});p.on('pageerror',e=>log.push('PAGEERROR '+String(e.stack||e).slice(0,600)));
  await p.route('**/*',r=>{const u=r.request().url();
    if(u.startsWith('http://localhost:'))return r.continue();
    const m=u.match(/cdn\.jsdelivr\.net\/npm\/(three|peerjs)@([\d.]+)\/([^?]+)/);
    if(m){const f=`${NPM}/${m[1]}-${m[2]}/package/${m[3]}`;if(fs.existsSync(f))return r.fulfill({body:fs.readFileSync(f),contentType:'text/javascript',headers:{'access-control-allow-origin':'*'}})}
    if(u.startsWith('blob:')||u.startsWith('data:'))return r.continue();return r.abort()});
  if(process.env.OHNETEXT)await p.addInitScript(()=>{const C=CanvasRenderingContext2D.prototype;for(const k of['fillText','strokeText']){const f=C[k];C[k]=function(t,...a){if(/[A-Za-zÄÖÜäöüß]{2,}/.test(String(t)))return;return f.call(this,t,...a)}}});
  await p.addInitScript(n=>{window.__spiel=n},process.env.SPIELNAME);
  if(process.env.NOAA)await p.addInitScript(()=>{const G=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(t,o){return G.call(this,t,/webgl/.test(t)?{...o,antialias:false}:o)}});
  await p.addInitScript(()=>{
    try{const process={env:{SPIELNAME:window.__spiel}};localStorage.setItem(process.env.SPIELNAME+'2.name','Studio');localStorage.setItem(process.env.SPIELNAME+'2.grafik','hoch')}catch(e){}
    const raf=window.requestAnimationFrame.bind(window),now=performance.now.bind(performance);let vt=0,man=false,q=[];
    performance.now=()=>man?vt:now()+(window.__off||0);
    window.requestAnimationFrame=(f)=>{if(man){q.push(f);return q.length}return raf(()=>{if(man)q.push(f);else f(performance.now())})};
    window.__manual=()=>{if(!man){vt=performance.now();man=true}};
    window.__step=(ms)=>{vt+=ms;const l=q;q=[];for(const f of l){try{f(vt)}catch(e){console.error('SCHRITT '+String(e.stack||e).slice(0,250));if(!q.includes(f))q.push(f)}}};
    window.__qlen=()=>q.length;
  });
  await p.exposeFunction('speichere',(f,d)=>{fs.mkdirSync(path.dirname(f),{recursive:true});fs.writeFileSync(f,Buffer.from(d.split(',')[1],'base64'))});
  await p.goto(`http://localhost:${port+1}/v2/?seed=${seed}${vari!=='-'?'&var='+vari:''}&skip=1000000000&vorfuehrung${process.env.ZUSATZ||''}`,{waitUntil:'load',timeout:120000});
  await p.waitForFunction(()=>window.__g&&document.getElementById('loading').hidden,null,{timeout:300000,polling:500});
  await p.evaluate(fs.readFileSync(__dirname+'/film.js','utf8'));
  console.log('Menü bereit');
  await p.evaluate(()=>{if(__g.hub.karte)__g.hub.karte.fuehre=()=>{};__g.enterHub('desk')});
  if(level>0){await p.evaluate(([l])=>{const g=__g;return g.beginLevel(g.LEVELS[l-1],g.DIFFS[1],false)},[level]);await p.waitForFunction(()=>__g.G.state==='play',null,{timeout:400000,polling:500})}
  await p.waitForTimeout(1500);await p.evaluate(()=>__manual());await p.waitForTimeout(300);
  console.log('Bühne bereit',level,vari);
  http.createServer((q,r)=>{let s='';q.on('data',d=>s+=d);q.on('end',async()=>{const u=new URL(q.url,'http://x');
    if(u.pathname==='/size'){await p.setViewportSize({width:+u.searchParams.get('w'),height:+u.searchParams.get('h')});await p.waitForTimeout(400);return r.end('ok')}
    if(u.pathname==='/quit'){r.end('ok');await b.close();process.exit(0)}
    try{const v=await p.evaluate(`(async()=>{const F=window.F,g=__g,THREE=F.THREE;${s}\n})()`);
      const o=u.searchParams.get('o');if(o&&typeof v==='string'&&v.startsWith('data:image')){fs.writeFileSync(o,Buffer.from(v.split(',')[1],'base64'));r.end('Bild '+o)}
      else if(Array.isArray(v)&&typeof v[0]==='string'&&v[0].startsWith('data:image')){v.forEach((x,i)=>fs.writeFileSync(o.replace('%',String(i).padStart(4,'0')),Buffer.from(x.split(',')[1],'base64')));r.end(v.length+' Bilder')}
      else r.end(JSON.stringify(v)+(log.length?'\nLOG '+log.splice(0).join('\n'):''))}
    catch(e){r.end('FEHLER '+String(e.stack||e).slice(0,1500)+'\nLOG '+log.splice(0).join('\n'))}})}).listen(port);
})().catch(e=>{console.error('ABBRUCH',e);process.exit(1)});
