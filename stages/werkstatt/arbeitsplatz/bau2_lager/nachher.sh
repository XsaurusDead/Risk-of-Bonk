# wartet auf den laufenden eigenen Bau und macht danach die Schlussbögen
S=/tmp/claude-0/s/770833075347/scratchpad; L=$S/bau2_lager; source $S/bau2/skripte/helfer.sh lager
for i in $(seq 1 480); do grep -q "^fertig" $L/b5.log && break; sleep 5; done
grep -q "^fertig" $L/b5.log || exit 0   # ohne neuen Bau keine Bilder
z=""; for n in Lagerfeuer Schlitten Eisangel Kochtopf Eissperre Schatzhaufen Zelt Glocke; do z="$z $n $n:pc $n:q $n:qf"; done; z=${z//Eissperre:qf/Eissperre:q}; hbild f1 8 330 330 $z > $L/bf1.log 2>&1
f="@floor=false"; z=""; for n in Grubenlampe Kette Zauberrolle KeyGold Muenze Beutetrank Beutetrank_Korken Trank; do z="$z $n$f $n:pc$f $n:q$f"; done; hbild f2 6 330 300 $z > $L/bf2.log 2>&1
