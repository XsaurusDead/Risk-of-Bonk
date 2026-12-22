import { lies, netzteil } from '../rw_5/tools/assets/glb_lesen.mjs';
const G=lies(process.argv[2]),{J}=G; 
for(const t of J.scenes[0].nodes){ const N=J.nodes[t]; const L=[]; (function geh(i){const q=J.nodes[i]; if(q.mesh!==undefined) for(const p of J.meshes[q.mesh].primitives){ const x=netzteil(G,p); const lo=[1e9,1e9,1e9],hi=[-1e9,-1e9,-1e9]; x.P.forEach((v,k)=>{lo[k%3]=Math.min(lo[k%3],v);hi[k%3]=Math.max(hi[k%3],v)}); L.push([J.materials[p.material]?.name,x.I.length/3,lo,hi,q.translation]); } (q.children||[]).forEach(geh)})(t);
 const lo=[1e9,1e9,1e9],hi=[-1e9,-1e9,-1e9]; let n=0; for(const l of L){n+=l[1];for(let k=0;k<3;k++){lo[k]=Math.min(lo[k],l[2][k]);hi[k]=Math.max(hi[k],l[3][k])}} const r=v=>v.map(x=>+x.toFixed(2));
 console.log(N.name,n,JSON.stringify(r(lo)),JSON.stringify(r(hi)),process.env.V?'\n    '+L.map(l=>l[0]+' '+l[1]+' '+JSON.stringify(r(l[2]))+JSON.stringify(r(l[3]))).join('\n    '):''); }
