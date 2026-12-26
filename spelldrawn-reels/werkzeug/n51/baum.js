// Faehigkeitenbaum: Hologramm frei vor die Kamera gestellt, Punkte leuchten der Reihe nach auf; deutsche Tafel bleibt aus
F.KN??=(await import('/v2/js/faehigkeiten.js'));
F.fb=(name,c,o={})=>F.Z(name,{c,yaw:o.yaw||0,n:o.n||150,spieler:[0,9],warm:20,a:[0,1.5,5],b:[0,1.5,5],la:[0,1.5,0],lb:[0,1.5,0],f:[60,60],da:async()=>{const T=g.erf.tree;F.bm={};F.tsO??=T.s;T.s={...F.tsO,frei:()=>99,baum:()=>F.bm,lerne:k=>{F.bm[k.id]=(F.bm[k.id]||0)+1;return true},vr:()=>false};T.verberge(true);T.baue();T.tafel.mesh.material.visible=false;T.auf=0;T.open=false;F.kn=[]},
 vor:i=>{const T=g.erf.tree;if(i===6){T.zeige()}if(i>34&&i%3===0){const K=F.KN.KNOTEN,L=K.map((k,j)=>j).filter(j=>F.KN.kannLernen(F.bm,K[j],99)&&!(F.bm[K[j].id]>0));if(L.length){const j=L[(i*7)%L.length];T.hover=j;T.hit={x:K[j].x,y:K[j].y};T.klick();T.hover=-1;T.hit=null}}}});
// Lage nach jedem Tick: vor der Kamera
if(!F._fbs){F._fbs=1;const s=F.sauber;F.sauber=o=>{s(o);if(o.baumbild)F.fbLage(o.yaw||0)}}
F.fbLage=y=>{const T=g.erf?.tree;if(!T?.da||!T.G.visible)return;T.G.position.set(...F.P(0,1.5,3.95));T.G.quaternion.setFromAxisAngle(new F.THREE.Vector3(0,1,0),y);T.tafel.mesh.visible=false};
F.fb('sk_baum',F.c,{n:160});F.fb('sk_nah',F.c,{n:110});F.SZ.sk_baum.baumbild=F.SZ.sk_nah.baumbild=true;Object.assign(F.SZ.sk_nah,{a:[.12,1.62,4.45],b:[-.1,1.42,4.42],la:[.05,1.56,3.95],lb:[-.05,1.46,3.95]});
return Object.keys(F.SZ).filter(k=>k.startsWith('sk_')).join(' ')
