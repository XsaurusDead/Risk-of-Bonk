const R=process.argv[2]; const m=await import(`/tmp/claude-0/s/770833075347/scratchpad/${R}/v2/js/layout2.js`); console.log(Object.keys(m).join(' '));
const f=m.makeLayout2||m.layout2||m.makeLayout||m.default; const L=f(+process.argv[3]||7); const p=L.lake,x=p.x+p.r+3,z=p.z+2; console.log(p.x,p.z,p.r,x,z);
for(const t of L.trees){const d=Math.hypot(t.x-x,t.z-z); if(d<7)console.log(JSON.stringify(t),d.toFixed(2))}
