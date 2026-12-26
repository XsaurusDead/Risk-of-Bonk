// Nahaufnahmen im Schloss (Weltkoordinaten) und Bühnen im Museum
F.HN=(name,n,geh,a,b,la,lb,fov,o={})=>{F.SZ[name]={n,hub:1,...o,bau:async()=>{F.kp=null;F.geh(...geh);F.takt(o.warm||12);await F.warte(250);F.takt(4);return u=>{const e=(o.e||F.s3)(u);return{pos:F.mix(a,b,e),blick:F.mix(la,lb,e),fov:F.mix(fov[0],fov[1]??fov[0],e),raeume:o.r}}}}};
F.HN('h_katze',75,['halle',0,5],[-.55,.42,6.55],[-.75,.4,6.2],[-1.5,.22,5.6],[-1.5,.2,5.6],[44,38]);
F.HN('h_eule',60,['sternwarte',2,-5],[3.4,6.75,-22.6],[3.75,6.75,-22.9],[4.6,6.75,-24],[4.6,6.75,-24],[36,32],{r:['sternwarte']});
F.HN('h_aqua',66,['garten',3,-5],[18.1,6.35,-3.4],[18.6,6.3,-3.5],[18.9,6.2,-4.9],[18.95,6.2,-4.9],[52,48],{r:['garten']});
F.HN('h_orrery',66,['sternwarte',-1,-4],[-1.9,6.2,-15.8],[-2.6,6.5,-15.3],[-3.7,6.5,-17.5],[-3.7,6.5,-17.5],[66,60],{r:['sternwarte']});
F.HN('h_schnee',60,['halle',0,8],[.15,.95,10.0],[.12,.88,9.75],[.1,.75,9.2],[.1,.75,9.2],[40,34]);
for(let k=1;k<=5;k++){const i=k-1;F.SZ['h_b'+k]={n:80,hub:1,bau:async()=>{F.kp=null;const M=g.hub.museum,s=M.buehnen[i],L=(x,y,z)=>{const v=F.V(x,y,z).applyMatrix4(s.g.matrixWorld);return[v.x,v.y,v.z]};const q=L(0,0,3.6);F.geh('museum',0,-8);g.rig.teleport(q[0],q[2],0,g.G.layout||g.hubLayout,0);
 for(let t=0;t<120&&!(s.stand==='da'&&!s.hoch.length);t++){F.takt(2);await F.warte(120)}s.k=0;s.ziel=0;s.figuren.forEach(w=>w.naechste=.9);return u=>{const e=u*u*(3-2*u);return{pos:L(...F.mix([.35,.55,5.0],[.1,.75,3.3],e)),blick:L(...F.mix([0,1.75,0],[0,1.75,-1.8],e)),fov:F.mix(72,66,e),raeume:['museum']}}}}}
return Object.keys(F.SZ).length
