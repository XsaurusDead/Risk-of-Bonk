cd /tmp/reelwerkstatt/n51;for n in "$@";do nice -n 10 ../tr/v/bin/python fass.py $n V_$n i:.6 i:3.2 i:7 i:11 t:.6 t:7 t:99 y:.6 y:11 y:99 2>&1 | grep -v Achtung | tail -1 | cut -c1-200;done
