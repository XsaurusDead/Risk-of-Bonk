#!/bin/bash
# KZ=imp i5.sh <Werkzeug> … – ruft tools/zeig.sh, tools/wz.sh, „python3 tools/film.py“, „python3 tools/boden.py“ … mit den Pfaden von Stage 5 und dem Bauordner des Helfers auf (Bilder in outh/)
cd /tmp/claude-0/s/770833075347/scratchpad; source tools/st.sh 5; [ -n "$KZ" ] && export BAU=$S/bau5_$KZ B=$S/bau5_$KZ; export P M B BAU MESHOPT S; exec tools/schwer.sh bild "$@"
