"""Looks at every rivet in a built file and lists the ones that are not properly on a plate.
Usage: blender --background --python check_rivets.py -- WORK/built.blend
A good rivet sits flat on one surface, clear of plate edges and seams, with nothing covering it, and does not touch its neighbour."""
import bpy, bmesh, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import Counter
from nt_kit import R, seat
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--") + 1])
O = bpy.data.objects; total = Counter(); RIV = {R["RivetIron"], R["RivetGold"]}
for ob in sorted(O, key=lambda o: o.name):
    if ob.type != "MESH" or ob.name.endswith(("_HIGH", "_SHELL")): continue
    vs, fs, mats = [], [], []
    for o in (ob, O.get(ob.name.replace("_PARTS", "_SHELL")) if ob.name.endswith("_PARTS") else None):
        if o is None: continue
        k = len(vs); vs += [v.co.copy() for v in o.data.vertices]
        for f in o.data.polygons:
            if f.material_index not in RIV: fs.append([k + i for i in f.vertices]); mats.append(f.material_index)
    tree = BVHTree.FromPolygons(vs, fs)
    bm = bmesh.new(); bm.from_mesh(ob.data); seen, heads = set(), []
    for f in bm.faces:
        if f.material_index not in RIV or f.index in seen: continue
        st, isl = [f], []; seen.add(f.index)
        while st:
            g = st.pop(); isl.append(g)
            for h in (h for e in g.edges for h in e.link_faces):
                if h.index not in seen: seen.add(h.index); st.append(h)
        rim = {v for g in isl for e in g.edges if len(e.link_faces) == 1 for v in e.verts}
        if len(rim) < 5: total["half hidden"] += 1; total["all"] += 1; continue
        c = sum((v.co for v in rim), Vector()) / len(rim); n = sum((g.normal * g.calc_area() for g in isl), Vector()).normalized()
        heads.append((c, n, max((v.co - c).length for v in rim)))
    bad = Counter()
    for i, (c, n, r) in enumerate(heads):
        s = seat(tree, mats, c + n * 0.01, n, r)
        if isinstance(s, str): bad[s] += 1; print("  ", s, [round(x, 2) for x in c], round(r, 3))
        elif (s[0] - c - n * 0.01).length > 0.02: bad["not touching"] += 1
        elif any((c - q[0]).length < r + q[2] for q in heads[:i]): bad["on another rivet"] += 1
    total += bad; total["all"] += len(heads)
    if heads: print("RIVETS %-24s %4d, badly placed %3d %s" % (ob.name, len(heads), sum(bad.values()), dict(bad)))
n = total.pop("all"); print("RIVETS total %d, badly placed %d %s" % (n, sum(total.values()), dict(total)))
