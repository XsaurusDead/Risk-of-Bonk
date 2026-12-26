// Ich-Sicht: Rune mit der Maus ziehen, das Spiel erkennt sie und zaubert selbst
F.blicke=(x,y,z)=>{const h=g.rig.headPos(),dx=x-h.x,dz=z-h.z;g.rig.dolly.rotation.y=Math.atan2(-dx,-dz);F.cam.rotation.set(Math.atan2(y-h.y,Math.hypot(dx,dz)),0,0);g.rig.dolly.updateMatrixWorld(true)};
F.pfad=(id,n)=>{let p=RU(id);const L=[0];for(let i=1;i<p.length;i++)L.push(L[i-1]+Math.hypot(p[i][0]-p[i-1][0],p[i][1]-p[i-1][1]));const o=[];for(let k=0;k<n;k++){let u=k/(n-1);u=u*u*(3-2*u)*0.5+u*0.5;const s=u*L.at(-1);let i=1;while(i<L.length-1&&L[i]<s)i++;const t=(s-L[i-1])/(L[i]-L[i-1]||1);o.push([p[i-1][0]+(p[i][0]-p[i-1][0])*t,p[i-1][1]+(p[i][1]-p[i-1][1])*t])}return o};
const RU=(id)=>{const r=F.RUNES[id];const p=r.pts.map(q=>[...q]);if(r.closed)p.push([...p[0]]);return p};
F.slot=(ids)=>{g.G.slots=ids.map(id=>id?{id,rarity:3}:null);while(g.G.slots.length<4)g.G.slots.push(null)};
// Ablauf: ab Bild a wird n Bilder gezeichnet, dann h Bilder gehalten, dann gewirkt. alle Bilder zurück (oder nur jedes k-te)
F.ego=(o)=>{const r=[],{rune,a=6,n=20,h=12,ges=60,k=1,mitte=[540,820],gr=430,fov=78}=o;const P=F.pfad(rune,n);F.cam.fov=fov;F.cam.updateProjectionMatrix();const zust=[];
  const maus=(q)=>{g.rig.mouse.x=mitte[0]+(q[0]-.5)*gr;g.rig.mouse.y=mitte[1]-(q[1]-.5)*gr};
  for(let i=0;i<ges;i++){g.G.cds={};
    if(i<a)maus(P[0]);if(i===a){maus(P[0]);g.casting.begin()}
    if(i>=a&&i<a+n)maus(P[i-a]);if(i===a+n+h){g.rig.mouse.x=540;g.rig.mouse.y=o.zielY??820;}if(i===a+n+h+1){zust.push(g.casting.state);g.casting.end()}
    o.jedes?.(i);F.takt(1);if(i%k===0)r.push(F.bild({ego:true,fov,hell:o.hell},{q:o.q||.9}))}
  F.zust=zust;return r};
return 1
