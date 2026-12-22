#!/bin/bash
S=/tmp/claude-0/s/770833075347/scratchpad; Z=$S/rw_4/v2/assets/duenenglanz
for f in $S/bau4/kreaturen_licht/*Quest.glb; do n=$(basename $f Quest.glb); cp $S/bau4/kreaturen_licht/$n.glb $Z/$n.glb; cp $f $Z/${n}_mobil.glb; done; cp -ru /home/user/Risk-of-Bonk/stages/4-duenenglanz/v2/assets/spells/* $S/rw_4/v2/assets/spells/; ls -la $Z | awk '{print $5,$9}'
