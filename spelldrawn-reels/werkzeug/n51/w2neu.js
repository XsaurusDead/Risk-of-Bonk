const c=F.c;
F.welt(2,{hin:[[-12,22,70],[-6,20,30],[2,22,-10],[8,26,-50],[11,32,-84]],vor:[[11,30,-84],[6,22,-50],[2,20,-14],[-4,20,22]],held:{ch:'niva',nr:5,skin:4},orte:{burg:[[11,-126],46,36,14,20,.5,1.1,12],kloster:[[-108,-79],28,22,6,10,.8,1.5,6],markt:[[-90,100],24,18,5,8,2.4,3.1,3],tempel:[[130,30],24,18,5,9,-2,-1.3,5],fall:[[-40,102],22,17,4,8,2.6,3.3,6],mammut:[[93,-113],22,17,4,7,-.9,-.2,4],iglu:[[47,-53],18,13,4,6,.2,.9,2.5],turm:[[138,-34],22,17,5,10,-1.8,-1.1,8],schiff:[[71,58],22,17,4,7,-2.5,-1.8,4],hain:[[-84,1],20,15,4,7,.8,1.5,4]}});
F.hinterhalt('h2_eis',['frostwolf','frostwolf','frostritter'],[2,30]);F.hinterhalt('h2_ritter',['frostritter','frostwolf'],[2,30]);
F.riese('w2k','frostriese',4.2,[2,30],{ch:'kael',zauber:['feuerball','meteor','glutpfeil']});F.riese('w2e','koloss',5.0,c,{ch:'brann',zauber:['feuerball','lichtblitz','meteor']});
F.rettung('r2_koop',[2,30],{tot:'kael',held:'sylva'});
const E=F.Eset('e2_','frostwolf',{c:[2,30],spieler:[0,6.4],fov:84,ziel:[0,.8,-3]});
E('vulkan','vulkan',{n:100});E('phoenix','phoenixfunke',{n:90});E('feuerrad','feuerrad',{n:90});E('drache','drachenzorn',{n:170});E('stille','weltenstille',{n:130});E('speer','gletscherspeer',{n:80});
return Object.keys(F.SZ).filter(k=>/2/.test(k)).join(' ')
