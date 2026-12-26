#!/bin/bash
if [ "$2" = "-" ]; then curl -s -m 1500 --data-binary @- "localhost:$1/x"; else curl -s -m 1500 --data-binary @- "localhost:$1/x?o=$2"; fi; echo
