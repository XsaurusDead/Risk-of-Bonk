const c=F.c,L3=()=>{for(const l of [[0xffc890,1.1,[5,1.2,7]],[0x70c0ff,1.0,[-7,1,3]]])F.richt(...l)},Lk=()=>{for(const l of [[0xffe6c4,1.3,[2.5,2.4,9]],[0xbfd4ff,.8,[-6,1.5,6]]])F.richt(...l)};
F.kampf('w3k_kampf','witwe',2.4,c,Lk,{ch:'niva',bz:-3.7,zauber:['gletscherspeer','eislanze','eissplitter']});
F.kampf('w3e_kampf','waechter',3.6,c,L3,{ch:'brann',bz:-4.1});
Object.assign(F.SZ.w3k_auge,{a:[.35,1.0,3.9],b:[.1,.95,3.1],la:[0,.92,.6],lb:[0,.98,.6],f:[46,40],hell:.95});
Object.assign(F.SZ.w3e_auge,{a:[.5,2.75,3.5],b:[.15,2.8,2.7],la:[0,2.72,0],lb:[0,2.78,0],hell:.95});
Object.assign(F.SZ.w3e_boss,{a:[1.2,.6,3.9],b:[-1.1,.7,4.6],la:[0,1.45,0],lb:[0,1.75,0]});
return [F.SZ.w3k_boss.a,F.SZ.w3e_boss.f].join('|')
