#!/usr/bin/env bash
# finish_all.sh WORK DELIVERY FILTER_RADIUS: brush filter for every set, then game objects, collision, sockets and FBX.
d=$(dirname "$0"); mkdir -p "$2/Textures"
for s in Engine Carriage TrainParts DeckParts StationCamp StationForge StationWorkshop; do python3 "$d/paint_filter.py" "$1" "$2/Textures" $s "$3"; done
python3 "$d/aura.py" "$2/Textures"
blender --background --python "$d/05_finish.py" -- "$1" "$2" 2>&1 | grep -E "^SM_|Error|line "
