"""Can a hero walk the whole train on top? Maps the floor from the visible meshes and finds the widest route from the fuel hole to the last car."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np, cv2
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from nt_scene import *
M, OUT = sys.argv[sys.argv.index("--") + 1:][:2]
bpy.ops.wm.open_mainfile(filepath=M)
T = Matrix.Translation; P = (CAR_LEN + GAP) / 2; S = 0.1
def world(turn):
    vs, fs = [], []; C = Matrix.Identity(4); mids = []
    col = assemble(hull=("SM_Engine_Hull", None, "SM_Carriage_Hull", None))
    # Bend the straight train: every gap turns by the same angle, gangways by half of it.
    X = [Matrix.Identity(4)]; G = []
    for i in range(4):
        J = X[-1] @ T((-i * 2 * P - P, 0, 0)); R = lambda a: Matrix.Rotation(math.radians(a), 4, "Z"); Ji = T((i * 2 * P + P, 0, 0))
        G.append(J @ R(turn / 2) @ Ji); X.append(J @ R(turn) @ Ji)
    for o in col.objects:
        x = o.matrix_world.translation.x
        gang = "Gangway" in o.name; i = round(-x / (2 * P)) if not gang else round((-x - P) / (2 * P))
        A = (G if gang else X)[max(0, min(4, i))] @ o.matrix_world; k = len(vs)
        vs += [A @ v.co for v in o.data.vertices]; fs += [[k + q for q in p.vertices] for p in o.data.polygons]
    mids = [X[i] @ Vector((-i * 2 * P + (0 if i > 1 else -6.6), 0, 0)) for i in range(5)]
    return BVHTree.FromPolygons(vs, fs), mids
out = []
for turn in (0, 20):
    t, mids = world(turn)
    xs = [m.x for m in mids]; ys = [m.y for m in mids]; x0, x1, y0, y1 = min(xs) - 9, max(xs) + 9, min(ys) - 7, max(ys) + 7
    W, Hh = int((x1 - x0) / S), int((y1 - y0) / S); ok = np.zeros((Hh, W), np.uint8)
    for j in range(Hh):
        for i in range(W):
            p = Vector((x0 + (i + .5) * S, y1 - (j + .5) * S, DECK_Z + 2.0)); h = t.ray_cast(p, Vector((0, 0, -1)), 2.6)
            ok[j, i] = h[0] is not None and -0.12 < h[0].z - DECK_Z < 0.24      # floor, rugs, plates and lids laid flat
    d = cv2.distanceTransform(ok, cv2.DIST_L2, 5) * S
    px = lambda m: (int((y1 - m.y) / S), int((m.x - x0) / S))
    best = 0
    for w in np.arange(0.2, 6, 0.1):
        n, lab = cv2.connectedComponents((d >= w / 2).astype(np.uint8)); L = [lab[px(m)] for m in mids]
        if L[0] and len(set(L)) == 1: best = w
    print("turn %d degrees at each gap: widest clear route through every car %.1f m" % (turn, best))
    if not turn:
        c = ok[:, px(Vector((HATCH_X, 0, 0)))[1]]; r = [len(q) * S for q in "".join(map(str, c)).split("0") if len(q) > 8]
        print("clear floor beside the fuel hole, each side: %s m" % ["%.1f" % q for q in r])
    im = np.full((Hh, W, 3), (225, 230, 236), np.uint8); im[ok > 0] = (150, 200, 150); im[d >= best / 2 - .05] = (70, 150, 60)
    out.append(cv2.resize(im, None, fx=2, fy=2, interpolation=cv2.INTER_NEAREST)); cv2.imwrite("%s/walk%d.png" % (OUT, turn), out[-1])
