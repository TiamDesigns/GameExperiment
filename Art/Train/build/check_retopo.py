"""Compares each retopologised shell with its source: quads, open edges and distance between the surfaces."""
import sys, os, bpy, bmesh, random
from mathutils.bvhtree import BVHTree
from mathutils import Vector
W = sys.argv[sys.argv.index("--") + 1]
def load(p):
    vs, fs = [], []
    for l in open(p):
        t = l.split()
        if t and t[0] == "v": vs.append(Vector(map(float, t[1:4])))
        elif t and t[0] == "f": fs.append([int(q.split("/")[0]) - 1 for q in t[1:]])
    return vs, fs
def sample(vs, fs, n=6000):
    r = random.Random(1); tris = [(f[0], f[i], f[i+1]) for f in fs for i in range(1, len(f)-1)]
    a = [((vs[t[1]]-vs[t[0]]).cross(vs[t[2]]-vs[t[0]])).length for t in tris]
    for t in r.choices(tris, a, k=n):
        u, v = r.random(), r.random()
        if u+v > 1: u, v = 1-u, 1-v
        yield vs[t[0]]+(vs[t[1]]-vs[t[0]])*u+(vs[t[2]]-vs[t[0]])*v
for n in ("Carriage", "Engine", "Tent"):
    A, B = load(f"{W}/{n}.obj"), load(f"{W}/{n}_low.obj")
    ta, tb = BVHTree.FromPolygons(*A), BVHTree.FromPolygons(*B)
    d = sorted([tb.find_nearest(p)[3] for p in sample(*A)] + [ta.find_nearest(p)[3] for p in sample(*B)])
    bm = bmesh.new(); vv = [bm.verts.new(v) for v in B[0]]
    for f in B[1]: bm.faces.new([vv[i] for i in f])
    bad = sum(len(e.link_faces) != 2 for e in bm.edges)
    val = [len(v.link_edges) for v in bm.verts]
    print(f"{n:9s} source tris {len(A[1]):5d} -> {len(B[1])} faces, {sum(len(f)==4 for f in B[1])/len(B[1]):.1%} quads, open edges {bad}, regular verts {val.count(4)/len(val):.1%}, mean off {sum(d)/len(d)*1000:.1f} mm, 99% {d[int(len(d)*.99)]*1000:.1f} mm, worst {d[-1]*1000:.1f} mm")
