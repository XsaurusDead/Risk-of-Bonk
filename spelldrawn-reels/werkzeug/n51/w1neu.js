const c=F.c,B=[15,33];
F.welt(1,{hin:[[42,22,70],[20,20,40],[-10,18,12],[-40,20,-14],[-66,24,-34]],vor:[[-62,24,-36],[-30,19,-12],[0,17,14],[26,20,40]],orte:{burg:[[-85,-47],40,32,14,18,.6,1.2,8],see:[[93,70],26,20,5,9,-2.4,-1.7,2],dorf:[[-59,-103],26,20,7,10,.8,1.5,4],tempel:[[-131,-13],24,18,4,8,1.0,1.7,5],baum:[[-52,104],26,20,4,9,.4,1.1,9],aqua:[[40,-115],28,22,5,9,.2,.9,7],riesen:[[122,14],20,15,3,6,-1.2,-.5,4],wichtel:[[-121,54],16,12,3,5,1.0,1.7,2.5],feen:[[-24,132],16,12,3,5,2.2,2.9,2.5],muehle:[[40,45],24,18,6,9,.2,.9,5]}});
F.hinterhalt('h1_ranken',['wolf','wolf','spider'],c);F.hinterhalt('h1_schlange',['snake','spider'],c);
F.riese('w1k','keiler',1.9,c,{kopf:.62,kz:.5,ch:'brann',zauber:['feuerball','glutpfeil','lichtblitz']});
F.riese('w1e','orc',3.4,c,{schrei:'Schrei',ch:'kael',zauber:['feuerball','meteor','glutpfeil']});
F.rettung('r1_koop',[c[0]+2,c[1]+2]);
const E=F.Eset('e1_','wolf',{c,spieler:[0,6.4],da:async()=>{const R=F.rudel('wolf',[[-2.2,-1.5],[1,-2.5],[3.6,-1],[-4.5,-4],[0,-6],[4.6,-5.5]]);const P=R.map(e=>[e.x,e.z,e.rot]);for(let i=0;i<36;i++){F.takt(1);R.forEach((e,j)=>{[e.x,e.z,e.rot]=P[j]})}},fov:84,ziel:[0,.8,-3]});
E('pilz','pilzring',{n:90});E('hueter','baumhueter',{n:120});E('dornen','dornenranken',{n:90});E('welt','weltenbaum',{n:140});E('sturm','wirbelsturm',{n:100});E('raben','rabenschwarm',{n:100});E('kette','kettenblitz',{n:80});
// Moosgrotte: gleiche Hoehlenhilfe wie in der Wueste
return Object.keys(F.SZ).filter(k=>/1/.test(k)).join(' ')
