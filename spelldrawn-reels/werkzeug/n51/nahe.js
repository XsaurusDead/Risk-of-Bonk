const L=g.G.layout,P={dom:[76,27],pilze:[76,-43],schmiede:[-74,-8],geister:[76,-8],gruft:[-74,27],halle:[-74,-43]},o=[];
const f=(a,n)=>(a||[]).map(b=>({n:(b.art||b.typ||b.name||b.k||b.kind||n),x:b.x??b[0],z:b.z??b[1],r:b.r??b.w??b.s,h:b.h??b.hoehe}));
const A=[...f(L.saalbauten,'saal'),...f(L.bauten,'bau')];
for(const k in P){const[x,z]=P[k];o.push(k+': '+A.filter(b=>Math.hypot(b.x-x,b.z-z)<17).map(b=>`${b.n}(${(b.x-x).toFixed(0)},${(b.z-z).toFixed(0)}${b.r?' r'+(+b.r).toFixed(1):''}${b.h?' h'+(+b.h).toFixed(0):''})`).join(' '))}
o.push(JSON.stringify(L.saalbauten[0]).slice(0,300));o.push(JSON.stringify(L.saele[0]).slice(0,300));return o.join('\n')
