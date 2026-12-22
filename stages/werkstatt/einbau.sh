#!/bin/bash
# einbau.sh <Stage-Ordner> <Spielkopie> <Basis-Commit> – Einbau/einbau.diff, v2/js und v2/assets aus der Spielkopie in das Paket übernehmen
M=$1; RW=$2; BASIS=$3; cd $RW || exit 1; git add -N v2/js tools 2>/dev/null
mkdir -p $M/Einbau $M/v2/js $M/v2/assets; rm -rf $M/v2/js/* $M/v2/assets/*; git diff --binary $BASIS -- v2/js tools > $M/Einbau/einbau.diff
for f in $(git diff --name-only --diff-filter=d $BASIS -- v2/js tools); do mkdir -p $M/$(dirname ${f}); cp $f $M/$f; done
{ git diff --name-only --diff-filter=d $BASIS -- v2/assets; git ls-files -o v2/assets; } | sort -u | while read f; do mkdir -p $M/$(dirname "$f"); cp "$f" "$M/$f"; done
T=$(mktemp -d); git worktree add -q --detach $T/w $BASIS && (cd $T/w && git apply --check $M/Einbau/einbau.diff && echo "Patch passt auf $BASIS"); git worktree remove --force $T/w; rm -rf $T
wc -c $M/Einbau/einbau.diff; find $M/v2 -type f | xargs ls -la | awk '{print $5,$9}' | sed "s#$M/##"; du -sh $M
