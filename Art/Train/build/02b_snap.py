"""Pulls the retopologised hull back onto its source: corners to corners, creases to creases, the rest to the surface."""
import sys, bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_point_line
W, N = sys.argv[sys.argv.index("--") + 1:][:2]
def load(p):
    vs, fs = [], []
    for l in open(p):
        t = l.split()
        if t and t[0] == "v": vs.append(Vector(map(float, t[1:4])))
        elif t and t[0] == "f": fs.append([int(q.split("/")[0]) - 1 for q in t[1:]])
    bm = bmesh.new(); b = [bm.verts.new(v) for v in vs]
    for f in fs: bm.faces.new([b[i] for i in f])
    bm.normal_update(); bm.verts.ensure_lookup_table(); bm.verts.index_update(); return bm
A, B = load(f"{W}/{N}.obj"), load(f"{W}/{N}_low.obj")
sharp = [e for e in A.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .06]
cor = [v.co.copy() for v in A.verts if sum(e in set(sharp) for e in v.link_edges) >= 3]
tree = BVHTree.FromBMesh(A); org = {v: v.co.copy() for v in B.verts}; area = {f: f.calc_area() for f in B.faces}; nor = {f: f.normal.copy() for f in B.faces}
size = {v: sum(e.calc_length() for e in v.link_edges) / len(v.link_edges) for v in B.verts}
done = set()
def move(v, co):
    old = v.co.copy(); v.co = co
    for f in v.link_faces:
        f.normal_update()
        if f.calc_area() < .2 * area[f] or f.normal.dot(nor[f]) < .3: v.co = old; [g.normal_update() for g in v.link_faces]; return False
    return True
nc = 0
for c in cor:
    v = min((q for q in B.verts if q not in done), key=lambda q: (q.co - c).length)
    if (v.co - c).length < .55 * size[v] and move(v, c): done.add(v); nc += 1
for v in B.verts:
    if v in done: continue
    best = None
    for e in sharp:
        a, b = e.verts[0].co, e.verts[1].co; p, t = intersect_point_line(v.co, a, b); p = a.lerp(b, min(1, max(0, t)))
        d = (p - v.co).length
        if best is None or d < best[0]: best = (d, p)
    if best[0] < .22 * size[v] and move(v, best[1]): done.add(v); continue
    move(v, tree.find_nearest(v.co)[0])
print(N, "corners placed", nc, "of", len(cor), "verts on creases", len(done))
with open(f"{W}/{N}_low.obj", "w") as f:
    f.writelines("v %.6f %.6f %.6f\n" % v.co[:] for v in B.verts); f.writelines("f " + " ".join(str(v.index + 1) for v in q.verts) + "\n" for q in B.faces)
