const c=[8,-52],Y=0;F.slot=(ids)=>{g.G.slots=ids.map(id=>id?{id,rarity:F.SPELLS[id].goettlich?5:F.SPELLS[id].mythisch?4:3}:null);while(g.G.slots.length<4)g.G.slots.push(null)};
const MU=[[-3,-3],[0,-5],[3,-3],[5,-7],[-5,-8],[1.5,-9],[-2,-11],[4,-12]],hord=(k,L=MU)=>L.map(([x,z])=>F.fe(k,x,z,{rot:0}));F.hord=hord;
// göttliche Zauber: Totale von der Seite/hinten mit Magier
const G=(n,s,ch,o)=>F.Z('d_'+n,{c,n:210,spieler:[0,14],warm:20,hp:true,a:[2.6,.8,12.5],b:[-3.4,1.3,13.5],la:[0,2.2,-4],lb:[0,2.6,-4],f:[78,74],da:async()=>{F.m=await F.mg(ch,0,.2,8.6);hord('mumie')},vor:i=>{F.halt();if(i===8)F.m.fig.attack();if(i===14)F.zz(s,[.4,1.6,8],[0,.6,-5],5)},...o});
G('levi','leviathan','naia');G('knall','urknall','corvin',{n:240});G('baum','weltenbaum','tiko',{n:240,lb:[0,4.4,-4]});G('auge','himmelsauge','kael',{n:200,la:[0,3.4,-5]});G('walh','walhall','aldren',{n:220,la:[0,3.0,-5]});
const E=F.Eset('de_','mumie',{c,da:async()=>hord('mumie'),n:170,fov:84,ziel:[0,1.4,-6]});E('levi','leviathan');E('knall','urknall',{n:200});E('auge','himmelsauge');E('walh','walhall');E('baum','weltenbaum',{n:190});
return Object.keys(F.SZ).filter(k=>/^d/.test(k)).join(' ')
