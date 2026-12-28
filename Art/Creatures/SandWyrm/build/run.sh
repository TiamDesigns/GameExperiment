# Usage, from the asset folder with bpy on PYTHONPATH: bash build/run.sh <name>
# Scores the outlines, then writes the .blend, .glb and textures and checks the .blend against the sheet.
set -e
mkdir -p rev out/Godot out/Textures out/renders out/pictures
python3 build/masks.py; python3 build/score.py "$1"; python3 build/finish.py; python3 build/check_blend.py; python3 build/check_idle.py
