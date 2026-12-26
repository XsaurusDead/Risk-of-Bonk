// gehen.js: Weg g<EB> und Flug l<EB> aus den Wegedaten der laufenden Ebene. F.EB muss gesetzt sein. Braucht wa.js (F.gang) und luft.js.
{const L=g.G.layout,n=F.EB,D=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]),frei=(a,b)=>{const l=D(a,b);for(let s=0;s<l;s+=.4){const x=a[0]+(b[0]-a[0])*s/l,z=a[1]+(b[1]-a[1])*s/l;if(L.col?.nah?.(x,z,.55))return false}return Math.abs(F.boden(a[0],a[1])-F.boden(b[0],b[1]))<1.6};
let P=[];if(L.paths)for(const p of L.paths)for(let i=0;i+1<p.length;i++)P.push([p[i],p[i+1]]);
if(n===3){const m=L.maze.path||[];for(let i=0;i+1<m.length;i++)P.push([[L.nodes[m[i]].x,L.nodes[m[i]].z],[L.nodes[m[i+1]].x,L.nodes[m[i+1]].z]])}
if(n===5){const s=L.start;P=[[[s.x,s.z-1],[s.x,s.z-16]],[[0,24],[0,8]]]}
const K=[];for(const [a,b] of P){const l=D(a,b),u=[(b[0]-a[0])/l,(b[1]-a[1])/l];for(let s=1;s+7<l||s===1;s+=5){const p=[a[0]+u[0]*s,a[1]+u[1]*s],e=Math.min(9,l-s),q=[p[0]+u[0]*e,p[1]+u[1]*e];if(e>3.5&&frei([p[0]-u[0]*3,p[1]-u[1]*3],q))K.push([p,q])}}
F.wege=K;const W=F.wahl?.[n]||[0,Math.floor(K.length/3),Math.floor(K.length*2/3),K.length-1];
const H={2:'niva',3:'brann',4:'orin',5:'kael'}[n];W.forEach((i,j)=>{if(K[i])F.gang(j?`g${n}_${j}`:`g${n}`,K[i],{ch:H,ab:3.6,seit:.7,h:n===3?1.15:1.3,n:80,hell:n===3?1.25:1.1})});
return [n,P.length,K.length,W,K.slice(0,3).map(k=>k.flat().map(v=>+v.toFixed(1)).join(','))]}
