#!/bin/bash
# helfer5.sh <Kürzel> – eigener Arbeitsordner für einen Helfer: st5_<kz> spiegelt die Stage, enthält aber nur m_<kz>*.py und k_<kz>*.py (echte Dateien liegen in der Stage)
S=/tmp/claude-0/s/770833075347/scratchpad; M=/home/user/Risk-of-Bonk/stages/5-glutthron; Z=$S/st5_$1; mkdir -p $Z/Quelle $S/bau5_$1 $M/Modelle/Kreaturen
for d in Texturen Modelle; do ln -sfn $M/$d $Z/$d; done
for f in stage.py formen.py glutmuster.py drachen.py alt; do ln -sfn $M/Quelle/$f $Z/Quelle/$f; done
for f in $M/Quelle/[mk]_$1*.py; do [ -e "$f" ] && ln -sfn $f $Z/Quelle/$(basename $f); done
echo $Z
