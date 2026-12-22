#!/bin/bash
# zeig2.sh out spalten b h Name[:stufe][@…] | alt/RF_Name | alt/NZ_Name  – Kontaktbogen für Reifkrone
source /tmp/claude-0/s/770833075347/scratchpad/tools/st.sh 2; cd $S; out=$1; cols=$2; w=$3; h=$4; shift 4
python3 - "$@" > $BAU/.items.$$.json <<'PY'
import sys,json
it=[]
for a in sys.argv[1:]:
    n,_,d=a.partition('@'); n,_,s=n.partition(':'); o={}
    if '=' in d:
        for p in d.split(';'): k,v=p.split('=',1); o[k]=json.loads(v)
    if n.startswith('alt/'):
        q=n[4:]; o.update(url='/rw2/v2/assets/'+('nordlicht/'+q+'.glb' if q.startswith('NZ_') else 'raureif.glb'),node=q,name='alt '+q); it.append(o); continue
    o.update(url=f'/b/stufen/RK_{n}_{s}.glb' if s else f'/m/Modelle/RK_{n}.glb',name=a.split('@')[0]); it.append(o)
print(json.dumps(it))
PY
tools/schwer.sh bild node tools/wiese.cjs $BAU/.items.$$.json outh/$out.png $cols $w $h; rm $BAU/.items.$$.json
