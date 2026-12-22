#!/bin/bash
cd /tmp/claude-0/s/770833075347/scratchpad; source tools/st.sh 3; export BAU=$S/bau3_b B=$S/bau3_b PYTHONDONTWRITEBYTECODE=1; mkdir -p $BAU/stufen; tools/schwer.sh probe python3 tools/b3b.py "$@" 2>&1 | grep -v "Warning\|  D = \|  m\.\|  N = "
