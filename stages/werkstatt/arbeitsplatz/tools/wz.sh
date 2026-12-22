#!/bin/bash
# wz.sh out cols w h Name[:art][@clip=…;t=…;dir=[…];zoom=…] …   art: voll (Standard), pc, q, alt
cd /tmp/claude-0/s/770833075347/scratchpad; out=$1; cols=$2; w=$3; h=$4; shift 4
python3 - "$@" > tools/.w.$out.json <<'PY'
import sys,json,os
it=[]; M=os.environ.get('MU','/m/Modelle/Kreaturen')
for a in sys.argv[1:]:
    n,_,d=a.partition('@'); n,_,s=n.partition(':'); o={'dir':[.75,.28,1]}
    for p in d.split(';') if '=' in d else []:
        k,v=p.split('=',1); o[k]=json.loads(v) if k!='clip' else v
    o['url']={'':f'{M}/{n}.glb','pc':f'/b/kreaturen/{n}.glb','q':f'/b/kreaturen/{n}Quest.glb','alt':f'/rw2/v2/assets/creatures/{n}.glb'}[s]; o['name']=n+' '+(s or 'voll')+' '+o.get('clip',''); it.append(o)
print(json.dumps(it))
PY
node tools/wiese.cjs tools/.w.$out.json outh/$out.png $cols $w $h; rm -f tools/.w.$out.json
