#!/bin/bash
# legt fertige Kreaturen der Helfer gepackt in die Spielkopie (neueste Datei je Name) und führt kreaturen.json zusammen
source /tmp/claude-0/s/770833075347/scratchpad/tools/st.sh 2; Z=$S/rw_2/v2/assets/reifkrone; mkdir -p $Z
for n in FrostWolf PolarFox SnowWraith IceScorpion FrostLantern FrostKnight FrostGiant FrostColossus; do
 q=$(ls -t $S/bau2_{wesen,boss}/kreaturen/$n.glb 2>/dev/null | head -1); [ -z "$q" ] && { echo "fehlt $n"; continue; }
 cp $q $Z/$n.glb; cp ${q%.glb}Quest.glb $Z/${n}_mobil.glb; node $RW/tools/assets/glb_pack.mjs $Z/$n.glb $Z/${n}_mobil.glb | cut -c1-120
done
python3 - <<'P'
import json,os
S='/tmp/claude-0/s/770833075347/scratchpad/'; d={}
for h in ('wesen','boss'):
    p=S+f'bau2_{h}/kreaturen.json'
    if os.path.exists(p): d.update(json.load(open(p)))
json.dump(d,open(S+'bau2/kreaturen.json','w')); print({k:{f:v['fassungen'][f]['tri'] for f in v['fassungen']} for k,v in d.items()})
P
