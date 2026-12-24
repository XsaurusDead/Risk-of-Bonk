#!/bin/bash
# fernvar.sh <PFX> <kit> <q|p> "<a1 f1 a2 f2 az fz>" [KL] – Fernstufen in sechs Einstellungen bauen und abbilden (A = jetzige)
S=/tmp/claude-0/s/770833075347/scratchpad; export MESHOPT=$S/mopt/node_modules/meshoptimizer; X=$1 k=$2 t=$3; read -r a1 f1 a2 f2 az fz <<< "$4"; cd $S/rw_w; A=v2/assets; m=""; [ $t = q ] && m=_mobil; O=$S/fv/$t$X; mkdir -p $O
mal(){ python3 -c "import sys; print(*['%.5f'%(float(x)*$1) for x in sys.argv[1:]])" $2 $3 $4; }
eins(){ v=$1 z=$2; kit=$A/$k$m$z.glb; if [ $v = A ]; then cp $A/$k$m${z}_fern.bin $O/A$z.bin; else
  case $v in B) q=1 GU=.3 GF=.1 KL=;; C) q=.5 GU=.3 GF=.1 KL=;; D) q=1 GU=.04 GF=.06 KL=1;; E) q=1.6 GU=.3 GF=.1 KL=;; F) q=.25 GU=.3 GF=.2 KL=;; esac; export GU GF KLUMPEN=$KL OHNEKLUMPEN=$([ -z "$KL" ] && echo 1) SCHUTZ=.08,.14; read -r e1 e2 ez <<< $(mal $q $f1 $f2 $fz); b1=$a1 b2=$a2 b3=$az; [ $v = F ] && b1=.6 b2=.4 b3=.6; [ $v = C ] && b2=.25 b3=.45
  node tools/assets/stufen.mjs $O/$v$z.bin $kit $b1 $e1 $b2 $e2 > /dev/null; node tools/assets/zwischenstufe.mjs $O/$v$z.bin $kit $b3 $ez > /dev/null; fi
  for st in 0 1; do node $S/tools/fernkit.mjs $kit $O/$v$z.bin $st $S/pcp/fv_$t$X$v$st$z.glb > /dev/null; done; }
export -f eins mal; export S X k t a1 f1 a2 f2 az fz A m O; for v in A B C D E F; do for z in "" _plus; do echo "$v $z"; done; done | xargs -P 4 -I{} bash -c 'set -- {}; eins $1 "$2"'
