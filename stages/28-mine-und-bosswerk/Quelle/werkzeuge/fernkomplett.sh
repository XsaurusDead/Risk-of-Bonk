#!/bin/bash
# fernkomplett.sh <PFX> <kit> <q|p> "<a1 f1 a2 f2 az fz>" <D1> <D2> <Lambda> – nach einer Kit-Änderung: Grundfassung, Bezugsbild, sechs Einstellungen, Auswahl
S=/tmp/claude-0/s/770833075347/scratchpad; cd $S; X=$1 k=$2 t=$3; m=""; n=pn_; [ $t = q ] && m=_mobil n=qn_; kl=; [ $t = p ] && kl=1
for z in "" _plus; do [ -n "$NURPLUS" ] && [ -z "$z" ] && continue; KLUMPEN=$kl bash tools/fernbau.sh $k$m$z $4 | cut -c1-260; done
V="${k}_plus"; [ $t = q ] && V="${k}_mobil+${k}_mobil_plus"; cp treu/$n$X.png treu/alt_$n$X.png; cp treu/$n$X.json treu/alt_$n$X.json; bash tools/treubild.sh $X $n$X "$V"
bash tools/fernvar.sh $X $k $t "$4"; for v in A B C D E F; do for s in 0 1; do echo $t $X $v $s; done; done | xargs -P 3 -L 1 bash treu/fvb.sh; bash tools/fernneu.sh $X $k $t $5 $6 $7 | grep "Stufe 1:\|Byte\|rror"
