#!/bin/bash
# warte.sh <Sekunden> <log…> – wartet, bis alle Logs eine Zeile „Fehler:“ oder einen Absturz haben, höchstens <Sekunden>
n=$1; shift; e=$((SECONDS+n)); while [ $SECONDS -lt $e ]; do o=0; for f in "$@"; do grep -qE "Fehler:|Node.js v" $f 2>/dev/null || o=1; done; [ $o = 0 ] && exit 0; sleep 2; done; exit 0
