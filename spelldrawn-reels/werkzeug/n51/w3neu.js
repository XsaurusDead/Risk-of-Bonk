const c=F.c;
F.welt(3,{hin:[[76,3.5,40],[75,4.5,33],[72,5.5,26],[78,5,17]],vor:[[80,5,16],[75,5.5,24],[73,5,32],[76,4,40]],held:{ch:'orin',nr:5,skin:5},orte:{dom:[[76,27],12.5,10,3,5.5,.4,1.4,3.5],pilze:[[76,-43],12.5,10,2.4,4.5,1.6,2.6,2.2],schmiede:[[-74,-8],12.5,10,3,5,-1.4,-.4,3],geister:[[76,-8],12.5,10,2.6,4.6,.2,1.2,2.6],gruft:[[-74,27],12.5,10,2.6,4.6,-.6,.4,2.8],halle:[[-74,-43],12.5,10,3,5,-2,-1,3]}});
F.hinterhalt('h3_kumpel',['kumpel','skorpion','kumpel'],c);
F.riese('w3k','witwe',2.4,c,{kopf:.55,kz:.8,ch:'niva',zauber:['gletscherspeer','eislanze','eissplitter']});F.riese('w3e','waechter',3.6,c,{schrei:'Attack_Totenruf',ch:'brann',licht:[[0xffc890,1.4,[5,1.2,7]],[0x70c0ff,1.0,[-7,1,3]]]});
F.Z('w3k_fall',{c,n:80,boden:true,bodenb:true,a:[.5,.45,4.6],b:[-.4,.5,4.9],la:[0,3.6,0],lb:[0,1.1,0],e:u=>u<.42?0:Math.min(1,(u-.42)/.12),f:[74,70],spieler:[0,24],warm:40,da:async()=>{F.d=F.pp('witwe',0,0,0,1,'Idle');F.dy=F.d.c.root.position.y},vor:i=>{const k=i<34?1:Math.max(0,1-((i-33)/7)**2);F.d.c.root.position.y=F.dy+3.6*k;F.d.c.root.rotation.z=k>0?Math.PI*Math.min(1,k*1.3):0;if(i===46)F.d.play('Roar',true)}});
F.rettung('r3_koop',[c[0],c[1]+4],{tot:'orin',held:'vesper'});
const E=F.Eset('e3_','kumpel',{c,spieler:[0,6.4],fov:84,ziel:[0,.8,-3]});
E('klingen','klingenthron',{n:120});E('prisma','prisma',{n:100});E('strahl','arkanerstrahl',{n:80});E('schreck','schreckgespenst',{n:90});E('salve','arkanesalve',{n:80});E('donner','donnerspeer',{n:80});
return Object.keys(F.SZ).filter(k=>/3/.test(k)).join(' ')
