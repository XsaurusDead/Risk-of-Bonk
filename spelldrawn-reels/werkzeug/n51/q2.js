const S=F.SPELLS,o={};for(const [k,v] of Object.entries(S))(o[v.rarity??v.rar??'?']??=[]).push(k+(v.el?':'+v.el:''));
const sk={};for(const s of F.SKINS)(sk[s.char]??=[]).push(s.name);
const {creatures}=await import('/v2/js/assets.js').catch(()=>({}));
return {o,sk,F:Object.keys(F).join(' '),def:Object.keys(g.G.sim.L?.mobs||g.G.sim.defs||{}).join(' '),bes:await import('/v2/js/besenbild.js').then(m=>Object.keys(m))}
