#!/bin/bash
# schwer.sh bau|probe|bild|gross <Befehl …> – teilt den Rechner (4 Kerne, 15 GB) zwischen den Helfern auf, der Reihe nach (wer zuerst kommt, ist zuerst dran).
#   probe: kleiner Bau einzelner Modelle (drei zur Zeit, je zwei Prozesse) · bau: ganzer Bau oder Kit (einer zur Zeit) · bild: Browser-Bild oder Spieltest (zwei zur Zeit)
#   gross: braucht über 4 GB, z. B. Kreaturen in voller Güte (allein, nichts sonst)
D=/tmp/claude-0/s/770833075347/scratchpad/sperre; mkdir -p $D; art=$1; shift
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1   # vier Kerne für alle: je Prozess ein Rechenfaden, sonst bremsen sie sich gegenseitig aus
frei() { while [ $(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo) -lt $1 ]; do sleep 3; done; }   # erst anfangen, wenn genug Speicher frei ist (sonst bricht der Browser ab)
# reihe <Art> <Plätze>: Nummer ziehen und warten, bis man unter den ersten <Plätze> Wartenden ist und ein Platz frei wird (Platz bleibt über Dateikennung 8 belegt)
reihe() {
  local Q=$D/reihe_$1 n=$2 i t rang; mkdir -p $Q; Z=$Q/${VOR:+0}$(date +%s%N)_$$; : > $Z; trap 'rm -f $Z' EXIT
  while :; do
    rang=0; for t in $Q/*; do [ $t = $Z ] && break; if kill -0 ${t##*_} 2>/dev/null; then rang=$((rang+1)); else rm -f $t; fi; done
    if [ $rang -lt $n ]; then for ((i=1;i<=n;i++)); do exec 8>$D/$1$i; if flock -n 8; then rm -f $Z; trap - EXIT; return; fi; done; sleep 0.3; else sleep 2; fi
  done; }
case $art in
 bau) exec 9>$D/bau; flock 9; nice -n 5 "$@";;
 probe) export PROZ=${PROZ:-2}; reihe probe 3; frei 4000; nice -n 5 "$@";;
 gross) exec 7>$D/gross 9>$D/bau; flock 7; flock 9; reihe bild 2; frei 6000; nice -n 5 "$@";;
 bild) reihe bild 4; frei 2200; "$@";;
esac
