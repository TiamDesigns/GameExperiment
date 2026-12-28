# Usage: bash build/run.sh <name>   Corrects the outline, scores the model in all five views and draws a quick look.
python3 build/snap_outline.py; python3 build/score.py $1; python3 build/look.py rev/$1_look.png >/dev/null 2>&1
