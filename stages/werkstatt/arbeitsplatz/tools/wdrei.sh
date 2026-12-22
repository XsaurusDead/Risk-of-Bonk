#!/bin/bash
# Wasser in allen Ebenen nacheinander, ein Bogen
cd /tmp/claude-0/s/770833075347/scratchpad; export W=1100 H=700
tools/w1c.sh rw3 wd 7 '' > outh/wd.log 2>&1 &
tools/w2.sh rw3 e2 5 '' > outh/e2.log 2>&1 &
tools/w3.sh rw3 e3 5 '' > outh/e3.log 2>&1 &
tools/w4.sh rw3 e4 6 '' > outh/e4.log 2>&1 &
wait; tail -n 2 outh/wd.log outh/e2.log outh/e3.log outh/e4.log
python3 -c "
from PIL import Image
import os
L=['wd_steg','wd_oben','wd_tiere','e2_loch','e3_a','e3_b','e4_ufer','e4_nah']
B=Image.new('RGB',(2200,2720))
for i,f in enumerate(L):
  if os.path.exists(f'outh/{f}.png'): B.paste(Image.open(f'outh/{f}.png').convert('RGB'),(i%2*1100,i//2*680))
B.resize((1650,2040)).save('outh/wdrei.png')"
