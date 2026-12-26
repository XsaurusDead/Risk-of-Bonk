// Tafeln ausblenden
if(!F._taf){F._taf=1;const B=F.bild;F.bild=(k,o)=>{const a=[];if(!k.tafeln)for(const b of Object.values(g.stations.boards))for(const m of Object.values(b||{})){const o=m?.isObject3D?m:m?.root?.isObject3D?m.root:m?.g?.isObject3D?m.g:null;if(o?.visible&&o!==g.scene){o.visible=false;a.push(o)}}for(const p of g.scene.children)if(/schwebetafel|drehtafel|wegweiser/i.test(p.name)&&p.visible){p.visible=false;a.push(p)}try{return B(k,o)}finally{a.forEach(m=>m.visible=true)}}}
F.H=(name,n,geh,P,B,fov,o={})=>{const w=l=>l.length>1?F.kurve(l.map(p=>F.rp(...p))):()=>F.rp(...l[0]);let p,b;F.SZ[name]={n,hub:1,...o,
 bau:async()=>{F.kp=null;F.geh(...geh);F.takt(o.warm||10);await F.warte(250);F.takt(4);p=w(P);b=w(B);await o.da?.();return u=>{const e=(o.e||F.s3)(u);return{pos:p(e),blick:b((o.eb||o.e||F.s3)(u)),fov:F.mix(fov[0],fov[1]??fov[0],e),roll:o.roll?F.mix(o.roll[0],o.roll[1],e):0,raeume:o.r,texte:!!o.texte}}}}};
const h='halle';
F.H('h_globus',90,[h,0,6],[[h,5.0,.45,3.6],[h,3.0,.8,4.6],[h,.5,1.5,5.2]],[[h,0,2.1,0],[h,0,2.4,0]],[76,64]);
F.H('h_kuppel',84,[h,0,6],[[h,1.5,6.4,5.5],[h,2.6,4.2,6],[h,3.2,1.5,6.4]],[[h,0,5.6,-4],[h,0,2.3,0]],[78,68]);
F.H('h_museum',84,['museum',0,-2],[['museum',-1.9,1.3,-1.2],['museum',-.8,1.6,-6],['museum',.3,2.6,-10.5]],[['museum',.6,4.2,-9],['museum',.2,4.2,-13],['museum',0,2.6,-18]],[80,74],{r:['museum']});
F.H('h_salon',84,['salon',0,-2],[['salon',1.2,1.5,-1.4],['salon',.1,1.2,-4.6]],[['salon',-.3,1.1,-8],['salon',-.3,1.0,-8]],[72,58],{r:['salon']});
F.H('h_stern',84,['sternwarte',0,-2],[['sternwarte',2.9,.7,-1.5],['sternwarte',.9,1.1,-3.0],['sternwarte',-1.8,1.5,-3.4]],[['sternwarte',0,2.6,-6.5],['sternwarte',.2,2.1,-6.5]],[80,72],{r:['sternwarte']});
F.H('h_laden',72,['laden',0,-2],[['laden',1.7,1.35,-3.0],['laden',.3,1.35,-4.4]],[['laden',0,1.25,-8.6],['laden',0,1.2,-8.6]],[62,48],{r:['laden']});
F.H('h_stab',72,['stab',0,-2],[['stab',-1.8,1.3,-2.2],['stab',-.2,1.3,-3.6]],[['stab',0,1.25,-7],['stab',0,1.2,-7]],[62,46],{r:['stab']});
F.H('h_garten',72,['garten',0,-2],[['garten',-3.2,.7,-1.2],['garten',.6,1.0,-2.0]],[['garten',0,1.4,-5],['garten',.5,1.6,-7]],[78,70],{r:['garten']});
for(const i of [0,1,2,3])F.H('h_zimmer'+i,40,['zimmer'+i,0,-1],[['zimmer'+i,2.1,1.45,-.8],['zimmer'+i,1.2,1.3,-1.5]],[['zimmer'+i,-1.6,1.0,-5],['zimmer'+i,-1.6,1.0,-5]],[80,74],{r:['zimmer'+i]});
F.H('h_flur',78,['flur',0,-2],[['flur',0,1.2,-1],['flur',0,1.5,-7.5]],[['flur',0,1.5,-13]],[84,70],{r:['flur'],e:u=>u});
F.H('h_fenster',90,['zimmer3',0,-1],[['zimmer3',.3,1.5,-1.7],['zimmer3',-.4,1.5,-2.7]],[['zimmer3',-.95,1.6,-6]],[62,54],{r:['zimmer3'],e:u=>u});
return Object.keys(F.SZ).length
