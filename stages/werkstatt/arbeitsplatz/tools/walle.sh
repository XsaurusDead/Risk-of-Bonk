#!/bin/bash
# Wasser in allen Ebenen, höchstens zwei Browser von mir gleichzeitig
cd /tmp/claude-0/s/770833075347/scratchpad; export W=1100 H=700
(tools/w1c.sh rw3 wd 7 '' > outh/wd.log 2>&1; tools/w1v.sh rw3 wq 7 'leicht' > outh/wq.log 2>&1) &
(tools/w2.sh rw3 e2 5 '' > outh/e2.log 2>&1; tools/w3.sh rw3 e3 5 '' > outh/e3.log 2>&1; tools/w4.sh rw3 e4 6 '' > outh/e4.log 2>&1; tools/w1v.sh rw3 wn 2 '' > outh/wn.log 2>&1) &
wait; grep -h "calls\|Fehler\|crash" outh/{wd,wq,e2,e3,e4,wn}.log
python3 -c "
from PIL import Image
import os
L=['wd_steg','wd_gegen','wd_oben','wd_tiere','e2_loch','e3_b','e4_ufer','e4_nah','wn_ufer','wn_oben','wq_ufer','wq_oben']
B=Image.new('RGB',(2200,680*6))
for i,f in enumerate(L):
  if os.path.exists(f'outh/{f}.png'): B.paste(Image.open(f'outh/{f}.png').convert('RGB'),(i%2*1100,i//2*680))
B.resize((1320,2448)).save('outh/walle.png')"
