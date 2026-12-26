F.her();let n=0;g.scene.traverse(m=>{if(m.isMesh&&m.renderOrder>=900&&m.material?.type==='ShaderMaterial'&&m.geometry.attributes.position.count>1000){m.layers.mask=0;n++}});
return [n,JSON.stringify(F.SZ.d_flotte.a),String(F.SZ.d_flotte.kam).slice(0,300),F.SZ.d_flotte.c]
