#!/bin/bash
cd /tmp/claude-0/s/770833075347/scratchpad; export W=1100 H=700 VOR=1
(tools/w2e.sh rw3 ea 5 '' > outh/ea.log 2>&1; tools/w2f.sh rw3 en 6 '' > outh/en.log 2>&1; tools/w1v.sh rw3 wn 2 '' > outh/wn.log 2>&1) &
(tools/w2f.sh rw3 eq 5 'leicht' > outh/eq.log 2>&1; tools/w2f.sh rw3 es 7 '' > outh/es.log 2>&1; tools/w1c.sh rw3 wd 7 '' > outh/wd.log 2>&1) & wait
grep -h "Fehler\|rror\|calls" outh/{ea,en,eq,es,wn,wd}.log
python3 -c "
from PIL import Image
import os
L=['ea_steh','ea_nah','ea_see','ea_loch','en_steh','en_loch','eq_steh','eq_loch','es_steh','es_loch','wn_ufer','wd_steg']
B=Image.new('RGB',(2200,4098))
for i,f in enumerate(L):
  if os.path.exists(f'outh/{f}.png'): B.paste(Image.open(f'outh/{f}.png').convert('RGB'),(i%2*1100,i//2*683))
B.resize((1320,2459)).save('outh/wrund.png')"
