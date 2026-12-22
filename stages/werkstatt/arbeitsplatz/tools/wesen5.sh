#!/bin/bash
# wesen5.sh – Kreaturen der Helferordner in bau5 und in die Spielkopie übernehmen
cd /tmp/claude-0/s/770833075347/scratchpad; source tools/st.sh 5; mkdir -p $BAU/kreaturen $RW/v2/assets/$K
for d in bau5_imp bau5_auge; do cp -u $d/kreaturen/*.glb $BAU/kreaturen/; done
for f in $BAU/kreaturen/*Quest.glb; do n=$(basename $f Quest.glb); cp $BAU/kreaturen/$n.glb $RW/v2/assets/$K/$n.glb; cp $f $RW/v2/assets/$K/${n}_mobil.glb; done; ls -la $RW/v2/assets/$K | awk '{print $5,$9}'
python3 - <<'P'
import json,glob,os
o={}
for d in ('bau5_imp','bau5_auge'):
    p=f'{d}/kreaturen.json'
    if os.path.exists(p): o.update(json.load(open(p)))
json.dump(o,open('bau5/kreaturen.json','w'),ensure_ascii=False,indent=1); print(list(o))
P
