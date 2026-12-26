const H=g.G.layout.grotte,c=F.c,W=(x,z)=>H.toW(x,z);
F.HO('g_koenigin',[[1.7,1.0,-73.2],[.9,1.0,-74.2],[.3,1.15,-75.4]],[[0,1.5,-79.7],[0,1.55,-79.7],[0,2.0,-79.7]],[70,58],{n:160,ort:[0,0,-62],da:async()=>{const [x,z]=W(0,-79.7),q=W(.8,-73);F.d=F.puppe('sporenkoenig',x,z,Math.atan2(q[0]-x,q[1]-z),1,'Idle',H.boden(x,z));const l=F.richt(0xffe0b0,1.6,[0,4,0]);l.position.set(q[0],H.boden(x,z)+5,q[1]);l.target.position.set(x,H.boden(x,z)+1.5,z);g.scene.add(l.target);F.lampen.push(l.target);F.clips=Object.keys(F.d.c.actions)},vor:i=>{if(i===62||i===112)F.d.play(i===62?'Attack':'Attack2',true);if(i===100||i===150)F.d.play('Idle')}});
const A=F.SZ.w1k_auge;F.SZ.w1k_auge={...A,a:[1.6,.85,5.7],b:[.55,.8,5.0],la:[0,1.1,1.4],lb:[0,1.05,1.4],f:[54,46]};
const L=()=>{for(const l of [[0xffe6c4,1.8,[2.5,2.4,9]],[0xbfd4ff,.9,[-6,1.5,6]]])F.richt(...l)};
F.kampf('w1k_kampf','keiler',1.9,c,L,{ch:'brann',zauber:['feuerball','glutpfeil','lichtblitz'],bz:-3.4,fk:60});
const B=F.SZ.w1k_boss;F.SZ.w1k_boss={...B,vor:i=>{if(i===30)F.d.play('Schrei',true)}};
for(const [k,v] of Object.entries({burg:[[-85,-47],40,32,14,18,.9,1.5,8],dorf:[[-59,-103],26,20,7,10,.55,1.2,4],wichtel:[[-121,54],16,12,3,5,1.3,1.95,2.5],muehle:[[40,45],24,18,8,11,.75,1.45,5],baum:[[-52,104],26,20,4,9,.75,1.45,9]}))F.luft('o1_'+k,v,44,{fov:70});
return 'neu'
