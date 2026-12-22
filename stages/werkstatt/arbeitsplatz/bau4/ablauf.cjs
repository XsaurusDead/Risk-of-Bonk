// aus kampf1.cjs: Sonnentor, Truhe, Einsturz und Portal im laufenden Spiel. node ablauf.cjs <root> <prefix> <query> <ebene> <schluessel[:abstand],…> – Gegner im laufenden Spiel: hinstellen, angreifen lassen, treffen, besiegen; Bild je Clipwechsel
const { chromium } = require('playwright'); const fs=require('fs'), http=require('http'), path=require('path');
const [,,RT,PRE,Q,EB,KEYS]=process.argv; const S='/tmp/claude-0/s/770833075347/scratchpad/', ROOT=S+RT, NM=S+'tools/node_modules', OUT=S+'outh/'; const miss=new Set();
const mime={'.html':'text/html','.js':'text/javascript','.css':'text/css','.glb':'model/gltf-binary','.json':'application/json','.png':'image/png','.jpg':'image/jpeg','.mp3':'audio/mpeg'};
const srv=http.createServer((q,r)=>{ const p=path.join(ROOT,decodeURIComponent(q.url.split('?')[0])); fs.readFile(p.endsWith('/')?p+'index.html':p,(e,d)=>{ if(e){miss.add(q.url);r.writeHead(404);r.end();return;} r.writeHead(200,{'Content-Type':mime[path.extname(p)]||(p.endsWith('/')?'text/html':'application/octet-stream')}); r.end(d); }); });
const t0=Date.now(), T=()=>((Date.now()-t0)/1000).toFixed(0)+'s', MAX=+(process.env.MAX||105)*1000;
srv.listen(0, async ()=>{ const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--autoplay-policy=no-user-gesture-required']}); const pg=await b.newPage({viewport:{width:+(process.env.W||640),height:+(process.env.HH||420)}});
 const errs=new Set(), ende=async()=>{ console.log('Fehler:',[...errs].join('\n')||'keine','| 404:',[...miss].slice(0,6).join(' ')||'keine',T()); await b.close(); srv.close(); process.exit(0); }; setTimeout(ende,MAX);
 await pg.route('https://cdn.jsdelivr.net/npm/three@0.180.0/**', r=>r.fulfill({path:path.join(NM,'three',new URL(r.request().url()).pathname.replace('/npm/three@0.180.0','')),contentType:'text/javascript'})); await pg.route(u=>u.hostname!=='localhost'&&u.hostname!=='cdn.jsdelivr.net', r=>r.abort());
 pg.on('pageerror',e=>errs.add('pageerror '+e.message+' '+(e.stack||'').split('\n')[1])); pg.on('console',m=>{ if(m.type()==='error'&&!/ERR_FAILED|404/.test(m.text())) errs.add(m.text().slice(0,260)); if(m.type()==='warning'&&/Baustein|fehl|RuneFX|Clip/i.test(m.text())) errs.add(m.text().slice(0,200)); });
 await pg.goto(`http://localhost:${srv.address().port}/v2/?skip=${process.env.SKIP||4}&seed=${process.env.SEED||7}&${Q}`); await pg.waitForFunction('window.__g&&__g.G.state==="menu"',null,{timeout:40000}); await pg.evaluate(()=>__g.enterHub()); await pg.waitForFunction('__g.G.state==="hub"',null,{timeout:20000});
 await pg.evaluate((eb)=>{ const g=__g; g.startRun(g.LEVELS.findIndex(l=>l.id===eb),0); },+EB); await pg.waitForFunction('__g.G.state==="play"&&__g.G.sim',null,{timeout:80000}); console.log('Ebene',EB,T());
 await pg.addStyleTag({content:'#deskhint,.hint,button,#lock,#clickhint{display:none!important}'});
 await pg.evaluate(()=>{ const s=__g.G.sim; s.fogStart=1e9; s.hurtPlayer=()=>{}; const em=s.io.emit.bind(s.io); s.io.emit=(ev)=>{ if(ev.t==='ann') return; return em(ev); }; window.L_=()=>[...(s.enemies.values?.()||s.enemies)]; window.halt=setInterval(()=>{ __g.LP.invuln=99; __g.LP.hp=__g.LP.maxHp; },150); });

 const L0=await pg.evaluate(()=>{ const g=__g, L=g.G.view.L, G=L.great, e=g.G.sim.enemies; for(const q of L_()) { q.x+=600; } clearInterval(window.halt); window.halt=setInterval(()=>{ __g.LP.invuln=99; __g.LP.hp=__g.LP.maxHp; for(const q of L_()) if(q.x<400) q.x+=600; },150); window.geh=(x,z,X,Z)=>g.rig.teleport(x,z,Math.atan2(x-X,z-Z),L); return {n:L.chests.length}; }); console.log(JSON.stringify(L0));
 let n=0; const bild=async(k)=>{ const f=`${PRE}_${k}_${n++}.png`; await pg.screenshot({path:OUT+f}); console.log(f,T()); }; const warte=(ms)=>pg.waitForTimeout(ms);
 await pg.evaluate(()=>{ const G=__g.G.view.L.great, a=G.toW(1.5,G.hi+7.5), b=G.toW(0,20); geh(a[0],a[1],b[0],b[1]); }); await warte(1500); await bild('tor');
 await pg.evaluate(()=>{ const s=__g.G.sim, L=s.L; L.gateCol.off=true; s.gateOpen=true; s.io.emit({t:'obj',k:'w4tor'}); }); for(let i=0;i<4;i++){ await warte(500); await bild('tor'); }
 await pg.evaluate(()=>{ const s=__g.G.sim, c=s.L.chests[0]; window.C_=c; const r=c.rot||0; geh(c.x+Math.sin(r+.35)*1.9,c.z+Math.cos(r+.35)*1.9,c.x,c.z); }); await warte(1200); await bild('truhe');
 await pg.evaluate(()=>__g.G.sim.openChest(C_,null,null)); for(let i=0;i<4;i++){ await warte(350); await bild('truhe'); }
 await pg.evaluate(()=>{ const L=__g.G.view.L, h=L.great.hole, G=L.great, a=G.toW(3,h.r+6); geh(a[0],a[1],h.x,h.z); }); await warte(1200); await bild('loch');
 await pg.evaluate(()=>{ const s=__g.G.sim, L=s.L; L.holeOpen=true; s.io.emit({t:'obj',k:'w4einsturz'}); s.io.emit({t:'fx',k:'f4rf',id:'einsturz',p:'impact',x:L.great.hole.x,z:L.great.hole.z,y:L.great.y+.1,s:L.great.hole.r}); }); for(let i=0;i<5;i++){ await warte(450); await bild('loch'); }
 await warte(1500); await bild('loch');
 await ende(); });
