# Usage: [PART=arms] refit.sh <seconds> <pose>...   Four searches per pose, side by side; the best one is stored in build/poses.json
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1; s=$1; shift
for p in "$@"; do for i in 1 2 3 4; do python3 build/fit_pose.py $p $i $s $PART & done; wait; done
python3 - "$@" <<'P'
import json, os, sys
f = 'build/poses.json'; P = json.load(open(f)) if os.path.exists(f) else {}
for w in sys.argv[1:]:
    P[w] = max((json.load(open(f'rev/fit_{w}_{i}.json')) for i in range(1, 5)), key=lambda r: r['score'])['pose']
json.dump(P, open(f, 'w'), indent=1)
P
