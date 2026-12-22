#!/bin/bash
# s5.sh <root> <prefix> <seed> <query> – feste Blicke im Höllenschlund (BL=Namen, sonst alle)
cd /tmp/claude-0/s/770833075347/scratchpad
declare -A V=(
[start]='start=[0,4.25,129.5,0,4.2,120]'
[raum]='raum=[5.5,4.4,133,-3,3.6,123]'
[gang]='gang=[1.2,4.25,109.5,12.2,3.9,109.3]'
[gang2]='gang2=[-8.6,4.25,95.6,-9.2,3.8,84]'
[muendung]='muendung=[0,4.25,76,0,2.2,40]'
[vorsprung]='vorsprung=[-1.5,4.25,65.5,1,3.4,52]'
[schmiede]='schmiede=[3.4,4.3,60.6,9.4,3.6,58.6]'
[damm]='damm=[1.2,3.6,50,0,1.6,30]'
[insel]='insel=[4.2,2.9,43.6,-3,1.6,38]'
[platt]='platt=[0,1.65,23,0,4,-6]'
[arena]='arena=[-15,3.4,14,7,1.5,-6]'
[thron]='thron=[2.5,1.65,-6,0,6,-34]'
[becken]='becken=[-4,1.5,9.5,3,0.1,14]'
[nah]='nah=[8.2,1.3,8.2,7.05,0.35,11.5]'
[see]='see=[21,1.65,-8,50,3,-22]'
[oben]='oben=[0,27,44,0,0,2]'
[wand]='wand=[1.5,4.3,127,6.6,4.6,124.6]'
)
A=(); for n in ${BL:-start raum gang gang2 muendung vorsprung schmiede damm insel platt arena thron becken nah see oben}; do A+=("${V[$n]}"); done
SEEDS=$3 MAX=${MAX:-170} node tools/stage.cjs $1 $2 5 "$4" "${A[@]}"
