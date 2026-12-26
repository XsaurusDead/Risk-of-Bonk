const c=F.c,H=g.G.layout.grotte;
F.HO('g_gang',[[0,1.5,1],[0,1.5,-10],[0,1.5,-23]],[[0,1.2,-10],[0,.9,-22],[0,1.6,-37]],[80,84],{e:u=>u});
F.HO('g_halle',[[0,1.8,-26],[-.8,2.0,-28.4],[-1.8,2.4,-31]],[[0,2.6,-37.5],[0,2.4,-37.5],[.4,2.2,-37.5]],[84,78]);
F.HO('g_koenigin',[[.8,1.5,-66.5],[.5,1.2,-71],[.2,1.0,-74.4]],[[0,1.6,-79.7],[0,1.7,-79.7],[0,2.0,-79.7]],[76,62],{n:160,ort:[0,0,-64],da:async(W)=>{const [x,z]=W(0,-79.7),q=W(0,-66);F.fe2=F.gegner('sporenkoenig',x,z,Math.atan2(q[0]-x,q[1]-z),{hp:9999});F.takt(20)}});
const A=F.SZ.w1k_auge;F.SZ.w1k_auge={...A,a:[1.5,1.2,5.4],b:[.5,1.25,4.6],la:[0,1.5,1.6],lb:[0,1.55,1.6],f:[50,42]};
const L=()=>{for(const l of [[0xffe6c4,1.8,[2.5,2.4,9]],[0xbfd4ff,.9,[-6,1.5,6]]])F.richt(...l)};
F.kampf('w1k_kampf','keiler',1.9,c,L,{ch:'brann',zauber:['feuerball','glutpfeil','lichtblitz'],bz:-3.6});
return 'neu'
