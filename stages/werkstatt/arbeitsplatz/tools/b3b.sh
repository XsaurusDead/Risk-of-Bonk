#!/bin/bash
# b3b.sh 'Name,Name' [bild spalten b h teile…] – Stage 3, Paket B: bauen im eigenen Ordner, danach Kontaktbogen
cd /tmp/claude-0/s/770833075347/scratchpad; source tools/st.sh 3; export BAU=$S/bau3_b B=$S/bau3_b PYTHONDONTWRITEBYTECODE=1
[ -n "$1" ] && ( cd /home/user/Risk-of-Bonk/stages/werkstatt && $S/tools/schwer.sh probe python3 bauen.py $M "$1" --stufen ) 2>&1 | grep -v "Warning\|  D = \|  m\.\|  N = " | cut -c1-260; shift
[ $# -gt 3 ] && tools/schwer.sh bild tools/zeig.sh "$@" | tail -2
date +%H:%M:%S
