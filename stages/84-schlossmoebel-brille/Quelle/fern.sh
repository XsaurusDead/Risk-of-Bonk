S=/tmp/claude-0/s/770833075347/scratchpad; cd $S; export MESHOPT=$S/mopt/node_modules/meshoptimizer; rm -f km/fern_fertig.txt
X="^($(tr ' ' '|' < km/namen.txt))$"; t=$(date +%s)
for i in 0 1 2; do ALT=$S/km/altfern.bin NUR="$X" TEIL=$i/3 node --max-old-space-size=2500 rw_d/tools/assets/bildstufen.mjs rechne $S/km/f_$i km/neu.glb 6,10,18 > km/f_$i.txt 2>&1 & done; wait
echo $(( $(date +%s)-t ))s > km/fern_fertig.txt
