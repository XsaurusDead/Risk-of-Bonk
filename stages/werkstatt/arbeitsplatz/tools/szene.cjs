// usage: node sheet.cjs items.json out.png [cols] [bg]
const { chromium } = require('playwright'); const fs=require('fs'); const http=require('http'); const path=require('path');
const ROOT='/tmp/claude-0/s/770833075347/scratchpad';
const mime={'.html':'text/html','.js':'text/javascript','.glb':'model/gltf-binary','.json':'application/json','.png':'image/png','.jpg':'image/jpeg'};
const srv=http.createServer((q,r)=>{ let u=decodeURIComponent(q.url.split('?')[0]); let p=u.startsWith('/node_modules/')? path.join(ROOT,'tools',u) : u.startsWith('/m/')? path.join(process.env.M||'/home/user/Risk-of-Bonk/stages/1-morgenhain',u.slice(3)) : u.startsWith('/b/')? path.join(process.env.B||ROOT+'/bau1',u.slice(3)) : u.startsWith('/w/')? path.join(ROOT,'tools/www',u.slice(3)) : path.join(ROOT,u);
  fs.readFile(p,(e,d)=>{ if(e){r.writeHead(404);r.end();return;} r.writeHead(200,{'Content-Type':mime[path.extname(p)]||'application/octet-stream'}); r.end(d); }); });
srv.listen(0, async ()=>{
  const port=srv.address().port;
  const o=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));
  const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']}); const pg=await b.newPage();
  pg.on('console',m=>{ if(m.type()==='error'||m.type()==='warning') console.log('console',m.type(),m.text().slice(0,300)); }); pg.on('pageerror',e=>console.log('pageerror',e.message));
  await pg.goto(`http://localhost:${port}/w/szene.html`); await pg.waitForFunction('window.ready===true');
  const q=await pg.evaluate(o=>window.szene(o),o); console.log('Dreiecke',q.tri);
  q.out.forEach((d,i)=>fs.writeFileSync(process.argv[3].replace('.jpg','_'+i+'.jpg'),Buffer.from(d.split(',')[1],'base64')));
  await b.close(); srv.close(); console.log('wrote',process.argv[3]);
});
