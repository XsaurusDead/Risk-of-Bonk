F.slot=(ids)=>{g.G.slots=ids.map(id=>id?{id,rarity:F.SPELLS[id].goettlich?5:F.SPELLS[id].mythisch?4:3}:null);while(g.G.slots.length<4)g.G.slots.push(null)};
// welten.js: gleiche Bausteine fuer jede Welt. F.welt(n,{hin,vor,crew,orte,mob,c,mini,boss})
const V8=[[-1.5,.6],[1.3,-.4],[0,-2.4],[-2.9,-2.6],[2.9,-3],[-1.4,-5],[1.7,-5.6],[.2,2.0]];
F.hinterhalt=(name,mob,c,o={})=>F.Z(name,{c,yaw:o.yaw||0,n:o.n||110,spieler:[0,7.6],warm:20,boden:true,bodenb:true,a:[.3,.5,4.9],b:[-.3,.9,5.5],la:[0,.6,-2],lb:[0,1.1,-2],f:[76,72],hell:o.hell,vor:i=>{const k=[3,9,15,21,27,33,39,45].indexOf(i);if(k>=0){const m=[].concat(mob);F.fe(m[k%m.length],...V8[k],{rot:0})}}});
F.riese=(n,k,H,c,o={})=>{const L=o.licht||[[0xffe6c4,1.8,[2.5,2.4,9]],[0xbfd4ff,.9,[-6,1.5,6]]],li=()=>{for(const l of L)F.richt(...l)};
 F.Z(`${n}_auge`,{c,yaw:o.yaw||0,n:60,boden:true,bodenb:true,a:[.15*H,(o.kopf||.9)*H,.85*H],b:[.05*H,(o.kopf||.9)*H+.03,.68*H],la:[0,(o.kopf||.9)*H,o.kz||0],lb:[0,(o.kopf||.9)*H,o.kz||0],f:[46,38],spieler:[0,24],warm:50,hell:o.hell||1.15,da:async()=>{F.d=F.pp(k,0,0,0,1,'Idle');li()}});
 F.Z(`${n}_boss`,{c,yaw:o.yaw||0,n:100,boden:true,bodenb:true,a:[.4*H,.2*H,1.3*H],b:[-.36*H,.24*H,1.55*H],la:[0,.42*H,0],lb:[0,.6*H,0],f:[72,78],spieler:[0,24],warm:50,hell:o.hell||1.15,da:async()=>{F.d=F.pp(k,0,0,0,1,'Idle');li()},vor:i=>{if(i===30)F.d.play(o.schrei||'Roar',true)}});
 F.kampf(`${n}_kampf`,k,H,c,li,o)};
F.crew=[{ch:'kael',nr:4,skin:0},{ch:'niva',nr:5,skin:2,seit:2.6,vor:-1.6,hoch:.4},{ch:'naia',nr:3,skin:9,seit:-2.5,vor:-1.2,hoch:-.3},{ch:'sylva',nr:4,skin:5,seit:.6,vor:-3.4,hoch:1.3}];
F.welt=(n,o)=>{const T=[{ch:'tiko',nr:5,skin:0}];
 if(o.hin)F.FL(`m${n}_hin`,{n:80,weg:o.hin,r:T,ab:3.8,kh:.8,ks:0,fov:82,rolle:.2,hell:o.hell,abs:o.abs});
 if(o.vor)F.FL(`m${n}_vor`,{n:80,weg:o.vor,r:T,kam:'vorn',ab:u=>6.3-1.2*u,kh:u=>-.45+.3*u,ks:u=>1.7-2.3*u,fov:60,bh:-.1,rolle:.2,hell:o.hell,abs:o.abs});
 if(o.hin)F.FL(`m${n}_crew`,{n:110,weg:o.hin,r:F.crew,ab:u=>8-1.6*u,kh:1.6,ks:u=>2.6-5*u,fov:76,bh:.6,hell:o.hell,abs:o.abs});
 if(o.vor)F.FL(`m${n}_solo`,{n:80,weg:o.vor,r:[o.held||{ch:'niva',nr:5,skin:4}],kam:(u,{p,d,s})=>({pos:[p[0]+s.x*3.5+d.x*(1.6-3*u),p[1]+.3,p[2]+s.z*3.5+d.z*(1.6-3*u)],blick:[p[0]-d.x*.2,p[1]-.1,p[2]-d.z*.2],fov:60,hell:o.hell}),abs:o.abs});
 for(const k in o.orte||{})F.luft(`o${n}_${k}`,o.orte[k],44,{fov:70});
 return Object.keys(F.SZ).length};
// Wiederkehr: einer liegt, der Freund kniet sich in den Kreis; nach 3 s Lichtsaeule
F.rettung=(name,c,o={})=>F.Z(name,{c,yaw:o.yaw||0,n:200,spieler:[0,16],warm:20,boden:true,bodenb:true,a:o.a||[3.6,1.2,3.4],b:o.b||[-1.6,1.0,3.9],la:[0,.9,0],lb:[0,1.15,0],f:[62,56],hell:o.hell,da:async()=>{F.o1=await F.mg(o.tot||'tiko',0,0,0,0);F.o2=await F.mg(o.held||'niva',0,-1.5,.5,Math.PI/2);F.fr=0;for(const q of g.G.view.wieder.L)q.id=null;F.o1.fig.tot(true);F.takt(34)},
 vor:i=>{const w=g.G.view.wieder,A=F.PB(0,1.5,0),B=F.PB(-1.5,1.5,.5),auf=i>=140;if(i===140)F.o1.fig.tot(false);if(i===150)F.o1.fig.zeige?.('Jubel')||F.o1.fig.attack();w.update(1/30,[{id:7,x:A[0],y:A[1],z:A[2],lebt:auf,kx:A[0],kz:A[2],kw:(o.yaw||0)},{id:8,x:B[0],y:B[1],z:B[2],lebt:i>18}])}});
return 1
