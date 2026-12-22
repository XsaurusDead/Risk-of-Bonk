const { chromium } = require('playwright'); const fs=require('fs'); const http=require('http'); const path=require('path');
const ROOT='/home/user/Risk-of-Bonk/sonnengrab', NM='/tmp/claude-0/s/770833075347/scratchpad/tools/node_modules';
const mime={'.html':'text/html','.js':'text/javascript','.glb':'model/gltf-binary','.json':'application/json','.png':'image/png'};
const srv=http.createServer((q,r)=>{ let u=decodeURIComponent(q.url.split('?')[0]); if(u==='/')u='/Sonnengrab.html'; const p=path.join(ROOT,u);
  fs.readFile(p,(e,d)=>{ if(e){r.writeHead(404);r.end();return;} r.writeHead(200,{'Content-Type':mime[path.extname(p)]||'application/octet-stream'}); r.end(d); }); });
srv.listen(0, async ()=>{ const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  const pg=await b.newPage({viewport:{width:1280,height:900}});
  await pg.route('https://cdn.jsdelivr.net/npm/three@0.180.0/**', async route=>{ const u=new URL(route.request().url()); const p=path.join(NM,'three',u.pathname.replace('/npm/three@0.180.0','')); route.fulfill({path:p, contentType:'text/javascript'}); });
  await pg.route('https://fonts.**', r=>r.abort());
  pg.on('console',m=>{ if(m.type()==='error') console.log('console',m.text().slice(0,200)); }); pg.on('pageerror',e=>console.log('pageerror',e.message));
  const port=srv.address().port;
  for (const [hash,file] of process.argv.slice(2).map(a=>a.split('='))) {
    await pg.goto(`http://localhost:${port}/Sonnengrab.html#${hash}`); await pg.waitForTimeout(2500);
    if (hash.startsWith('fx-')) { await pg.waitForTimeout(300); }
    await pg.screenshot({path:file}); console.log('shot',hash, await pg.textContent('#name'));
  }
  await b.close(); srv.close(); });
