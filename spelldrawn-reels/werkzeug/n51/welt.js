// welt.js: gemeinsame Bausteine je Ebene. Braucht buehne.js, ego.js, ichsicht.js
{const B=g.G.layout.boss||{x:0,z:F.Z5??3};F.c=[B.x,B.z];}
F.halt=(on=true)=>{for(const e of g.G.sim.enemies)e.stunT=on?.5:0};
F.rudel=(k,L,set)=>L.map(([x,z,r=0])=>F.fe(k,x,z,{rot:r,...set}));
F.V5=[[-2.4,-1],[0,-.2],[2.4,-1.2],[1,-3],[-1.4,-3.4]];
F.W8=[[-4,-3],[3.5,-4.5],[0,-6],[-6.5,1],[5.5,1.5],[1.5,2],[-2,-8.5],[7.5,-5]];
F.hoehe=p=>{const b=new F.THREE.Box3().setFromObject(p.r||p.root||p.g);return b.max.y-b.min.y};
// Bossbilder: H = Höhe; auge (nah am Gesicht), boss (Fahrt), kampf (echter Angriff)
F.bossset=(n,k,H,o={})=>{const c=o.c||F.c,li=async()=>{for(const l of o.licht||[])F.richt(...l)};
 F.Z(`w${n}_auge`,{c,n:60,a:[.13*H,(o.kopf||.8)*H,.82*H],b:[.05*H,(o.kopf||.8)*H+.03*H,.68*H],la:[0,(o.kopf||.8)*H,o.kz||0],lb:[0,(o.kopf||.8)*H+.01*H,o.kz||0],f:[46,38],spieler:[0,24],warm:50,hell:o.hell||1.2,da:async()=>{F.d=F.pp(k,0,0,0,1,o.idle||'Idle');await li()},...o.auge});
 F.Z(`w${n}_boss`,{c,n:110,a:[.33*H,.07*H,1.25*H],b:[-.3*H,.1*H,1.5*H],la:[0,.35*H,0],lb:[0,.62*H,0],f:[70,76],spieler:[0,24],warm:50,hell:o.hell||1.15,da:async()=>{F.d=F.pp(k,0,0,0,1,o.idle||'Idle');await li()},vor:i=>{if(i===(o.bei||62))F.d.play(o.schrei,true)},...o.boss});
 F.kampf(`w${n}_kampf`,k,H,c,li,o)};
// Kampf: Kamera hängt hinter der Schulter des Spielers und folgt ihm weich, auch wenn er weggeschleudert wird
F.kampf=(name,k,H,c,li,o={})=>F.Z(name,{c,n:o.nk||150,spieler:[0,.8],warm:20,hp:true,a:[0,0,0],la:[0,0,0],hell:o.hell||1.1,da:async()=>{F.m=await F.mg(o.ch||'aldren',0,0,.8);F.b=F.fe(k,0,o.bz??-6.4,{rot:0});await li?.();const h=g.rig.headPos();F.hs=[h.x,h.z];F.bs=[c[0],c[1]+(o.bz??-6.4)]},
 vor:i=>{const b=F.b.pos||F.b,w=i*.045,X=c[0]+(o.sw||1.5)*Math.sin(w),Z=c[1]+.8+.35*Math.sin(w*1.7);F.ort(X,Z,Math.atan2(X-b.x,Z-b.z));const h={x:X,z:Z},m=(A,x,z,q)=>{A[0]+=(x-A[0])*q;A[1]+=(z-A[1])*q};m(F.hs,h.x,h.z,.2);m(F.bs,b.x,b.z,.12);const [x,z]=F.hs,dx=F.bs[0]-x,dz=F.bs[1]-z;const R=F.m.fig.root;R.position.set(x,F.boden(x,z),z);R.rotation.y=Math.atan2(dx,dz);const Q=o.zauber||['feuerball','lichtblitz','gletscherspeer'],T=o.takt||34;
  if(i>8&&i%T===12)F.m.fig.attack();if(i>8&&i%T===18){const y=F.boden(x,z);F.zauber(Q[Math.floor(i/T)%Q.length],[x+dx*.12,y+1.5,z+dz*.12],[b.x,F.boden(b.x,b.z)+H*.45,b.z],3)}},
 kam:(u,e)=>{const [x,z]=F.hs,dx=F.bs[0]-x,dz=F.bs[1]-z,l=Math.hypot(dx,dz)||1,ux=dx/l,uz=dz/l,s=1.8-.5*e,y=F.boden(x,z);return{pos:[x-ux*3.5-uz*s,y+1.3,z-uz*3.5+ux*s],blick:[x+ux*l*.8-uz*.35,y+Math.max(1.2,H*.46),z+uz*l*.8+ux*.35],fov:o.fk||72}},...o.kampf});
F.Eset=(pre,k,o0={})=>(n,s,o={})=>F.E(pre+n,{c:o0.c||F.c,spell:s,ziel:[0,.8,-1.4],spieler:[0,7.4],da:async()=>F.rudel(k,F.V5),vor:()=>F.halt(),n:70,z:20,a:3,h:9,...o0,...o});
F.gang=(name,P,o={})=>{F.SZ[name]={c:P[0],n:o.n||54,spieler:[0,30],a:[0,0,0],la:[0,0,0],hp:false,...o,da:async()=>{const [a,b]=P,l=Math.hypot(b[0]-a[0],b[1]-a[1]),d=[(b[0]-a[0])/l,(b[1]-a[1])/l];const f=await F.magier(o.ch||'aldren',o.sk||F.SKINS.find(k=>k.char===(o.ch||'aldren')).name,a[0],a[1],Math.atan2(d[0],d[1]),{gr:1,lauf:true});F.g={f,a,d}},vor:i=>{const G=F.g,s=i*(o.v||.062),x=G.a[0]+G.d[0]*s,z=G.a[1]+G.d[1]*s;G.f.fig.root.position.set(x,F.boden(x,z),z);G.p=[x,z]},kam:()=>{const G=F.g,[x,z]=G.p||G.a,h=F.y(x,z),D=G.d,A=3.4;return{pos:[x-D[0]*A,h+(o.h||1.25),z-D[1]*A],blick:[x+D[0]*4,h+(o.bh||1.75),z+D[1]*4],fov:o.fov||66}}}};
return [F.c,!!F.THREE,!!F.richt,Object.keys(g.G.sim.enemies[0]||{}).length]
