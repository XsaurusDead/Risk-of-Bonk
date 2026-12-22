// node glbinfo.cjs datei.glb  -> Namen, Dreiecke, Stoffe, Maße je oberstem Knoten
const fs=require('fs');
for(const f of process.argv.slice(2)){ const b=fs.readFileSync(f), n=b.readUInt32LE(12), j=JSON.parse(b.slice(20,20+n)); const S=j.scenes[j.scene||0].nodes; const tri=i=>{ const N=j.nodes[i]; let t=0,m=new Set(); if(N.mesh!=null) for(const p of j.meshes[N.mesh].primitives){ t+=(p.indices!=null?j.accessors[p.indices].count:j.accessors[p.attributes.POSITION].count)/3; m.add(j.materials?.[p.material]?.name); } for(const c of N.children||[]){ const [a,q]=tri(c); t+=a; q.forEach(x=>m.add(x)); } return [t,m]; };
 console.log('##',f.split('/').pop(),'ext',(j.extensionsUsed||[]).join(','),'Knoten',S.length,'Stoffe',(j.materials||[]).length,'Bilder',(j.images||[]).map(i=>i.name||i.mimeType).join(',').slice(0,200),'Anim',(j.animations||[]).length);
 if(process.env.V) for(const i of S){ const [t,m]=tri(i); console.log('  ',j.nodes[i].name,t,[...m].join('|')); } }
