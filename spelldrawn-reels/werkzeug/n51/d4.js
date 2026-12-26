const L=g.G.layout,H=L.grotte,W=(x,z)=>{const q=H.toW(x,z);return[q[0]??q.x,q[1]??q.z]};
F.hoeh=(p)=>{const [x,z]=W(p[0],p[2]);return[x,H.boden(x,z)+p[1],z]};
F.HO=(name,A,B,f,o={})=>{F.SZ[name]={n:80,hub:1,...o,bau:async()=>{F.kp=null;F.aufraeumen();const m=o.ort||A[A.length>>1],[X,Z]=W(m[0],m[2]);F.ort(X,Z,0);g.rig.dolly.position.y=H.boden(X,Z);F.takt(20);await F.warte(300);F.takt(6);F.ruhe();await o.da?.(W);const pa=F.kurve(A.map(F.hoeh)),pb=F.kurve(B.map(F.hoeh));return u=>{const e=(o.e||F.s3)(u);return{pos:pa(e),blick:pb(e),fov:F.mix(f[0],f[1]??f[0],e),hell:o.hell||.72,...(o.kam?.(u)||{})}}}}};
F.HO('h_ein',[[1.2,1.6,20],[.6,1.5,11],[0,1.4,4]],[[0,2.6,0],[0,2,-3],[0,1.2,-12]],[70,78]);
F.HO('h_gang',[[0,1.5,1],[0,1.5,-8],[.3,1.5,-16]],[[0,1.2,-10],[0,1,-20],[6,.6,-22]],[80,84],{e:u=>u});
F.HO('h_halle',[[17.5,2.2,-22],[22,2.0,-23],[27,1.8,-27]],[[29,2,-21],[31,2.2,-22],[28,2.2,-36]],[82,86]);
F.HO('h_koenigin',[[27.5,1.4,-49],[26.6,1.2,-52]],[[27.5,1.6,-62],[27.5,1.8,-62]],[78,66],{n:160,da:async(W)=>{const [x,z]=W(27.5,-62);const q=W(27.5,-49);const e=F.fe2=F.gegner('skorpionkoenigin',x,z,Math.atan2(q[0]-x,q[1]-z),{hp:9999});F.takt(20)},vor:i=>{}});
return Object.keys(F.SZ).filter(k=>/^h_/.test(k))
