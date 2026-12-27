#!/usr/bin/env bash
# Usage, from the asset folder: build/run.sh <name>. Scores the hand-made shape, polishes the outline, scores again and takes a quick look.
python3 build/score.py "$1_raw" --raw && python3 build/snap_outline.py && python3 build/score.py "$1" && python3 build/look.py "rev/$1_look.png" 2>&1 | grep -iE "error:|Trace"
