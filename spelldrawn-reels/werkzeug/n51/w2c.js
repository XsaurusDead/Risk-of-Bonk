const c=F.c,L=()=>{for(const l of [[0xffe6c4,1.8,[2.5,2.4,9]],[0xbfd4ff,.9,[-6,1.5,6]]])F.richt(...l)};
const O={burg:[[11,-126],50,42,16,20,.3,.62,12],kloster:[[-108,-79],28,23,9,11,1.35,1.8,6],markt:[[-90,100],24,18,5,8,2.4,3.1,3],tempel:[[130,30],23,18,6,9,-1.6,-1.25,5],fall:[[-40,102],21,17,5,8,3.05,3.5,6],iglu:[[47,-53],18,13,4,6,.75,1.25,2.5],turm:[[138,-34],22,17,5,10,-1.8,-1.1,8],schiff:[[71,58],22,17,4,7,-2.05,-1.7,4],hain:[[-84,1],20,15,4,7,1.15,1.6,4],ig1:[[47,-53],19,15,5,6,1.7,2.3,2],ig2:[[47,-53],19,15,5,6,3.1,3.7,2],ig3:[[47,-53],19,15,5,6,4.5,5.1,2]};
for(const [k,v] of Object.entries(O))F.luft('o2_'+k,v,44,{fov:70,hell:1.4});
F.rettung('r2_koop',[1,-29],{tot:'kael',held:'sylva',hell:1.35});
F.riese('w2k','frostriese',4.2,[-26,-28],{ch:'kael',zauber:['feuerball','meteor','glutpfeil'],hell:1.3});
F.riese('w2e','koloss',5.0,[c[0],c[1]-6.4],{ch:'brann',kopf:1.03,zauber:['feuerball','lichtblitz','meteor']});
F.kampf('w2e_kampf','koloss',5.0,c,L,{ch:'brann',zauber:['feuerball','lichtblitz','meteor']});
return F.SZ.o2_burg.hell||'ohne'
