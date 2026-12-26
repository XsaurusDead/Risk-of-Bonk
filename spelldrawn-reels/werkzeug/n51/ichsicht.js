// Ich-Sicht als Szene: o={c,yaw,spell,ziel:[x,h,z],a,z(ug),h(alt),n,fov,da,vor,gr,my}
F.RUNES??=(await import('/v2/js/runes.js')).RUNES;F.SPELLS??=(await import('/v2/js/spells.js')).SPELLS;
F.E=(name,o)=>{F.SZ[name]={ego:1,a:6,z:22,h:10,n:60,fov:80,hp:false,...o}};
if(!F._dr){F._dr=F.drehe;F.drehe=async(name,pr)=>{const o=F.SZ[name];if(!o?.ego)return F._dr(name,pr);const t=Date.now();const s=innerWidth/1080;
 const st=o.spieler||[0,8];await F.bau({...o,spieler:st});F.kp=null;const Zi=()=>F.PB(...(typeof o.ziel==='function'?o.ziel():o.ziel||[0,1.2,-2]));F.blicke(...Zi());const ids=[o.spell].flat();F.slot(ids);const rune=o.rune||F.SPELLS[ids[0]].rune;
 const P=F.pfad(rune,o.z),mi=[540*s,(o.my||900)*s],gr=(o.gr||430)*s,maus=q=>{g.rig.mouse.x=mi[0]+(q[0]-.5)*gr;g.rig.mouse.y=mi[1]-(q[1]-.5)*gr};F.cam.fov=o.fov;F.cam.updateProjectionMatrix();F.zust=[];let j=0;
 for(let i=0;i<o.n;i++){g.G.cds={};if(g.LP)g.LP.mana=999;if(o.folge)F.blicke(...Zi());if(i<o.a)maus(P[0]);if(i===o.a){maus(P[0]);g.casting.begin()}if(i>=o.a&&i<o.a+o.z)maus(P[i-o.a]);if(i===o.a+o.z+o.h&&g.casting.state==='locked'){g.rig.mouse.x=540*s;g.rig.mouse.y=(o.zy||860)*s}if(i===o.a+o.z+o.h+1){F.zust.push(g.casting.state);const T=Zi(),q=g.rig.tip;g.rig.aimDir.set(T[0]-q.x,T[1]-q.y,T[2]-q.z).normalize();g.casting.end()}
  o.vor?.(i);F.takt(1,o.ms?(typeof o.ms==='function'?o.ms(i):o.ms):33.333);F.sauber(o);const k={ego:true,fov:o.fov,hell:o.hell};
  if(pr){if(pr.some(p=>Math.round(p*(o.n-1))===i))await speichere(F.ZIEL.replace('/film/','/t/')+'p_'+name+'_'+(j++)+'.jpg',F.bild(k,{q:.8}))}else await speichere(F.ZIEL+name+'_'+String(i).padStart(4,'0')+'.jpg',F.bild(k,{q:.93}))}
 return name+' '+o.n+' '+JSON.stringify(F.zust)+' in '+Math.round((Date.now()-t)/1000)+' s'}}
return 1
