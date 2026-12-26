// Wechsel-Flug: mehrere Reiter an derselben Stelle, je Bild nur einer sichtbar. F.WE(name,{r:[..],weg,sicht:'vorn'|'hinten'|'seite',je:8})
F.WE=(name,o)=>{const N=o.r.length,je=o.je||8;F.FL(name,{n:N*je,vorl:.06,rolle:.25,...o,kam:(u,{p,d,s})=>{const i=Math.min(N-1,Math.floor(u*(N*je-1)/je+1e-6));F.R.forEach((r,k)=>{r.G.visible=k===i});
 const A=o.ab||4,H=o.kh??0,Q=o.ks||0,e=u-.5;let pos,blick=[p[0],p[1]+(o.bh||0),p[2]];
 if(o.sicht==='hinten'){pos=[p[0]-d.x*A+s.x*Q,p[1]+H,p[2]-d.z*A+s.z*Q];blick=[p[0]+d.x*2,p[1]+(o.bh||0),p[2]+d.z*2]}else if(o.sicht==='seite')pos=[p[0]+s.x*A+d.x*(Q-1.2*e),p[1]+H,p[2]+s.z*A+d.z*(Q-1.2*e)];else pos=[p[0]+d.x*A+s.x*(Q+1.4*e),p[1]+H,p[2]+d.z*A+s.z*(Q+1.4*e)];
 return{pos,blick,fov:o.fov||56,hell:o.hell}}})};
F.CH=['niva','tiko','naia','aldren','vesper','kael','sylva','orin','corvin','brann'];
F.skins=(ch,nr=5,sk=0)=>F.SKINS.filter(s=>s.char===ch).map(s=>({ch,sk:s.name,nr,skin:sk}));
// Freie Kamerafahrt ohne Reiter
F.FK=(name,weg,ziel,o={})=>F.FL(name,{weg,r:[],vorl:0,n:90,...o,kam:(()=>{let b;return(u,{p,d})=>{if(!u||!b)b=ziel?F.kurve(ziel.map(([x,h,z])=>[x,F.y(x,z)+h,z])):null;const q=ziel?b(u):[p[0]+d.x*4,p[1]+d.y*4+(o.bh||0),p[2]+d.z*4];return{pos:p,blick:q,fov:typeof o.fov==='function'?o.fov(u):o.fov||74,hell:o.hell}}})()});
return 1
