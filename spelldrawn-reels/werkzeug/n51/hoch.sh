#!/bin/bash
# hoch.sh "<text>" <nr...>: geprueft ins Repo, committen, pushen, Auslieferung pruefen
T="$1";shift;N=/tmp/reelwerkstatt/n51;cd $N;../tr/v/bin/python raus.py "$@"||exit 1
cd /home/user/Risk-of-Bonk;git add spelldrawn-reels&&git commit -qm "$T

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01U5k1uYEAMt8kDJgcL2g5tF"
for i in 1 2 3 4;do git push -q -u origin claude/peaceful-planck-9w6vyx&&break;sleep $((2**i));done
C=$(git rev-parse HEAD);echo $C>$N/commit.txt;git status -sb|head -1
for n in "$@";do for f in spelldrawn-reels/posts/${n}_*;do (echo "$(curl -sI "https://raw.githubusercontent.com/XsaurusDead/Risk-of-Bonk/$C/$f"|grep -E "^HTTP/2|^HTTP/1.1 [2-5]"|tail -1|tr -d '\r') $f")&done;done;wait;echo $C
