#!/bin/bash
# Nachschau: die acht Modelle, die im ersten Bogen fehlten, die nachgebesserten und Bewegungsreihen; ein Bildplatz
cd /tmp/claude-0/s/770833075347/scratchpad; a=""
for n in Oasenufer Stalagmit Bernstein Deckenzapfen Glutader Sternenhimmel Lichtschacht Steinbloecke Hoehlenwand Treibsand Glutpilze Sandwirbel Sandfall Kisten Zelt; do a="$a $n:pc $n:q"; done
bash bau4/zeig.sh c_nach 8 330 290 $a
a=""; for n in Zelt Marktstand Kisten PalmeGross Papyrus Sandwirbel Sandfall Treibsand Brunnen Lagerfeuer Kamel Laterne; do for t in 0.0 0.5 1.1; do a="$a $n@t=$t"; done; done
bash bau4/zeig.sh c_beweg 9 320 290 $a
