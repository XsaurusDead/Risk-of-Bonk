const alt={};F.weg=(k)=>{const f={a:m=>m.isMesh&&m.geometry.attributes.position.count===629,b:m=>m.isPoints&&m.geometry.attributes.position.count===355,c:m=>m.isMesh&&[4,27].includes(m.geometry.attributes.position.count)&&m.material.type==='ShaderMaterial'}[k];const L=[];g.scene.traverse(m=>{if((m.name||m.parent?.name||'')==='wueste'&&m.geometry&&m.material?.transparent&&m.visible&&f(m)){L.push(m)}});F.weg_=L.map(m=>m.layers.mask);for(const m of L)m.layers.mask=0;F.wegL=L;return L.length};
F.her=()=>{(F.wegL||[]).forEach((m,i)=>m.layers.mask=F.weg_[i]);F.wegL=[]};
for(const k of 'abc'){const o=F.SZ.d_kolosse;F.SZ['kt_'+k]={...o,hub:1,bau:async()=>{F.her();const K=await F.bau(o);F.n_=F.weg(k);return K}}}
return Object.keys(F.SZ.d_kolosse)
