#!/bin/bash
# zeig.sh out cols w h name[:stufe][@dir] ...
cd /tmp/claude-0/s/770833075347/scratchpad; out=$1; cols=$2; w=$3; h=$4; shift 4
python3 - "$@" > bau4/.items.$$.json <<'PY'
import sys,json
it=[]
for a in sys.argv[1:]:
    n,_,d=a.partition('@'); n,_,s=n.partition(':'); o={}
    if '=' in d:
        for p in d.split(';'): k,v=p.split('=',1); o[k]=json.loads(v)
    if n.startswith('alt/'):
        q=n[4:]; K=json.load(open('/tmp/claude-0/s/770833075347/scratchpad/bau4/altkit.json')); o.update(url='/rw2/v2/assets/'+K[q],node=q,name='alt '+q); it.append(o); continue
    P=__import__('os').environ.get('P','MH'); o.update(url=f'/b/stufen/{P}_{n}_{s}.glb' if s else f'/m/Modelle/{P}_{n}.glb',name=a.split('@')[0]); it.append(o)
print(json.dumps(it))
PY
node tools/wiese.cjs bau4/.items.$$.json outh/$out.png $cols $w $h; rm bau4/.items.$$.json
