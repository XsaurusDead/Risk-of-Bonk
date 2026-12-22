const { chromium } = require('playwright'); const fs=require('fs'), http=require('http'), path=require('path');
const ROOT='/home/user/Risk-of-Bonk/mondschloss', NM='/tmp/claude-0/s/770833075347/scratchpad/tools/node_modules', PUB='/tmp/claude-0/s/770833075347/scratchpad/pub5';
const MP=process.env.PUB?Object.fromEntries(Object.entries(JSON.parse(fs.readFileSync(PUB+'/map.json'))).map(([k,v])=>[v,k])):{};
const mime={'.html':'text/html','.js':'text/javascript','.glb':'model/gltf-binary','.json':'application/json','.png':'image/png','.jpg':'image/jpeg'}; const blobs=new Set();
const srv=http.createServer((q,r)=>{ let u=decodeURIComponent(q.url.split('?')[0]); if(u==='/')u=process.env.PUB?'/index.html':'/Mondschloss.html'; const p=u.startsWith('/_blob/')?(blobs.add(u),path.join(ROOT,MP[u])):path.join(process.env.PUB?PUB:ROOT,u);
  fs.readFile(p,(e,d)=>{ if(e){ console.log('404',u); r.writeHead(404);r.end();return;} r.writeHead(200,{'Content-Type':mime[path.extname(p)]||'application/octet-stream'}); r.end(d); }); });
srv.listen(0, async ()=>{ const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  const pg=await b.newPage({viewport:{width:+(process.env.W||1280),height:+(process.env.H||900)}});
  await pg.route('https://cdn.jsdelivr.net/npm/three@0.180.0/**', route=>{ const u=new URL(route.request().url()); route.fulfill({path:path.join(NM,'three',u.pathname.replace('/npm/three@0.180.0','')), contentType:'text/javascript'}); });
  pg.on('console',m=>{ if(m.type()==='error') console.log('console',m.text().slice(0,200)); }); pg.on('pageerror',e=>console.log('pageerror',e.message));
  const port=srv.address().port; await pg.goto(`http://localhost:${port}/`); await pg.waitForFunction(()=>document.getElementById('load').hidden,null,{timeout:30000});
  const fertig=()=>pg.waitForFunction(()=>document.getElementById('load').hidden,null,{timeout:20000});
  for (const a of process.argv.slice(2)) { const [hash,file,full]=a.split('='); await pg.evaluate(h=>{location.hash=h},hash); await pg.waitForTimeout(150); await fertig(); await pg.waitForTimeout(700); await pg.screenshot({path:file,fullPage:!!full}); console.log('Bild',hash,'|',await pg.textContent('#name'),'|',await pg.textContent('#meta')); }
  if(process.env.ALLE){ const n=await pg.evaluate(()=>document.querySelectorAll('#list a').length); let ok=0; const teil=(process.env.ALLE).split('/').map(Number); for(let i=0;i<n;i++){ if(i%teil[1]!==teil[0]) continue; const t=await pg.evaluate(i=>{ const a=document.querySelectorAll('#list a')[i]; a.click(); return a.querySelector('span').firstChild.textContent; },i); await pg.waitForTimeout(60); await fertig(); if(await pg.textContent('#name')===t) ok++; else console.log('FALSCH',t); } console.log('geladen',ok); }
  console.log('Blobs',blobs.size,'Breite',await pg.evaluate(()=>document.documentElement.scrollWidth)); await b.close(); srv.close(); });
