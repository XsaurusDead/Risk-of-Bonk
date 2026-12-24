#!/bin/bash
# weitvar.sh <PFX> <kit> – dritte Stufe in fünf Schärfen, Bilder w<Buchstabe>
S=/tmp/claude-0/s/770833075347/scratchpad; export MESHOPT=$S/mopt/node_modules/meshoptimizer; X=$1 k=$2; cd $S; A=rw_w/v2/assets; O=fv/w$T$X; mkdir -p $O
eins(){ v=$1 z=$2; case $v in A) p="0 0";; B) p=".45 .08 .55" GU=.3 GF=.1 SCHUTZ=.12;; C) p=".3 .12 .4" GU=.3 GF=.1 SCHUTZ=.16;; D) p=".2 .18 .3" GU=.1 GF=.1 SCHUTZ=.2;; E) p=".12 .26 .2" GU=.04 GF=.06 SCHUTZ=.25;; esac; export GU GF SCHUTZ; kit=$A/${k}${M-_mobil}$z.glb; cp $A/${k}${M-_mobil}${z}_fern.bin $O/$v$z.bin; [ $v = A ] || node rw_w/tools/assets/weitstufe.mjs $O/$v$z.bin $kit $p | sed "s/^/$v$z /"; node tools/fernkit.mjs $kit $O/$v$z.bin 2 pcp/fw_$T$X$v$z.glb > /dev/null; }
export -f eins; export S X k A O M T; for v in A B C D E; do for z in "" _plus; do echo "$v $z"; done; done | xargs -P 4 -I{} bash -c 'set -- {}; eins $1 "$2"'
for v in A B C D E; do echo $v; done | xargs -P 3 -I{} bash tools/treubild.sh $X fw_$T$X{} "zus/fw_$T$X{}+zus/fw_$T$X{}_plus"
