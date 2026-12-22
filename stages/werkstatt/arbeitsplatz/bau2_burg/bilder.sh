#!/bin/bash
# wartet auf die eigenen Bauten, dann Bogen und Filmstreifen
S=/tmp/claude-0/s/770833075347/scratchpad; source $S/bau2/skripte/helfer.sh burg
for l in "$@"; do until grep -q "^fertig" $BAU/$l; do sleep 3; done; done
A=(); for n in Turm Mauerturm Tuermchen Mauer Pfosten Gelaender Treppe Saeule SaeuleBruch Bogen Banner Bodenplatte; do A+=("$n:pc" "$n:q"); done
hbild gross 6 440 400 Bergfried Bergfried:pc Bergfried:q Tor Tor:pc Tor:q "${A[@]}" Hof Hof:pc Mauer Mauerturm Treppe Turm &
F=(); film() { local n=$1 o=$2 t; shift 2; for t in "$@"; do F+=("$n:pc@t=$t;$o"); done; }
film Mauer 'ziel=[-1.22,4.2,0.86];zoom=2.4;dir=[0.3,0.1,1]' 0 1 2 3 4
film Mauerturm 'ziel=[1.47,7.4,2.0];zoom=2.6;dir=[0.55,-0.05,1]' 0 1 2 3 4
film Tuermchen 'ziel=[0.47,3.75,0.47];zoom=3.6;dir=[1,0.1,1]' 0 1 2 3 4
film Pfosten 'ziel=[0,1.2,0];zoom=1.7;dir=[0.5,0.2,1]' 0 1 2 3 4
film Gelaender 'ziel=[0.5,0.62,0.19];zoom=2.0;dir=[0.2,0.1,1]' 0 0.3 0.6 0.9 1.2
film Treppe 'ziel=[1.7,1.0,-1.9];zoom=3.2;dir=[0.1,0.4,1]' 0 1 2 3 4
film Saeule 'ziel=[0.2,2.6,0.4];zoom=1.7;dir=[0.4,0.1,1]' 0 1.5 3 4.5 6
film SaeuleBruch 'ziel=[0,2.0,0];zoom=2.1;dir=[0.4,0.3,1]' 0 1 2 3 4
film Bodenplatte 'ziel=[0,0.1,1.45];zoom=2.6;dir=[0,1,0.5]' 0 1 2 3 4
film Tor 'ziel=[0,5.7,0.9];zoom=3.4;dir=[0.2,0.05,1]' 0 0.75 1.5 2.25 3
film Bergfried 'ziel=[0,14.5,4];zoom=1.9;dir=[0.25,0.1,1]' 0 0.6 1.2 1.8 2.4
film Turm 'ziel=[0.9,16.4,0];zoom=3.6;dir=[0.2,0.05,1]' 0 0.6 1.2 1.8 2.4
F2=(); for t in 0 1 2 3; do F2+=("Mauer:pc@t=$t;ziel=[-1.22,4.0,0.86];zoom=2.2;dir=[0.3,0.1,1]" ); done; for t in 0 1 2 3; do F2+=("Mauerturm:pc@t=$t;ziel=[1.47,7.4,2.0];zoom=2.2;dir=[0.55,-0.05,1]"); done; for t in 0 1 2 3; do F2+=("Bodenplatte:pc@t=$t;dir=[0.2,1,0.6]"); done; hbild film2 4 480 420 "${F2[@]}" & wait; echo Bilder fertig
