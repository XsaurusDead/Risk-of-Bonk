S=/tmp/claude-0/s/770833075347/scratchpad; cd $S; export MESHOPT=$S/mopt/node_modules/meshoptimizer; L=$1
ALT=$S/km/altfern.bin node rw_d/tools/assets/bildstufen.mjs waehle km/neu_fern.bin $L km/f_0 km/f_1 km/f_2 | tail -1 | cut -c1-300
X="^($(tr ' ' '|' < km/namen.txt))$"; NUR="$X" node rw_d/tools/assets/rueckseiten.mjs km/r_neu.bin km/neu.glb km/neu_fern.bin sl/stand_neu_0q.json sl/stand_mo_0q.json | tail -3
node - <<'J'
// alte Eintraege (unveraenderte Bausteine) + neue zusammenfuehren
import('/tmp/claude-0/s/770833075347/scratchpad/rw_d/tools/assets/packen.mjs').then(({lesen})=>{ const fs=require('fs'); const les=(f)=>{ const B=lesen(f), l=B.readUInt32LE(0); return [JSON.parse(B.subarray(4,4+l)), new Uint16Array(new Uint8Array(B.subarray(4+l)).buffer)]; };
 const K=[], D=[]; let n=0; for (const f of ['km/altrueck2.bin','km/r_neu.bin']) { const [k,d]=les(f); for (const e of k) { const q=e.slice(0,4); for (let i=4;i<e.length;i+=2) { const o=e[i], z=e[i+1]; q.push(n,z); if(z){ D.push(d.slice(o,o+z)); n+=z; } } K.push(q); } }
 const kb=Buffer.from(JSON.stringify(K)), p=(4-kb.length%4)%4, H=Buffer.alloc(4); H.writeUInt32LE(kb.length+p); const alles=new Uint16Array(n); let o=0; for(const d of D){ alles.set(d,o); o+=d.length; } fs.writeFileSync('km/neu_rueck.bin',Buffer.concat([H,kb,Buffer.alloc(p,32),Buffer.from(alles.buffer)])); console.log('Rückseiten',K.length,n/3,fs.statSync('km/neu_rueck.bin').size); });
J
