#!/usr/bin/env bash
# bake_all.sh WORK RES SAMPLES: bakes every set, one after another, because one bake already uses every core.
for s in ${SETS:-Engine Carriage TrainParts DeckParts StationCamp StationForge StationWorkshop}; do
  blender --background --python "$(dirname "$0")/04_paint.py" -- "$1" $s $2 $3 2>&1 | grep -E "^baked|Error|error|line " | grep -v EGL
done; echo ALLDONE
