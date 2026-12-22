#!/bin/bash
# setz.sh <n> <Basis> – alle Änderungen einer Spielkopie (eingecheckt oder nicht) gegenüber <Basis> auf rwn setzen; Konflikte bleiben markiert
cd /tmp/claude-0/s/770833075347/scratchpad/rw_$1 || exit 1; B=${2:-806bfc3}
git add -A -N . 2>/dev/null; git diff --binary $B -- v2 tools docs ':!v2/js/bauplan.js' > ../pruef1/s$1.diff; git reset -q; ls -la ../pruef1/s$1.diff | awk '{print $5}'
cd ../rwn && git apply --3way ../pruef1/s$1.diff 2>&1 | grep -v "cleanly\|^Falling\|^Performing" ; git status --short | grep -E "^(UU|AA|U|.U)" ; git diff --stat HEAD -- v2/js | tail -20
