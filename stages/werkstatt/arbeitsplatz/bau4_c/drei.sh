#!/bin/bash
# drei.sh out: die drei nachgebesserten Modelle im Browser mit den echten Stoffen (Durchsicht wie im Spiel)
export S=/tmp/claude-0/s/770833075347/scratchpad; source $S/tools/st.sh 4; export BAU=$S/bau4_c B=$S/bau4_c; cd $S; export NODE_PATH=$S/tools/node_modules
python3 - > bau4_c/drei.json <<'PY'
import json
it=[]; f=lambda n,s='',**k: it.append(dict(url=f'/b/stufen/DG_{n}_{s}.glb' if s else f'/m/Modelle/DG_{n}.glb',name=n+(':'+s if s else '')+(' t='+str(k['t']) if 't' in k else ''),boden=0xc9a066,**k))
H=0x4a4034
f('Sandfall',t=0.0); f('Sandfall','pc',t=0.4); f('Sandfall','q',t=0.4); f('Sandfall',t=0.7,zoom=3.6,ziel=[0,1.6,0],dir=[.5,.3,1]); f('Sandfall','pc',t=0.9,zoom=3.6,ziel=[0,11.2,0],dir=[-.6,-.2,1],bg=H); f('Sandfall','pc',t=1.3,bg=H,dir=[-1,.15,-.4])
f('Sandwirbel',t=0.0); f('Sandwirbel',t=0.35,dir=[-1,.4,.3]); f('Sandwirbel','pc',t=0.2,dir=[.2,.3,-1]); f('Sandwirbel','pc',t=0.8,dir=[.6,1.2,.6]); f('Sandwirbel','q',t=0.5); f('Sandwirbel','pc',t=0.5,bg=H,dir=[-.6,.25,-1])
f('Kisten'); f('Kisten',zoom=2.4,dir=[.5,.45,1]); f('Kisten','pc'); f('Kisten','pc',dir=[-.8,.6,-.8]); f('Kisten','q'); f('Kisten','q',dir=[.6,1.0,.5],zoom=1.2)
print(json.dumps(it))
PY
exec tools/schwer.sh bild node bau4_c/www/wiese.cjs $S/bau4_c/drei.json $S/outh/$1.png 6 430 430 2>&1
