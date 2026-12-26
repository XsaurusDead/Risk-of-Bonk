// Magier im Schloss: Sternwarte (y=5), Kamera schaut leicht hoch in die Kuppel. m_<name> und Skins s_<i>
{const R='sternwarte';const base=(name,ch,sk,n,o={})=>{F.SZ[name]={n,hub:1,bau:async()=>{F.kp=null;for(const f of F.figs)f.fig.dispose();F.figs=[];F.geh(R,-3.5,-1.2);const q=F.rp(R,0,0,-3.4),c=F.rp(R,0,0,0);const d=[c[0]-q[0],c[2]-q[2]],l=Math.hypot(...d),D=[d[0]/l,d[1]/l],yaw=Math.atan2(D[0],D[1]);const S=[-D[1],D[0]];
 F.m=await F.magier(ch,sk||F.SKINS.find(k=>k.char===ch).name,q[0],q[2],yaw,{gr:1,y:q[1]});F.takt(26);await F.warte(250);F.takt(4);const P=(s,h,v)=>[q[0]+S[0]*s+D[0]*v,q[1]+h,q[2]+S[1]*s+D[1]*v];
 return u=>{const e=u;return{pos:P(o.s0??-.75,o.h0??.75,o.v0??2.55,e).map((v,i)=>v+(P(o.s1??.55,o.h1??.95,o.v1??2.35)[i]-v)*e),blick:P(0,o.b??1.18,0),fov:o.fov||50,raeume:[R],hell:o.hell||1.15}}},vor:i=>{if(i===(o.bei??8))F.m.fig[o.tat||'attack']()}}};
 F.CH=['aldren','kael','niva','sylva','orin','vesper','corvin','naia','tiko','brann'];for(const c of F.CH)base('m_'+c,c,null,c==='vesper'||c==='kael'||c==='niva'?84:40);
 const sk=F.SKINS.filter(k=>k.char==='tiko');F.sk=sk.map(s=>s.name);sk.slice(0,10).forEach((s,i)=>base('s_'+i,'tiko',s.name,30,{s0:-.05,s1:.05,v0:2.5,v1:2.4,bei:99}))}
return [Object.keys(F.SZ).length,F.sk]
