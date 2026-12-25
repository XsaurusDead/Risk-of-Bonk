#!/bin/bash
# [MEHR="docs"] einbau_commit.sh <Stage-Ordner> <Spielkopie> <Basis-Commit> <Commit> – wie einbau.sh, aber aus einem Commit statt aus dem Arbeitsbaum (Arbeitsbaum darf weiter in Bewegung sein)
set -e; M=$1; RW=$2; BASIS=$3; NEU=$4; cd "$RW"; mkdir -p "$M/Einbau"; for d in js assets; do rm -rf "${M:?}/v2/$d"; mkdir -p "$M/v2/$d"; done
git diff --binary $BASIS $NEU -- v2/js tools $MEHR > "$M/Einbau/einbau.diff"
git diff --name-only --diff-filter=d $BASIS $NEU -- v2/js tools $MEHR v2/assets | while read -r f; do mkdir -p "$M/$(dirname "$f")"; git show "$NEU:$f" > "$M/$f"; done
T=$(mktemp -d); GIT_INDEX_FILE=$T/i git read-tree $BASIS; GIT_INDEX_FILE=$T/i git apply --cached --check "$M/Einbau/einbau.diff" && echo "Patch passt auf $BASIS"; rm -rf "${T:?}"
wc -c "$M/Einbau/einbau.diff"; (cd "$M" && find v2 -type f -printf '%s %p\n'); du -sh "$M"
