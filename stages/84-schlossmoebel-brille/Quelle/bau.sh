S=/tmp/claude-0/s/770833075347/scratchpad; cd $S; export MESHOPT=$S/mopt/node_modules/meshoptimizer; A=$S/rw_d/v2/assets; set -e; mkdir -p km/aus
node -e "import('$S/rw_d/tools/assets/packen.mjs').then(({lesen})=>require('fs').writeFileSync('$S/km/alt.glb',lesen('$A/mondschloss_mobil.glb')))"
node km/kit_schonend.mjs $A/mondschloss.glb km/n0.glb $(cat km/auftrag0.txt) > km/n0.txt
SCHUTZ=0.03 node km/kit_schonend.mjs $A/mondschloss.glb km/n1.glb $(cat km/auftrag1.txt) > km/n1.txt
for i in 0 1; do node rw_d/tools/assets/glb_pack.mjs km/n$i.glb; done
node - <<'J'
const fs=require('fs'); const b=fs.readFileSync('km/alt.glb'),n=b.readUInt32LE(12),J=JSON.parse(b.subarray(20,20+n)); const weg=new Set(fs.readFileSync('km/namen.txt','utf8').split(' ')); fs.writeFileSync('km/reihe.txt',J.scenes[0].nodes.map(i=>J.nodes[i].name).join(' ')); fs.writeFileSync('km/rest.txt',J.scenes[0].nodes.map(i=>J.nodes[i].name).filter(x=>!weg.has(x)).join(' '));
J
node tools/teilkit.mjs km/alt.glb km/rest.glb $(cat km/rest.txt)
cp km/rest.glb km/neu.glb
for i in 0 1; do node rw_d/tools/assets/kit_dazu.mjs km/neu.glb km/n$i.glb $(tr ' ' '\n' < km/auftrag$i.txt | cut -d: -f1 | sed 's/^/MO_/' | tr '\n' ' '); done
ls -l km/alt.glb km/rest.glb km/n0.glb km/n1.glb km/neu.glb | awk '{print $5,$9}'
