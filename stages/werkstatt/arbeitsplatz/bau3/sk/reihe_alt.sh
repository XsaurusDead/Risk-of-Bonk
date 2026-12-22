#!/bin/bash
# alte Fassung: drei Sichten je Startwert als Vergleich
source /tmp/claude-0/s/770833075347/scratchpad/tools/st.sh 3; cd $S; export NUR=start,winde,geode,lore,bruecke,halle,strecke,floez,stapel
tools/schwer.sh bild $B/sk/s3.sh rw2 e0b21 21 'x=1' > $B/alt21.log 2>&1
tools/schwer.sh bild $B/sk/s3.sh rw2 e0c99 99 'x=1' > $B/alt99.log 2>&1
tools/schwer.sh bild $B/sk/s3.sh rw2 e0q7 7 'leicht=1' > $B/altq7.log 2>&1
