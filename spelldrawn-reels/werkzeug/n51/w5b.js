const c=F.c,Lk=()=>{for(const l of [[0xffe6c4,1.8,[2.5,2.4,9]],[0xbfd4ff,.9,[-6,1.5,6]]])F.richt(...l)},L5=()=>F.richt(0xffc080,1.0,[4,1.2,9]);
F.kampf('w5k_kampf','glutritter',3.0,c,Lk,{ch:'niva',bz:-2.7,zauber:['gletscherspeer','eislanze','eissplitter']});
F.kampf('w5e_kampf','azgor',5.4,c,L5,{ch:'naia',bz:-7.6,zauber:['wasserstrahl','gletscherspeer','eislanze']});
Object.assign(F.SZ.w5e_auge,{a:[2.2,3.1,8.4],b:[.7,3.3,7.0],la:[0,3.7,2.2],lb:[0,3.8,2.4],f:[50,42]});
Object.assign(F.SZ.w5e_boss,{a:[2.4,.9,8.4],b:[-2.0,1.1,9.8],la:[0,3.0,0],lb:[0,3.0,0],f:[78,74]});
return JSON.stringify(F.SZ.w5e_kampf).slice(0,300)
