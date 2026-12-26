// buehne.js: Szenen beschreiben und drehen. Koordinaten relativ zur Mitte c, gedreht um yaw; Höhe über dem Boden der Mitte
F.ZIEL='/tmp/reelwerkstatt/n51/film/';F.SZ={};F._dr=null;
{const C=F.cam;if(!F._kp){F._kp=1;const W=C.getWorldPosition.bind(C),D=C.getWorldDirection.bind(C);C.getWorldPosition=v=>F.kp?v.set(...F.kp.pos):W(v);C.getWorldDirection=v=>F.kp?v.set(F.kp.blick[0]-F.kp.pos[0],F.kp.blick[1]-F.kp.pos[1],F.kp.blick[2]-F.kp.pos[2]).normalize():D(v)}}
F.ruhe=()=>{const s=g.G.sim;for(const c of s.L.camps||[])s.camps[c.id]=1;F.leereGegner();s.projectiles&&(s.projectiles.length=0);s.zones&&(s.zones.length=0);s.wesen&&(s.wesen.length=0);s.timers&&(s.timers.length=0);if(s.bw)s.bw.length=0;for(const t of g.G.camps||[])0};
F.Z=(name,o)=>{F.SZ[name]=o};
F.bau=async(o)=>{if(o.hub)return o.bau();const c=o.c,Y=o.yaw||0,co=Math.cos(Y),si=Math.sin(Y);const s=g.G.sim;F.kp=null;F.aufraeumen();F.ruhe();const st=o.spieler||[0,16];const W=F.W=(x,z)=>[c[0]+x*co+z*si,c[1]-x*si+z*co];const p=W(...st);F.ort(p[0],p[1],Y);F.ruhe();F.takt(30);F.ruhe();F.takt(o.warm||6);await F.warte(200);F.ruhe();
 const y0=F.y0=o.y0??F.y(c[0],c[1]);F.P=(x,h,z)=>{const q=W(x,z);return[q[0],y0+h,q[1]]};F.PB=(x,h,z)=>{const q=W(x,z);return[q[0],F.y(q[0],q[1])+h,q[1]]};
 F.fe=(k,x,z,set={})=>{const q=W(x,z);return F.gegner(k,q[0],q[1],(set.rot??0)+Y,{hp:9999,...set})};
 F.mg=async(ch,sk,x,z,yaw=Math.PI,oo={})=>{const q=W(x,z);const f=await F.magier(ch,sk||F.SKINS.find(k=>k.char===ch).name,q[0],q[1],yaw+Y,{gr:oo.gr||1.0,...oo});return f};
 F.pp=(id,x,z,yaw=0,gr=1,clip='Idle')=>{const q=W(x,z);return F.puppe(id,q[0],q[1],yaw+Y,gr,clip)};
 F.zz=(id,a,b,r=3)=>{const P_=F.PB(...a),Q=F.PB(...b);F.zauber(id,P_,Q,r)};
 F.ns=0;await o.da?.();const K=u=>{const e=(o.e||F.s3)(u),A=F.mix(o.a,o.b||o.a,e),B=F.mix(o.la,o.lb||o.la,e);const P1=(o.boden?F.PB:F.P)(...A),P2=(o.bodenb?F.PB:F.P)(...B);return{pos:P1,blick:P2,fov:F.mix(o.f?.[0]||60,o.f?.[1]||o.f?.[0]||60,e),roll:o.roll?F.mix(o.roll[0],o.roll[1],e):0,hell:o.hell,texte:!!o.texte,...(o.kam?.(u,e)||{})}};return K};
F.sauber=(o)=>{const w=g.G?.view;if(!w)return;for(const v of w.enemies.values()){if(v.tint&&(v.tint===2&&!o.treffer||v.tint===1&&!o.frost)){for(const m of v.mats)m.userData.dis?.uTon.value.setScalar(0);v.tint=0}}const t=g.G.texts?.mesh;if(t)t.visible=!!o.zahlen};
F.schritt=(o,i,k)=>{F.kp=k;o.vor?.(i);F.takt(o.je||1,typeof o.ms==='function'?o.ms(i):o.ms||33.333);F.sauber(o);if(o.hp!==false&&g.G?.sim)for(const e of g.G.sim.enemies)if(e.hp<50&&!e.darf)e.hp=9999};
F.drehe=async(name,pr)=>{const o=F.SZ[name];if(!o)return name+' ?';const t=Date.now();const K=await F.bau(o);
 if(pr){for(let i=0,j=0;i<o.n;i++){const u=o.n>1?i/(o.n-1):0,k=K(u);F.schritt(o,i,k);if(pr.some(p=>Math.round(p*(o.n-1))===i))await speichere(F.ZIEL.replace('/film/','/t/')+'p_'+name+'_'+(j++)+'.jpg',F.bild(k,{q:.8}))}}
 else for(let i=0;i<o.n;i++){const k=K(o.n>1?i/(o.n-1):0);F.schritt(o,i,k);await speichere(F.ZIEL+name+'_'+String(i).padStart(4,'0')+'.jpg',F.bild(k,{q:.93}))}
 F.kp=null;return name+' '+o.n+' in '+Math.round((Date.now()-t)/1000)+' s'};
return Object.keys(F.SZ).length
