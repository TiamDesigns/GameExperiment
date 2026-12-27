#!/usr/bin/env bash
# track_all.sh WORK OUT: models, paints and exports the track. WORK must not be the train's own work folder.
d=$(dirname "$0"); mkdir -p "$1" "$2/Textures"
blender --background --python "$d/09_track.py" -- build "$1" 2>&1 | grep -E "^part|Error|line "
blender --background --python "$d/04_paint.py" -- "$1" Track 2048 "${3:-24}" 2>&1 | grep -E "^baked|Error|line " | grep -v EGL
python3 "$d/paint_filter.py" "$1" "$1" Track 2
for t in D ORM; do python3 -c "import cv2,sys; i=cv2.imread(sys.argv[1]); cv2.imwrite(sys.argv[2], cv2.resize(i,(1024,1024),interpolation=cv2.INTER_AREA))" "$1/T_Train_Track_$t.png" "$2/Textures/T_Train_Track_$t.png"; done
blender --background --python "$d/09_track.py" -- export "$1" "$2" 2>&1 | grep -E "^TRACK|Error|line "
