const c=F.c;
F.welt(5,{abs:true,hell:1.1,hin:[[2,9,78],[10,10,62],[4,12,48],[-8,13,36],[0,14,22]],vor:[[0,15,24],[-8,13,38],[4,12,50],[8,10,64]],held:{ch:'kael',nr:4,skin:0},orte:{halle:[[0,0],70,48,22,10,.45,-.2,3],insel:[[0,43],20,15,5,9,.6,1.4,2],tor:[[0,68],18,14,4,8,-.6,.2,4]}});
F.hinterhalt('h5_imp',['imp','hound','imp'],c);
F.riese('w5k','glutritter',2.7,c,{ch:'niva',bz:-3.9,zauber:['gletscherspeer','eislanze','eissplitter']});F.riese('w5e','azgor',5.4,c,{ch:'naia',zauber:['wasserstrahl','gletscherspeer','eislanze'],licht:[[0xffc080,1.0,[4,1.2,9]]]});
F.rettung('r5_koop',[c[0],c[1]+6],{tot:'niva',held:'kael'});
const E=F.Eset('e5_','imp',{c,spieler:[0,6.4],fov:84,ziel:[0,.8,-3]});
E('blizzard','blizzard',{n:100});E('lawine','lawine',{n:90});E('levi','leviathan',{n:130});E('mond','blutmond',{n:200,ziel:[0,3.4,-6]});E('walh','walhall',{n:140});E('eis','kristallkranz',{n:90});
F.Z('w5_atem',{c,n:100,a:[2.6,.5,9.4],b:[-1.6,.7,9.0],la:[0,2.6,0],lb:[0,2.8,0],f:[76,72],spieler:[0,24],warm:40,da:async()=>{F.d=F.pp('azgor',0,-2,0,1,'Idle')},vor:i=>{if(i===10)F.d.play('Breath',true)}});
return Object.keys(F.SZ).filter(k=>/5/.test(k)).join(' ')
