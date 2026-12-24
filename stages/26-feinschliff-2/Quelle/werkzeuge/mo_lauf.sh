#!/bin/bash
# mo_lauf.sh – Schloss: volle Modelle neu, Bezugsbilder, Messreihe
S=/tmp/claude-0/s/770833075347/scratchpad; cd $S; [ -z "$OHNEVOLL" ] && python3 tools/mo_voll.py > treu/mo_voll2.log 2>/dev/null; cd rw_w; N=$(python3 - <<'P'
import json,struct
b=open('/tmp/claude-0/s/770833075347/scratchpad/rw_w/v2/assets/mondschloss.glb','rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); print(' '.join(j['nodes'][i]['name'] for i in j['scenes'][0]['nodes']))
P
); (node --max-old-space-size=5000 tools/assets/voll_kit.mjs $S/pcp/V_MO.glb v2/assets/mondschloss.glb $S/mo_voll $N | tail -1 & MOD=$S/mo_voll bash $S/tools/treuvoll.sh MO mondschloss ../mondschloss | tail -1; wait); cd $S
(node tools/treue.cjs $S/rw_24 MO $S/treu/p_MO $S/treu/MO_kisten.json "" >/dev/null & node tools/treue.cjs $S/rw_24 MO $S/treu/q_MO $S/treu/MO_kisten.json "mondschloss_mobil+mondschloss_mobil_plus" > /dev/null & wait); TAB=_tab python3 tools/treu.py MO - pcneu=p_MO qneu=q_MO | cut -c1-600; bash tools/treurund.sh "MO" ""; echo LAUF FERTIG
