#!/usr/bin/env bash
# Retopologises the shells into quads with QuadWild Bi-MDF, the free GPL engine inside the QRemeshify add-on.
# Usage: 02_retopo.sh WORK_DIR QUADWILD_REPO NAME SCALE [SHARP_ANGLE]
set -e
work=$(realpath "$1"); qw=$2; name=$3; scale=$4; sharp=${5:-25}
d="$work/qw_$name"; rm -rf "$d"; mkdir -p "$d"; cp "$work/$name.obj" "$d/m.obj"
printf 'do_remesh %s\nsharp_feature_thr %s\nalpha 0.01\nscaleFact %s\n' "${REMESH:-1}" "$sharp" "$scale" > "$d/prep.txt"
sed "s/^scaleFact .*/scaleFact $scale/" "$qw/config/main_config/flow_noalign_lemon.txt" > "$d/main.txt"
cd "$qw"
timeout 100 build/Build/bin/quadwild "$d/m.obj" 2 "$d/prep.txt" > "$d/a.log" 2>&1
timeout 60 build/Build/bin/quad_from_patches "$d/m_rem_p0.obj" 1 "$d/main.txt" > "$d/b.log" 2>&1
ls "$d"/*quadrangulation*.obj
cp "$d/m_rem_p0_1_quadrangulation_smooth.obj" "$work/${name}_low.obj"
echo "$name: $(grep -c '^v ' "$work/${name}_low.obj") verts, $(grep -c '^f ' "$work/${name}_low.obj") faces"
