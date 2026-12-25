"""How far can two cars turn before their hulls touch, and what track radius does that allow?"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from nt_dims import *
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--") + 1])
def tree(names, M):
    vs, fs = [], []
    for n in names:
        me = bpy.data.objects[n].data; k = len(vs)
        vs += [M @ v.co for v in me.vertices]; fs += [[k + i for i in p.vertices] for p in me.polygons]
    return BVHTree.FromPolygons(vs, fs)
P = CAR_LEN / 2 + GAP / 2
C = "SM_Carriage_Hull"
for front in ("SM_Engine_Hull", C):
    a = tree([front], Matrix.Translation((P, 0, 0)))
    for deg in range(0, 61):
        b = tree([C], Matrix.Rotation(math.radians(deg), 4, "Z") @ Matrix.Translation((-P, 0, 0)))
        if a.overlap(b): break
    print(front, "to carriage: hulls first touch at", deg, "degrees")
# The game rests each car on two wheel points 0.35 of its length from the middle, so on a circle neighbours turn by the angle between their middles.
r = lambda t: 30 + 7 * math.cos(3 * t)
pts = [(r(i / 2e4 * 2 * math.pi) * math.cos(i / 2e4 * 2 * math.pi), r(i / 2e4 * 2 * math.pi) * math.sin(i / 2e4 * 2 * math.pi)) for i in range(20000)]
S = [0.0]
for p, q in zip(pts, pts[1:] + pts[:1]): S.append(S[-1] + math.dist(p, q))
import bisect
def at(d):
    d %= S[-1]; i = min(bisect.bisect_right(S, d) - 1, 19999); q = pts[(i + 1) % 20000]; f = (d - S[i]) / (S[i + 1] - S[i])
    return pts[i][0] + (q[0] - pts[i][0]) * f, pts[i][1] + (q[1] - pts[i][1]) * f
def turn(L, g):
    w = 0
    for k in range(1500):
        d = S[-1] * k / 1500; h = []
        for c in (d, d - L - g):
            a, b = at(c + .35 * L), at(c - .35 * L); h.append(math.atan2(a[1] - b[1], a[0] - b[0]))
        w = max(w, abs((h[0] - h[1] + math.pi) % (2 * math.pi) - math.pi))
    return math.degrees(w)
print("test loop length %.0f m; biggest turn between cars: 6 m blocks %.1f deg, 16 m cars %.1f deg" % (S[-1], turn(6, .8), turn(CAR_LEN, GAP)))
for lim in (20, 25, 30): print("limit %d deg -> smallest steady radius %.0f m" % (lim, (CAR_LEN + GAP) / math.radians(lim)))
