const o=[];for(const s of g.G.layout.saele){o.push([s.nr,s.thema,s.name,'tuer',s.px.toFixed(0),s.pz.toFixed(0),'mitte',s.x.toFixed(0),s.z.toFixed(0),'r',s.r].join(' ')+' | '+g.G.layout.saalbauten.filter(b=>b.saal===s.nr&&(b.sx||1)>.6).map(b=>`${b.n}(${(b.x-s.x).toFixed(0)},${(b.z-s.z).toFixed(0)})`).join(' '));
 // Flug durch die Tuer in die Halle
 const n={foerder:'halle',pilz:'pilze',pilze:'pilze'}[s.thema]||s.thema,dx=s.x-s.px,dz=s.z-s.pz,l=Math.hypot(dx,dz),e=[dx/l,dz/l],q=[-e[1],e[0]];
 F.SZ['t3_'+s.nr]={c:[s.x,s.z],n:60,spieler:[0,0],hp:false,warm:20,a:[0,0,0],la:[0,0,0],kam:u=>{const k=u*u*(3-2*u),y=F.y(s.x,s.z),t=1+k*(l*.42),w=1.6-3.2*k;return{pos:[s.px+e[0]*t+q[0]*w,y+3.6+.8*k,s.pz+e[1]*t+q[1]*w],blick:[s.x+e[0]*3,y+2.6,s.z+e[1]*3],fov:72}}}}
return o.join('\n')
