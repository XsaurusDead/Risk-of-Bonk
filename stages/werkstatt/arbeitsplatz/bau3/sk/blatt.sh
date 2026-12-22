#!/bin/bash
# blatt.sh out cols w h Name[:stufe][@zusatz] … : Kontaktbogen vor dunklem Grund
source /tmp/claude-0/s/770833075347/scratchpad/tools/st.sh 3; cd $S; out=$1; c=$2; w=$3; h=$4; shift 4; L=()
for n in "$@"; do case "$n" in *@*) L+=("${n%%@*}@bg=\"#3a3634\";boden=\"#5a5048\";${n#*@}");; *) L+=("$n@bg=\"#3a3634\";boden=\"#5a5048\"");; esac; done
tools/schwer.sh bild tools/zeig.sh $out $c $w $h "${L[@]}" 2>&1 | grep -v "GL Driver\|^wrote" | head -20
