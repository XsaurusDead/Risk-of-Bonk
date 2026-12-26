// Schloss: neue Raeume, Besensaal, Kleiderreihe
const h='halle',H=(n,l,g,P,B,f,o)=>F.H(n,l,g,P,B,f,o);
H('k_besen',90,['besen',0,-2],[['besen',3.7,1.1,-.9],['besen',2.6,1.5,-1.1],['besen',1.4,1.7,-1.0]],[['besen',-.2,1.9,-5.4],['besen',0,2.0,-5.4]],[80,72],{r:['besen']});
H('k_ruhm',70,['ruhm',0,-2],[['ruhm',-1.8,1.2,-1.6],['ruhm',.2,1.6,-4]],[['ruhm',0,1.6,-7.5],['ruhm',0,1.6,-8]],[78,68],{r:['ruhm']});
H('k_uebung',70,['uebung',0,-2],[['uebung',1.8,1.1,-1.6],['uebung',-.4,1.4,-4]],[['uebung',0,1.4,-8],['uebung',0,1.4,-9]],[78,68],{r:['uebung']});
H('k_kostuem',70,['kostuem',0,-2],[['kostuem',-1.9,1.2,-1.8],['kostuem',.4,1.4,-3.6]],[['kostuem',0,1.3,-7],['kostuem',0,1.3,-7]],[74,62],{r:['kostuem']});
return Object.keys(F.SZ).filter(k=>k.startsWith('k_')).join(' ')
