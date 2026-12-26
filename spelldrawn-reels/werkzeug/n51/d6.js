const c=[-6,92],V8=[[-2.6,-3],[2.2,-3.6],[0,-6],[-4.6,-7],[4.6,-7.5],[-1.6,-9.5],[2,-10],[0,-1.2]];
// Mumien brechen aus dem Sand
F.Z('d_mumie',{c:[8,-52],n:120,spieler:[0,8.6],warm:20,boden:true,bodenb:true,a:[.4,.5,5.2],b:[-.3,1.1,6.4],la:[0,.7,-3],lb:[0,1.3,-3],f:[74,70],da:async()=>{F.hx=[]},vor:i=>{const k=[4,12,18,26,32,38,44,8].indexOf(i);if(k>=0)F.hx.push(F.fe('mumie',...V8[k],{rot:0}));if(i<70)F.halt();}});
// Sandgolem
F.bossset('4g','sandgolem',3.4,{c:[8,-52],ch:'sylva',schrei:'Roar',bei:30,zauber:['eissplitter','lichtblitz','gletscherspeer'],licht:[[0xffe0b0,1.3,[2,.9,9]]],boss:{n:100}});
F.bossset(4,'skarabaeus',3.6,{schrei:'Roar',bei:34,licht:[[0xffe0b0,1.3,[2,.9,9]],[0x7fb0ff,.9,[-8,1.2,3]]],ch:'orin',boss:{n:100}});
// Fahrten ohne Reiter
F.FK('d_auf',[[-24,1.0,64],[-23,5,68],[-20,16,76],[-16,30,90]],[[-10,3,40],[-8,6,20],[-6,8,0],[-2,4,-40]],{n:110,fov:u=>70+14*u,ort:[-10,30]});
F.FK('d_pov',[[-10,3.2,78],[-12,4.0,62],[-12,13,46],[-8,17,25],[0,16,0],[6,10,-40],[8.4,16,-72],[8.7,42,-96],[8.7,57,-114],[8.8,52,-134]],null,{n:210,fov:90,bh:-.2,ort:[0,0]});
const LU={d_oase:[[-10,33],30,24,9,7,.4,1.1,4],d_kolosse:[[-86.7,4.5],24,19,3,7,.2,.9,6],d_quelle:[[-58.6,128.8],22,17,3,6,2.4,3.1,2],d_tal:[[-117.6,-78.3],22,17,4,7,.6,1.3,3],d_flotte:[[-133.2,29.4],24,19,3,6,1.2,1.9,5],d_sternwarte:[[130.4,-78.6],24,19,4,8,-1.2,-.5,6],d_schlucht:[[-29.2,-35.6],20,15,3,6,.3,1,5],d_nomaden:[[38.7,-41.6],17,13,2.5,4,.4,1.1,2.4],d_loewin:[[82.5,-119.8],24,18,3,7,-1,-.3,6]};
for(const k in LU)F.luft(k,LU[k],44,{fov:70});
// Wechsel: Magier, Kleider, Besen
const W1=[[60,13,-20],[30,12,-25],[0,12,-30],[-30,13,-28]],W2=[[8,14,-66],[2,12,-30],[-6,11,0],[-10,14,30]],W3=[[-10,20,70],[-12,20,40],[-6,22,10],[4,20,-20],[8,18,-60]];
F.WE('d_zehn',{weg:W2,r:F.CH.map((ch,i)=>({ch,nr:5,skin:i%11})),sicht:'vorn',ab:4.4,kh:-.2,ks:.5,bh:-.1,fov:58});
F.WE('d_raenge',{weg:W1,r:[0,1,2,3,4,5].map(nr=>({ch:'tiko',nr,skin:0})),je:12,sicht:'seite',ab:3.5,kh:.25,ks:0,bh:-.1,fov:60});
F.WE('d_goett',{weg:W1,r:[1,2,3,4,5,6,7,8,9,10].map(k=>({ch:'niva',nr:5,skin:k})),je:10,sicht:'seite',ab:3.3,kh:.2,ks:0,bh:-.15,fov:58});
F.WE('d_kleid',{weg:W2,r:['niva','kael','tiko','sylva'].flatMap(c=>F.skins(c,5,2).slice(0,4)),je:8,sicht:'vorn',ab:4.0,kh:-.1,ks:.4,bh:-.05,fov:56});
// gleiche Einstellung fuer den Weltenwechsel
F.FL('m4_hin',{n:80,weg:W3,r:[{ch:'tiko',nr:5,skin:0}],ab:3.8,kh:.8,ks:0,fov:82,rolle:.2});
F.FL('m4_vor',{n:80,weg:W2,r:[{ch:'tiko',nr:5,skin:0}],kam:'vorn',ab:4.2,kh:-.3,ks:.4,fov:60,bh:-.05,rolle:.2});
// Ich-Sicht: weitere Zauber
F.c=[8,-52];const E=F.Eset('e4_','mumie',{c:[8,-52],spieler:[0,5.5],da:async()=>F.hord('mumie'),fov:84,ziel:[0,1.0,-4]});
E('sonne','sonnenstrahl',{n:80});E('meteor','meteor',{n:84});E('vulkan','vulkan',{n:100});E('klingen','klingenthron',{n:110});E('singul','singularitaet',{n:120});E('fuchs','flammenfuchs',{n:90});
return Object.keys(F.SPELLS).length
