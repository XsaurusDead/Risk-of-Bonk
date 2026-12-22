// zeigneu.cjs <Ordner> <bild> <hash…> – Galerie-Ordner ansehen
const { chromium }=require('playwright'),http=require('http'),fs=require('fs'),path=require('path'); const R=process.argv[2],NM=__dirname+'/node_modules';
const srv=http.createServer((q,r)=>{let u=decodeURIComponent(q.url.split('?')[0]);if(u==='/')u='/index.html';fs.readFile(path.join(R,u),(e,d)=>{if(e){r.writeHead(404);return r.end();}r.writeHead(200,{'Content-Type':{'.html':'text/html','.jpg':'image/jpeg','.json':'application/json'}[path.extname(u)]||'application/octet-stream'});r.end(d);});});
srv.listen(0,async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});const pg=await b.newPage({viewport:{width:1000,height:900}}); pg.on('pageerror',e=>console.log('pageerror',e.message));
 await pg.route('https://cdn.jsdelivr.net/npm/three@0.180.0/**',o=>o.fulfill({path:path.join(NM,'three',new URL(o.request().url()).pathname.replace('/npm/three@0.180.0','')),contentType:'text/javascript'}));await pg.route('https://fonts.g*/**',r=>r.abort());
 await pg.goto('http://localhost:'+srv.address().port+'/#'+process.argv[4]);
 for(const h of process.argv.slice(4)){await pg.evaluate(h=>{location.hash=h},h);await pg.waitForTimeout(600);await pg.waitForFunction(()=>document.getElementById('load').hidden,null,{timeout:60000}).catch(()=>console.log('lädt nicht',h));await pg.waitForTimeout(500);await pg.screenshot({path:process.argv[3]+h+'.png'});console.log(h,await pg.evaluate(()=>document.getElementById('name').textContent));}
 await b.close();srv.close();});
