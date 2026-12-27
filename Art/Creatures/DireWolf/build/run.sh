# Usage: bash build/run.sh <name>   Scores the model, corrects the outline, scores it again.
rm -f build/snap.json; python3 build/score.py $1; python3 build/snap_outline.py; python3 build/score.py snap$1; python3 build/look.py rev/snap$1_look.png >/dev/null 2>&1
