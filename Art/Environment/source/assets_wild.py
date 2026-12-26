"""Wild places: trees, ground cover, rocks, snow and ice for eight biomes. Each function returns a Kit, or (Kit, wobble in metres).
Forests draw thousands of copies, so ground cover stays under 60 triangles and every Tree_ also gets a light version (see run.py)."""
import math, random
import numpy as np
from mathutils import Vector, noise
from mathutils.bvhtree import BVHTree
import nt_kit as K
from nt_kit import *
from assets_nature import stone, sit, mv, limb, roots, twist, ground
ALL = {}
def asset(name, tex=1024):
    def w(f):
        def g():
            K.STRICT = True
            try: return f()
            finally: K.STRICT = False
        ALL[name] = (g, tex); return g
    return w
def polar(a, r=1., z=0.): return Vector((math.cos(a)*r, math.sin(a)*r, z))
def smooth(x, a, b): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)

# --- stone, snow and ice ------------------------------------------------------
def chisel(r, seed, sq=(1, 1, .85), sides=6, rough=.02, lean=.0, sink=.10):
    """A calm stone with a broad foot: a few large planes set around it on purpose, like the stones on the style sheet, not cut at random."""
    from nt_kit import _ico
    rr = random.Random(seed); V, F = _ico(5); P = np.array(V); off = Vector((seed*3.1, seed*1.7, 0)); P *= np.array([1+rough*2*noise.noise(Vector(p)*1.3+off) for p in P])[:, None]
    w = np.sqrt(np.clip(1-np.clip(-P[:, 2], 0, .80)**2, .05, 1)); P[:, :2] *= (1.0/w)[:, None]; P[:, 2] = np.maximum(P[:, 2], -.62)         # The foot is as wide as the waist.
    def cut(a, el, d): n = np.array([math.cos(a)*math.cos(el), math.sin(a)*math.cos(el), math.sin(el)]); return n, d
    C = []; a0 = rr.uniform(0, 6)
    for i in range(sides): C.append(cut(a0+(i+rr.uniform(-.28, .28))*2*math.pi/sides, rr.uniform(.0, .40), rr.uniform(.66, .84)))
    for i in range(4): C.append(cut(a0+(i+rr.uniform(-.3, .3))*2*math.pi/4+.4, rr.uniform(.65, 1.0), rr.uniform(.62, .80)))
    C.append(cut(rr.uniform(0, 6), rr.uniform(1.25, 1.5), rr.uniform(.66, .78)))
    for n, d in C: P -= np.outer(np.clip(P@n-d, 0, None), n)
    P[:, 0] += lean*np.clip(P[:, 2]+.6, 0, None); return sit(P*np.array(sq)*r, F, sink)
def solid(k, PF, paint, faces, r): k.organic(([tuple(p) for p in PF[0]], PF[1]), faces, paint, voxel=r*.05)
def snowcap(k, PF, r, faces, depth=.12, lo=.30, hi=.62, seed=0, low=.0):
    """Snow lying on the upward faces of a stone. It is a shell with a thick lip, and the part hidden inside the stone is removed."""
    if K.LITE: return
    P, F = np.asarray(PF[0], float), PF[1]; A = np.array([f[:3] for f in F]); fn = np.cross(P[A[:, 1]]-P[A[:, 0]], P[A[:, 2]]-P[A[:, 0]]); N = np.zeros_like(P)
    for i in range(3): np.add.at(N, A[:, i], fn)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); wob = np.array([noise.noise(Vector(p)*(1.6/r)+Vector((seed, 0, 0))) for p in P]); w = smooth(N[:, 2]+wob*.35, lo, hi)*smooth(P[:, 2], low, low+.15*r)
    Q = P+N*(r*(depth*w-.10*(1-w)))[:, None]+np.array([0, 0, 1])*(r*depth*.35*w)[:, None]; K.STRICT = False; V, G = retopo([tuple(p) for p in Q], F, faces, r*.05, None, False); K.STRICT = True; tree = BVHTree.FromPolygons([tuple(p) for p in P], [tuple(f) for f in F])
    out = []
    for p in V: h = tree.find_nearest(Vector(p)); out.append((Vector(p)-h[0]).dot(h[1]) > .004*r)
    k.add(V, [f for f in G if any(out[i] for i in f)], 'snow', rnd=.5)
def heights(k, fn, rx, ry, paint, na=26, nr=7, edge=None, pos=(0, 0, 0)):
    """A low mound as rings of quads: fn(x, y, d) gives the height, d runs from 0 in the middle to 1 at the rim."""
    V = [(0, 0, fn(0, 0, 0))]; F = []
    for j in range(1, nr+1):
        d = (j/nr)**.85
        for i in range(na): a = 2*math.pi*i/na; e = edge(a) if edge else 1; x, y = math.cos(a)*rx*e*d, math.sin(a)*ry*e*d; V.append((x, y, fn(x, y, d) if j < nr else -.06))
    for i in range(na): F.append((0, 1+i, 1+(i+1) % na))
    for j in range(nr-1):
        for i in range(na): a, b = 1+j*na+i, 1+j*na+(i+1) % na; F.append((a, a+na, b+na, b))
    with k.at(T(*pos)): k.add(V, F, paint, rnd=.5, grad=[min(1, .35+v[2]) for v in V])
def lobes(seed, a1=.16, a2=.08): r = random.Random(seed); p, q = r.uniform(0, 6), r.uniform(0, 6); return lambda a: 1+a1*math.sin(2*a+p)+a2*math.sin(5*a+q)
def slab(k, r, seed, h=.12, paint='ice', pos=(0, 0, 0), n=None, sq=(1, .75), lift=0.):
    """A flat plate of ice with a chamfered, angular rim."""
    rr = random.Random(seed); n = n or 13; A = sorted((i+rr.uniform(-.3, .3))*2*math.pi/n for i in range(n)); E = lobes(seed, .14, .10); O = [Vector((math.cos(a)*r*sq[0]*E(a)*rr.uniform(.92, 1.06), math.sin(a)*r*sq[1]*E(a)*rr.uniform(.92, 1.06), 0)) for a in A]; c = min(.10*r, .10)
    V = [o*1.0+Vector((0, 0, -.05)) for o in O]+[o+Vector((0, 0, h*.62)) for o in O]+[o*(1-c/r)+Vector((0, 0, h)) for o in O]+[o*.5+Vector((0, 0, h)) for o in O]+[Vector((0, 0, h))]; F = []
    for j in range(3): F += [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for i in range(n)]
    F += [(3*n+i, 3*n+(i+1) % n, 4*n) for i in range(n)]
    with k.at(T(pos[0], pos[1], pos[2]+lift)): k.add(V, F, paint, rnd=.5)

def poly(N, D, inner=(0, 0, 0)):
    """Corners and faces of the convex body where every n.x <= d."""
    from scipy.spatial import HalfspaceIntersection, ConvexHull
    N, D = np.asarray(N, float), np.asarray(D, float); P = HalfspaceIntersection(np.c_[N, -D], np.asarray(inner, float)).intersections; P = P[np.isfinite(P).all(1)]
    U = []
    for p in P:
        if not any(np.linalg.norm(p-q) < 1e-4 for q in U): U.append(p)
    P = np.array(U); F = []
    for n, d in zip(N, D):
        on = [i for i in range(len(P)) if abs(P[i]@n-d) < 1e-4]
        if len(on) < 3: continue
        c = P[on].mean(0); u = P[on[0]]-c; u /= np.linalg.norm(u); w = np.cross(n, u); F.append(tuple(sorted(on, key=lambda i: math.atan2((P[i]-c)@w, (P[i]-c)@u))))
    return P, F
def hunk(size, seed, cuts=12):
    """Planes of a rough block: a box with its corners struck off."""
    r = np.random.default_rng(seed); s = np.array(size)/2; N = [np.eye(3)[i]*g for i in range(3) for g in (-1, 1)]; N = [n+r.normal(0, .15, 3)*(abs(n[2]) < .5 or n[2] > 0) for n in N]; N = [n/np.linalg.norm(n) for n in N]; D = [abs(n)@s*.86 if abs(n).max() < .995 else abs(n)@s for n in N]
    for _ in range(cuts): n = r.normal(0, 1, 3); n[2] = abs(n[2])*.9+.05; n /= np.linalg.norm(n); N.append(n); D.append(np.abs(n)@s*r.uniform(.58, .78))
    return N, D
BLOCK = [((4.4, 3.0, 3.6), 5, (0, 0, 1.6), None, 13), ((2.6, 2.6, 2.2), 8, (2.55, -.35, .95), 1, 5), ((2.4, 2.6, 1.7), 11, (-2.55, .30, .72), 0, 4), ((2.0, 1.6, 1.1), 14, (.35, -1.75, .42), 2, 3)]   # About 7 m across the line: wider than the rails, narrower than the train.
def block(k, paint, broken=None):
    """The same block, whole or in pieces. No two pieces overlap and together they fill it, so the game can swap one for the other without a jolt."""
    main = None
    for size, seed, pos, face, m in BLOCK:
        N, D = hunk(size, seed); q = np.array(pos); D = [d+n@q for n, d in zip(N, D)]; inner = q*1.
        if main is None: main = (N, D)
        else:                                              # The smaller lumps start where the big one ends.
            n, d = main[0][face], main[1][face]; N.append(-n); D.append(-d-.004); inner = q+n*max(0, d+.15-n@q)
        if not broken: P, F = poly(N, D, inner); k.add([tuple(p) for p in P], F, paint, rnd=.5); continue
        r = np.random.default_rng(seed+50); C = []; gap = .55
        for t in range(4000):
            if len(C) == m: break
            c = q+r.uniform(-.5, .5, 3)*np.array(size); gap *= .9995
            if all(n@c < d-.12 for n, d in zip(N, D)) and all(np.linalg.norm(c-e) > gap*(np.prod(size)/m)**(1/3) for e in C): C.append(c)
        for c in C:
            n2, d2 = list(N), list(D)
            for e in C:
                if e is not c: n = (e-c)/np.linalg.norm(e-c); n2.append(n); d2.append(n@(e+c)/2)
            P, F = poly(n2, d2, c); k.add([tuple(p) for p in P], F, paint, rnd=.5)
def plates(k, C, rim, z0, z1, gap, paint, skip=(), tilt=0., seed=0):
    """Flat plates that fit together like a broken pane: every plate is the ground nearest to its own point."""
    rr = random.Random(seed); A = [2*math.pi*(i+rr.uniform(-.3, .3))/len(rim) for i in range(len(rim))]
    for i, c in enumerate(C):
        if i in skip: continue
        c = np.array((*c, 0.)); N, D = [np.array((0, 0, 1.)), np.array((0, 0, -1.))], [z1, -z0]
        for j, e in enumerate(C):
            if j != i: e = np.array((*e, 0.)); d = np.linalg.norm(e-c); n = (e-c)/d; N.append(n); D.append(n@(e+c)/2-gap)
        for a, r in zip(A, rim): N.append(np.array((math.cos(a), math.sin(a), .35))/1.0595); D.append(r/1.0595)
        mid = np.array((0, 0, (z0+z1)/2)); u = c+mid
        for t in range(60):
            if all(n@u < d-.02 for n, d in zip(N, D)): break
            u = c*(1-.01*t)+mid
        P, F = poly(N, D, u); q = P.mean(0); out = q.copy(); out[2] = 0; L = np.linalg.norm(out)+1e-6; P = P.copy(); lift = tilt*rr.uniform(.4, 1.3); w = -(P-q)@(out/L); P[:, 2] += np.where(P[:, 2] > z0+.01, lift*np.clip(w+.35, 0, None), 0)+rr.uniform(0, .03)
        k.add([tuple(p) for p in P], F, paint, rnd=.5)
@asset('Ice_Block', 1024)
def f(): k = Kit(301); block(k, 'ice'); return k
@asset('Ice_BlockBroken', 1024)
def f(): k = Kit(301); block(k, 'ice', True); return k
@asset('Rock_Block', 1024)
def f(): k = Kit(302); block(k, 'wildrock'); return k
@asset('Rock_BlockBroken', 1024)
def f(): k = Kit(302); block(k, 'wildrock', True); return k
@asset('Ice_Patch', 512)
def f():
    k = Kit(303); r = random.Random(12); C = [(r.uniform(-1.6, 1.6), r.uniform(-1.05, 1.05)) for _ in range(6)]; plates(k, C, [2.1, 1.75, 1.35, 1.4, 2.0, 2.15, 1.6, 1.3, 1.55], -.05, .13, .008, 'ice', seed=3)
    for r, sd, x, y in ((.55, 2, 2.35, -1.05), (.42, 3, -2.1, 1.35), (.30, 4, 1.7, 1.55)): slab(k, r, sd, .10, pos=(x, y, 0), n=8)
    return k
@asset('Ice_PatchCracked', 512)
def f():
    k = Kit(304); r = random.Random(5); C = [(0, 0)]+[tuple(polar(i*1.047+r.uniform(-.2, .2), .85+r.uniform(-.12, .2)))[:2] for i in range(6)]+[tuple(polar(i*.698+r.uniform(-.2, .2), 1.95+r.uniform(-.25, .25)))[:2] for i in range(9)]
    plates(k, C, [2.4, 2.1, 1.9, 2.3, 2.0, 2.35, 1.9, 2.2, 2.0], -.05, .12, .028, 'ice', (0,), .16, 8); k.lathe([(.80, .012), (.02, .014)], 9, 'coal', caps=False); return k
@asset('Ice_Spikes', 1024)
def f():
    k = Kit(305)
    for x, y, h, r, ax, ay in ((0, 0, 2.6, .42, 3, 6), (.62, .1, 1.8, .34, -4, 24), (-.6, .12, 2.0, .36, 4, -20), (.2, -.5, 1.35, .28, 26, 8), (-.45, -.5, 1.0, .24, 28, -22), (1.05, -.25, .85, .2, 16, 40), (-1.1, -.15, .95, .22, 12, -42), (.1, .6, 1.4, .3, -26, 4)):
        k.lathe([(r*.85, -.2), (r, h*.30), (r*.72, h*.72), (.02, h)], 6, 'ice', (x, y, 0), (ax, ay, x*90), caps=False)
    heights(k, lambda x, y, d: .20*(1-d*d)+.05*noise.noise(Vector((x*2, y*2, 0))), 1.6, 1.3, 'snow', 18, 4, lobes(6)); return k
def ridge(x, y, d, h, lean=.35): s = max(0, 1-d); q = 1-abs(y+.25*math.sin(x*.9))*1.05; return h*(s**.8)*(.45+.55*max(0, q)**1.4)+.03
@asset('Snow_DriftLong', 1024)
def f():
    k = Kit(306)                                           # Wind packs snow into a long slope that ends in a curling crest.
    def H(x, y, d): c = .30*math.sin(x*.9+.4); w = float(smooth(np.float64(1-d), 0, .75)); lee = math.exp(-max(0, c-y)*2.6) if y < c else math.exp(-((y-c)*1.15)**1.6); return 1.25*w*lee*(1+.18*math.sin(x*1.5+1))+.02
    heights(k, H, 3.3, 1.45, 'snow', 40, 11, lobes(3, .10, .05)); return k
@asset('Snow_Drift', 1024)
def f():
    k = Kit(307)
    def ridge(x, y, px, py, h, turn, L): u, v = (x-px)*math.cos(turn)+(y-py)*math.sin(turn), -(x-px)*math.sin(turn)+(y-py)*math.cos(turn); v += .22*math.sin(u*1.4); return h*math.exp(-(u/L)**2)*(math.exp(-(-v*1.9)**1.25) if v < 0 else math.exp(-(v*.95)**1.6))
    H = lambda x, y, d: float(smooth(np.float64(1-d), 0, .55))*(ridge(x, y, -.35, .35, 1.7, .35, 1.25)+ridge(x, y, 1.0, -.55, .75, -.25, .9)+ridge(x, y, -1.2, -.65, .45, .5, .7)+.10)
    heights(k, H, 2.4, 1.85, 'snow', 40, 14, lobes(9, .12, .05)); return k
@asset('Snow_Mound', 512)
def f():
    k = Kit(308); heights(k, lambda x, y, d: float(.55*smooth(np.float64(1-d), 0, .9)), 1.0, .85, 'snow', 18, 5, lobes(2)); heights(k, lambda x, y, d: float(.30*smooth(np.float64(1-d), 0, .9)), .55, .5, 'snow', 12, 4, lobes(5), (.95, -.5, 0)); return k
@asset('Rock_SnowBoulder')
def f():
    k = Kit(309); D = ((1.25, 21, 0, .15, 0, (1.0, .85, 1.05)), (.68, 22, 1.25, -.40, 30, (1.1, .9, .85)), (.60, 23, -1.18, -.35, 70, (1, 1, .85)), (.30, 24, .30, -1.10, 0, (1, 1, .8)))
    for r, sd, x, y, a, sq in D: PF = mv(chisel(r, sd, sq), x, y, 0, a); solid(k, PF, 'frostrock', int(160+360*r), r); snowcap(k, PF, r, int(110+240*r), .13, seed=sd)
    heights(k, lambda x, y, d: .24*(1-d)**.7*(1+.4*math.sin(x*2.3+1)), 2.15, 1.45, 'snow', 26, 5, lobes(11), (0, -.35, 0))
    for x, y, a in ((1.95, .35, .3), (-1.85, .25, 2.6)):
        for j in range(3): b = a+(j-1)*.7; k.tube([(x, y, 0), (x+.18*math.cos(b), y+.18*math.sin(b), .42), (x+.40*math.cos(b+.3), y+.40*math.sin(b+.3), .72+.1*j)], [.022, .015, .005], 4, 'bark', False)
    return k
@asset('Rock_SnowRocks', 512)
def f():
    k = Kit(310)
    for r, sd, x, y, a in ((.58, 31, 0, .05, 0), (.38, 32, .60, -.18, 40), (.32, 33, -.55, -.22, 80)): PF = mv(chisel(r, sd, (1, .95, .95)), x, y, 0, a); solid(k, PF, 'frostrock', 150, r); snowcap(k, PF, r, 110, .16, seed=sd)
    heights(k, lambda x, y, d: .13*(1-d)**.7, 1.05, .72, 'snow', 18, 4, lobes(12), (0, -.12, 0)); return k
@asset('Rock_BoulderGroup')
def f():
    k = Kit(311)
    for r, sd, x, y, a, sq in ((1.40, 41, 0, .20, 0, (1, .82, 1.12)), (.82, 42, 1.28, -.18, 25, (1, .9, .95)), (.78, 43, -1.25, -.20, 60, (1.05, .9, .95)), (.42, 44, .45, -1.05, 0, (1.1, 1, .85)), (.32, 45, -.45, -1.12, 0, (1, 1, .85)), (.22, 46, 1.5, -1.05, 0, (1, 1, .85))): solid(k, mv(chisel(r, sd, sq), x, y, 0, a), 'wildrock', int(170+430*r), r)
    return k
@asset('Rock_Tall')
def f():
    k = Kit(312)
    for r, sd, x, y, a, sq, ln in ((1.15, 51, -.10, .1, 10, (.80, .72, 1.45), .22), (.62, 52, .78, -.22, 25, (1, .9, .90), .1), (.46, 53, -.78, -.32, 60, (1.05, .9, .9), 0), (.24, 54, .22, -.88, 0, (1, 1, .8), 0)): solid(k, mv(chisel(r, sd, sq, 6, lean=ln), x, y, 0, a), 'wildrock', int(170+400*r), r)
    return k
@asset('Rock_BoulderMossy')
def f():
    k = Kit(313); D = ((1.25, 61, 0, .15, 0, (1.0, .85, 1.05)), (.70, 62, 1.15, -.28, 30, (1.1, .9, .85)), (.62, 63, -1.10, -.32, 70, (1, 1, .85)))
    for r, sd, x, y, a, sq in D: solid(k, mv(chisel(r, sd, sq), x, y, 0, a), 'greenrock', int(160+380*r), r)
    for x, y, r in ((-1.5, -.95, .5), (.4, -1.2, .55), (1.85, -.8, .4)): k.L.flat((x, y, .03), r, 'moss', 'mosspad', .6, .07)
    for x, y in ((-.55, -1.1), (1.95, -.35), (-1.85, -.25), (.95, -1.05)): k.L.cross((x, y, 0), .50, .55, 'meadow', 'meadow', 2)
    return k
@asset('Rock_Field', 512)
def f():
    k = Kit(314)
    for r, sd, x, y, a in ((.46, 71, 0, .05, 0), (.32, 72, .52, -.12, 40), (.27, 73, -.46, -.20, 80), (.17, 74, .15, -.48, 10)): solid(k, mv(chisel(r, sd), x, y, 0, a), 'wildrock', int(50+200*r), r)
    return k
def pebbles(k, n, R_, size, paint, seed, flat=.6, pts=9):
    from scipy.spatial import ConvexHull
    r = np.random.default_rng(seed)
    for i in range(n):
        q = r.normal(0, 1, (pts, 3)); q /= np.linalg.norm(q, axis=1)[:, None]; s = size*r.uniform(.55, 1.2); a = i*2.399; d = R_*math.sqrt((i+.4)/n); q = q*np.array([s, s*.85, s*flat])+np.array([math.cos(a)*d, math.sin(a)*d, s*flat*.35]); h = ConvexHull(q); k.add([tuple(p) for p in q], [tuple(int(j) for j in t) for t in h.simplices if abs(np.cross(q[t[1]]-q[t[0]], q[t[2]]-q[t[0]])[2]) > -1], paint, fix=True)
@asset('Rock_Pebbles', 256)
def f(): k = Kit(315); pebbles(k, 5, .55, .16, 'wildrock', 3, pts=8); return k
@asset('Rock_ShatteredSlabs')
def f():
    k = Kit(316)                                           # Frost splits tundra stone into thin plates, some pushed on edge.
    for i, (x, y, s, ax, ay, a, z) in enumerate(((0, 0, (1.5, 1.1, .32), 6, 4, 10, .10), (.75, .45, (1.2, .9, .26), -14, 18, 50, .24), (-.85, .25, (1.1, .9, .24), 10, -20, 95, .16), (.2, -.75, (.9, .7, .20), 22, 4, 20, .08), (-.35, .75, (1.0, .8, .24), -58, 6, 5, .36), (1.35, -.35, (.7, .5, .16), 8, 10, 70, .06), (-1.2, -.6, (.6, .5, .15), 5, -8, 30, .06))):
        N, D = hunk(s, 80+i, 5); P, F = poly(N, D)
        with k.at(T(x, y, z)@R(ax, ay, a)): k.add([tuple(p) for p in P], F, 'flatrock')
    return k
@asset('Rock_BasaltColumns')
def f():
    k = Kit(317); s = .34; r = random.Random(4)            # Lava that cooled slowly splits into six-sided posts. Some have snapped off low.
    for q in range(-4, 5):
        for p in range(-3, 4):
            x, y = s*1.74*(q+(p % 2)*.5), s*1.5*p; d = math.hypot((x+.35)*.78, y-.35)
            if d > 1.75 or r.random() < .10 and d > .9: continue
            h = max(.18, 3.4*math.exp(-d*d*.55)*r.uniform(.62, 1.12)+.15); k.lathe([(s*.985, -.1), (s*.97, h-.05), (s*.88, h)], 6, 'basalt', (x, y, 0), (r.uniform(-2, 2), r.uniform(-2, 2), 0), 30)
    for x, y, a, L in ((1.75, -1.05, 25, .9), (-1.55, -1.15, -50, .7)): k.lathe([(s*.9, 0), (s*.97, .05), (s*.97, L), (s*.88, L+.05)], 6, 'basalt', (x, y, s*.72), (0, 90, a), 0)
    return k
@asset('Rock_ArcaneCrystals')
def f():
    k = Kit(318); PF = chisel(.95, 91, (1.2, .95, .45)); solid(k, PF, 'wildrock', 300, .95)
    for i, (x, y, h, r, ax, ay) in enumerate(((0, .05, 2.5, .34, 2, 3), (.52, .05, 1.75, .27, 0, 22), (-.5, .1, 1.95, .28, 4, -18), (.2, -.42, 1.2, .21, 24, 8), (-.3, -.42, .95, .18, 28, -16), (.85, -.12, 1.0, .19, 8, 34), (-.85, 0, 1.15, .20, 8, -33), (.1, .45, 1.55, .25, -18, 6), (.62, .42, 1.1, .19, -20, 24), (-.55, -.05, .8, .15, 30, -34))):
        k.lathe([(r*.70, 0), (r, h*.62), (r*.62, h*.84), (.01, h)], 6, 'crystalblue' if i % 2 == 0 else 'crystalviolet', (x, y, .10), (ax, ay, i*23), caps=False)
    for i in range(9): a = i*.698+.3; q = .62+.16*(i % 3); k.lathe([(.055, 0), (.07, .16), (.01, .30+.10*(i % 2))], 5, 'glowdim' if i % 2 else 'glowdimviolet', polar(a, 1.22+.20*(i % 3), -.05), (-22*math.sin(a), 22*math.cos(a), 0), caps=False)
    return k
@asset('Rock_TermiteMound')
def f():
    k = Kit(319); s = Kit(319)
    for x, y, h, r in ((0, .05, 2.9, .55), (.62, .1, 1.85, .36), (-.58, .12, 2.2, .38), (.16, -.62, 1.35, .34), (-.95, -.25, 1.05, .28), (1.05, -.2, .95, .27), (-.42, -.68, .8, .25)): s.tube([(x*1.25, y*1.25, -.1), (x*1.05, y*1.05, h*.35), (x*.96, y*.96, h*.72), (x*.93, y*.93, h)], [r*1.35, r*.95, r*.58, r*.18], 10)
    def d(p): return p+noise.noise_vector(p*2.2)*.09
    k.organic(s, 700, 'termite', voxel=.06, deform=d); return k

# --- conifers and broadleaf trees ----------------------------------------------
def skirts(k, z0, h, r, paint, snow):
    """The solid middle: cones stacked like skirts. The branches hide it, and the simple styles show it alone, so it has to read as a spruce too."""
    n = 5 if foliage.LIGHT else 6 if h > 5 else 4; H = h-z0
    for i in range(n):
        t = i/n; z = z0+H*(.02+.97*t); q = r*.47*(1-t)**.88+h*.007; H2 = min(H*1.75/n, h-z); k.L.cone((0, 0, z), q, H2, paint, 9, 1, .02+.10*t, .34+.20*t)
        if snow: k.L.cone((0, 0, z+H2*.42), q*.70, H2*.62, 'snow', 9, 1, .45, .9)
def conifer(k, h, r, tiers, paint='spruce', foot=.10, bark='barkspruce', snow=False, m0=9, droop=.30, thick=.018):
    """A narrow conifer: separate drooping branches in loose tiers, long and short by turns, so it reads as a star from above. A dark cone fills the middle."""
    k.tube([(0, 0, -.1), (0, 0, h*.5), (0, 0, h*.96)], [h*thick, h*thick*.7, .02], 7, bark); L = foliage.LIGHT; z0 = h*foot; skirts(k, z0, h, r, paint, snow); tiers = max(5, int(tiers*.62)) if L else tiers
    for j in range(tiers):
        t = j/(tiers-1); z = z0+(h*.955-z0)*t**.92; q = r*(1-t)**.86+h*.022; m = max(4, round((m0+4-(m0-3)*t)*(.62 if L else 1))); a0 = j*2.399; gap = (h*.955-z0)/tiers
        for i in range(m):
            a = a0+2*math.pi*(i+k.u(-.16, .16))/m; l = q*(1.14 if i % 2 else .84)*k.u(.90, 1.10); w = min(l*.98, 2*math.pi*q/m*1.70)*(1.40 if L else 1); up = .16+.80*t**2; b = polar(a, .02, z+k.u(-.22, .22)*gap); D = (math.cos(a), math.sin(a), up); dr = droop+.28*(1-t); lit = snow and (i+j) % 4 != 0
            k.L.frond(b, D, l, w, paint, 'spruce_a' if i % 2 else 'spruce_b', dr, 2, .16+.12*t, .78+.22*t, 0)
            if lit: k.L.frond(b+Vector((0, 0, .06+.03*l)), D, l*.86, w*.84, 'snow', 'spruce_a' if i % 2 else 'spruce_b', dr, 2, .30, .92, 0)
    k.L.cross((0, 0, h*.90), h*.10, h*.045, 'snow' if snow else paint, 'spruce_a', 2, 0, .5, 1.); return k
@asset('Tree_Spruce', 256)
def f(): return conifer(Kit(320), 11.5, 1.95, 13)
@asset('Tree_SpruceSlim', 256)
def f(): return conifer(Kit(321), 9.5, 1.15, 14, foot=.06, m0=8)
@asset('Tree_SpruceYoung', 256)
def f(): return conifer(Kit(322), 3.4, 1.0, 7, foot=.03, m0=8)
@asset('Tree_SpruceSnow', 256)
def f(): return conifer(Kit(323), 10.5, 2.1, 12, snow=True)
@asset('Tree_SpruceDead', 512)
def f():
    k = Kit(324); s = k; s.tube([(0, 0, -.1), (.05, 0, 2.5), (-.03, .03, 5.2), (.06, 0, 7.6)], [.22, .17, .11, .02], 8, 'barkpale'); r = k.r
    for i in range(19): z = 1.4+i*.31; a = i*2.399; L = (1.35-.10*i*.55)*r.uniform(.6, 1.1); p = polar(a, .05, z); s.tube([p, p+polar(a+.1, L*.55, -.05), p+polar(a+r.uniform(-.3, .3), L, -.18+r.uniform(-.15, .1))], [.045, .03, .008], 4, 'barkpale')
    return k
@asset('Tree_PineTall', 512)
def f():
    k = Kit(325); P = [(0, 0, -.1), (0, 0, .15), (.08, 0, 2.6), (-.05, .05, 5.2), (.12, 0, 7.6), (.05, 0, 9.4)]; k.tube(P, [.50, .36, .27, .21, .15, .07], 9, 'barkpine')
    for x, y, z, r, h in ((.05, 0, 10.0, 1.30, .60), (1.45, -.25, 8.9, 1.15, .45), (-1.45, .2, 9.1, 1.20, .45), (.25, 1.35, 8.6, 1.05, .42), (-.35, -1.35, 8.2, 1.10, .42), (-1.45, -.65, 6.9, .80, .30), (1.35, .55, 7.2, .70, .28)): k.tube([(.03, 0, z-1.2), (x*.5, y*.5, z-.55), (x, y, z-.15)], [.09, .06, .03], 5, 'barkpine'); k.L.clump((x, y, z), (r, r, h), 'pineboreal', None, None, .12, .5, dens=.9)
    for i in range(5): a = i*2.2; k.tube([polar(a, .15, 3.4+i*.6), polar(a, .75, 3.5+i*.6)], [.035, .01], 4, 'barkpine')
    return k
def trunk(k, s, P, R_, bark, faces, tips, voxel=.06, flare=5, amp=.06):
    s.tube(P, R_, 10); roots(s, R_[1], flare, .7)
    top = Vector(P[-1])
    for (x, y, z), w, at in tips: a = Vector(P[at]); b = Vector((x, y, z)); s.tube([a, a.lerp(b, .5)+Vector((0, 0, -.18)), b], [w, w*.65, w*.3], 7)
    k.organic(s, faces, bark, voxel=voxel, deform=twist(amp))
@asset('Tree_Birch', 1024)
def f():
    k = Kit(326); C = [(.25, 0, 8.3, .95, 1.05), (.95, -.2, 6.9, .85, .85), (-.75, .15, 7.2, .85, .9), (.15, .85, 6.4, .75, .75), (-.2, -.85, 6.0, .75, .7), (.75, .3, 5.2, .55, .5), (-.75, -.35, 5.0, .55, .5)]
    k.tube([(0, 0, -.1), (.02, 0, .25), (.10, 0, 2.2), (.02, 0, 4.4), (.18, 0, 6.6), (.25, 0, 8.2)], [.27, .19, .16, .125, .085, .03], 9, 'barkbirch')
    for x, y, z, r, h in C[1:]: k.tube([(.08, 0, z-1.5), (x*.6, y*.6, z-.7), (x, y, z)], [.055, .035, .012], 5, 'barkbirch')
    for x, y, z, r, h in C: k.L.clump((x, y, z), (r, r, h), 'birch', None, None, .14, .15, droop=.75, dens=.9)
    return k
@asset('Tree_Beech', 1024)
def f():
    k = Kit(327); s = Kit(327); C = [(0, 0, 9.6, 1.75, 1.35), (1.75, -.2, 8.0, 1.45, 1.05), (-1.7, .1, 8.2, 1.45, 1.05), (.2, 1.6, 7.9, 1.35, 1.0), (-.2, -1.65, 7.6, 1.35, .95), (1.2, 1.2, 6.6, .95, .7), (-1.3, -1.0, 6.4, .95, .7)]
    trunk(k, s, [(0, 0, -.1), (.04, 0, 1.2), (-.05, 0, 3.4), (.05, 0, 5.6), (0, 0, 7.6), (0, 0, 9.0)], [.52, .36, .31, .27, .18, .08], 'barkbeech', 900, [((x*.9, y*.9, z-.2), .13, 3 if z < 9 else 4) for x, y, z, r, h in C[1:]], .07, 6)
    for x, y, z, r, h in C: k.L.clump((x, y, z), (r, r, h), 'beech', dens=.85, flat_bottom=.35)
    return k
@asset('Tree_Sapling', 256)
def f():
    k = Kit(328); k.tube([(0, 0, -.05), (.05, 0, .9), (0, .03, 1.8), (.06, 0, 2.5)], [.05, .04, .028, .01], 6, 'barkbeech')
    for x, y, z, r in ((.05, 0, 2.55, .46), (.38, -.1, 2.0, .36), (-.34, .1, 1.8, .36), (.05, -.36, 1.5, .30)): k.tube([(0, 0, z-.45), (x, y, z)], [.02, .008], 4, 'barkbeech'); k.L.clump((x, y, z), (r, r, r*.8), 'birch', dens=.8)
    return k
# --- jungle and marsh ------------------------------------------------------------
@asset('Tree_JungleGiant', 1024)
def f():
    k = Kit(330); s = Kit(330); s.tube([(0, 0, -.1), (0, 0, 2), (.08, 0, 5), (-.05, 0, 8.5), (0, 0, 11)], [.62, .52, .44, .38, .26], 12)
    for i in range(7):                                     # Plank roots that hold up a tall tree in thin soil.
        a = i*.898+.2; w = 1.75+.35*(i % 3)
        s.prism([(.15, -.12), (.36+w, -.14), (.33+w, .20), (.40+w*.55, .55), (.40+w*.28, 1.25), (.44, 2.5+.3*(i % 2)), (.15, 3.4)], .38, 'barkjungle', rot=(0, 0, math.degrees(a)))
    C = [(0, 0, 13.0, 2.2, .95), (2.7, -.3, 12.2, 1.95, .8), (-2.6, .3, 12.4, 2.0, .8), (.4, 2.5, 12.1, 1.9, .8), (-.4, -2.5, 11.9, 1.9, .8), (2.0, 1.9, 11.4, 1.3, .55), (-2.1, -1.8, 11.3, 1.3, .55)]
    for x, y, z, r, h in C: s.tube([(0, 0, 10.0), (x*.45, y*.45, 11.0), (x*.92, y*.92, z-.2)], [.24, .17, .08], 7)
    k.organic(s, 2000, 'barkjungle', voxel=.10, deform=ground)
    for x, y, z, r, h in C: k.L.clump((x, y, z), (r, r, h), 'jungle', None, None, .14, .45, dens=.8)
    for i in range(6): a = i*1.1; p = polar(a, 2.3, 11.3); k.L.quadstrip([p, p+Vector((.1, 0, -2.4))], polar(a+1.3), .62, 'vine', [ramp('jungle', .75), ramp('jungle', .35)], [(0, 0, 1)]*2, v0=1., v1=0.)
    return k
from foliage import ramp
import foliage
@asset('Tree_JungleSlim', 512)
def f():
    k = Kit(331); k.tube([(0, 0, -.1), (.15, 0, 2.2), (.05, .05, 4.6), (.22, 0, 6.6)], [.17, .12, .10, .06], 8, 'barkjungle')
    for x, y, z, r, h in ((.22, 0, 7.1, 1.15, .62), (1.05, .2, 6.1, .85, .45), (-.80, -.15, 5.7, .85, .45), (.2, -.85, 5.1, .7, .36)): k.tube([(.12, 0, z-1.0), (x, y, z-.1)], [.05, .025], 5, 'barkjungle'); k.L.clump((x, y, z), (r, r, h), 'junglepale', None, None, .12, .4, dens=.85)
    return k
def paddles(k, n, z, L, W, paint, cell, el0, el1, bend, turn=0., seg=4, fold=.28, r0=.05):
    for i in range(n): a = turn+i*2.399; t = i/max(1, n-1); el = el0+(el1-el0)*t; l = L*k.u(.85, 1.1); k.L.frond(polar(a, r0, z), (math.cos(a)*math.cos(el), math.sin(a)*math.cos(el), math.sin(el)), l, W, paint, cell, bend*(1.2-.5*t), seg, .12+.12*t, .72+.22*t, fold)
@asset('Tree_Banana', 256)
def f():
    k = Kit(332)
    for x, y, h, n in ((0, 0, 1.9, 9), (.62, -.35, 1.15, 6)):
        k.lathe([(.20*h/1.9, -.05), (.17*h/1.9, h*.5), (.11, h)], 8, 'bamboo', (x, y, 0))
        with k.at(T(x, y, 0)): paddles(k, n, h-.05, 1.55+.55*h, .80, 'junglepale', 'banana', .45, 1.35, 1.25, x)
    for i in range(3): k.lathe([(.05, 0), (.14, .06), (.13, .20), (.05, .26)], 7, 'trimgold' if 0 else 'mushorange', (.30, -.16, 1.18+.17*i), (0, 18, 0))
    return k
@asset('Tree_Fern', 256)
def f():
    k = Kit(333)
    for i in range(8): z = i*.40; k.lathe([(.155, 0), (.20, .27), (.15, .41)], 7, 'barkblack', (.03*math.sin(i), .03*math.cos(i*1.4), z-.05), (0, 0, i*21))
    paddles(k, 13, 3.1, 2.15, .92, 'fernteal', 'frond', .25, 1.15, 1.45, 0, 5, .25); return k
@asset('Tree_StranglerFig', 1024)
def f():
    k = Kit(334); s = Kit(334); r = k.r; C = [(0, 0, 7.6, 1.9, 1.15), (2.2, 0, 6.5, 1.6, .9), (-2.15, .2, 6.6, 1.6, .9), (.1, 2.0, 6.3, 1.5, .9), (0, -2.0, 6.1, 1.5, .85)]
    s.tube([(0, 0, -.1), (0, 0, 1.6), (.1, 0, 3.4), (0, 0, 5.2)], [.55, .45, .42, .36], 10)
    for i in range(11): a = i*.571; s.tube([polar(a, 1.25+.2*(i % 3), -.1), polar(a+.25, .72, .9), polar(a+.7, .50, 2.3), polar(a+1.2, .42, 4.0)], [.20, .17, .13, .09], 6)
    for x, y, z, q, h in C: s.tube([(0, 0, 4.6), (x*.5, y*.5, 5.3), (x*.9, y*.9, z-.2)], [.27, .19, .08], 7)
    k.organic(s, 1500, 'barkjungle', voxel=.075, deform=ground)
    for x, y in ((2.0, .5), (-1.9, -.5), (.6, -1.8), (-.5, 1.9)): k.tube([(x, y, 5.7), (x*1.05, y*1.05, 2.6), (x*1.02, y*1.02, -.05)], [.05, .06, .09], 5, 'barkjungle')
    for x, y, z, q, h in C: k.L.clump((x, y, z), (q, q, h), 'jungle', None, None, .14, .35, dens=.8)
    for i in range(7): a = i*.9; p = polar(a, 2.4, 5.8); k.L.quadstrip([p, p+Vector((0, 0, -1.9-.5*(i % 3)))], polar(a+1.2), .5, 'vine', [ramp('junglepale', .8), ramp('jungle', .4)], [(0, 0, 1)]*2, v0=1., v1=0.)
    return k
@asset('Tree_SwampCypress', 1024)
def f():
    k = Kit(335); s = Kit(335); s.tube([(0, 0, -.1), (0, 0, .5), (0, 0, 1.2), (.04, 0, 2.4), (-.06, 0, 4.4), (.05, 0, 6.6), (0, 0, 8.2)], [.80, .66, .50, .35, .28, .20, .08], 12)
    for i in range(8): a = i*.785; s.tube([polar(a, .22, 2.3), polar(a, .46, 1.15), polar(a, .72, .45), polar(a, 1.15+.2*(i % 2), -.1)], [.12, .17, .18, .12], 7)
    C = [(0, 0, 8.3, 1.35, .75), (1.7, .2, 7.0, 1.15, .5), (-1.6, -.2, 7.3, 1.15, .5), (.2, -1.5, 6.3, 1.0, .45), (-.3, 1.5, 6.0, 1.05, .45)]
    for x, y, z, r, h in C[1:]: s.tube([(0, 0, z-.9), (x*.55, y*.55, z-.35), (x*.95, y*.95, z-.1)], [.13, .10, .05], 6)
    k.organic(s, 1400, 'barkpale', voxel=.07, deform=twist(.08, 8))
    for x, y, r, h in ((1.7, -.9, .15, .75), (-1.5, -1.2, .18, .95), (1.2, 1.4, .14, .6), (-1.9, .5, .12, .5)): k.lathe([(r*1.5, -.1), (r, h*.6), (r*.7, h*.92), (r*.2, h)], 7, 'barkpale', (x, y, 0))
    for x, y, z, r, h in C: k.L.clump((x, y, z), (r, r, h), 'cypress', None, 'conifer', .12, .45, dens=.9); k.L.strands((x, y, z), (r, r, h), 'sage', 3 if foliage.LIGHT else 6, 1.5, .34)
    return k
@asset('Tree_Mangrove', 1024)
def f():
    k = Kit(336); s = Kit(336); s.tube([(0, 0, 1.5), (.1, 0, 2.6), (-.05, 0, 3.6)], [.30, .24, .16], 9)
    for i in range(10): a = i*.63; q = 1.35+.35*(i % 3); s.tube([polar(a, .10, 2.0-.12*(i % 3)), polar(a, q*.55, 1.65-.2*(i % 2)), polar(a+.08, q*.9, .8), polar(a+.1, q, -.15)], [.13, .11, .085, .06], 6)
    C = [(0, 0, 4.7, 1.25, .8), (1.3, -.2, 4.0, 1.0, .62), (-1.25, .2, 4.1, 1.0, .62), (.1, 1.2, 3.9, .95, .6), (0, -1.2, 3.8, .95, .6)]
    for x, y, z, r, h in C: s.tube([(0, 0, 3.0), (x*.5, y*.5, 3.45), (x*.9, y*.9, z-.15)], [.15, .11, .05], 6)
    k.organic(s, 1200, 'barkjungle', voxel=.055, deform=ground)
    for x, y, z, r, h in C: k.L.clump((x, y, z), (r, r, h), 'leaf', None, 'birch', .14, .35, dens=.85)
    return k
@asset('Tree_Gnarled', 1024)
def f():
    k = Kit(337); s = Kit(337); A = (0, 0, -.1), (.22, 0, .7), (.12, .05, 1.5), (.45, 0, 2.2)
    s.tube(A, [.60, .46, .40, .33], 11); s.tube([(.30, 0, 1.9), (.85, .05, 2.7), (.95, .02, 3.5), (1.55, 0, 4.1)], [.30, .21, .165, .09], 8); s.tube([(.25, .02, 1.7), (-.35, .1, 2.35), (-.55, .1, 3.1), (-1.15, .15, 3.6)], [.27, .19, .165, .08], 8)
    for i in range(9): a = i*.698; q = 1.2+.5*(i % 3); s.tube([(.05, 0, .75), polar(a, .5, .42), polar(a+.22, .5+q*.5, .24+.12*(i % 2)), polar(a-.12, .5+q, -.10)], [.27, .23, .16, .07], 7)
    for p, a, L, w, e in (((.90, .04, 3.1), .9, 1.3, .12, .5), ((.88, .04, 2.9), 5.2, 1.4, .13, .3), ((1.3, .01, 3.85), 2.2, 1.1, .10, .9), ((1.5, 0, 4.05), .1, 1.0, .09, .5), ((1.5, 0, 4.05), 5.6, .9, .08, .9), ((-.50, .1, 2.9), 4.2, 1.3, .12, .4), ((-.52, .1, 3.0), 1.9, 1.2, .11, .5), ((-1.1, .15, 3.55), 3.3, 1.1, .09, .5), ((-1.1, .15, 3.55), 2.2, .9, .08, 1.1)):
        P = limb(s, p, (math.cos(a), math.sin(a), e), L, w, 5, .75, .10, .16)
        for j, da in ((2, 1.0), (3, -.95)): limb(s, P[j], (math.cos(a+da), math.sin(a+da), .55), L*.50, w*.52, 3, .6, .12, .15)
    k.organic(s, 1700, 'barkblack', voxel=.055, deform=twist(.10, 4)); return k
@asset('Tree_StumpMossy', 512)
def f():
    k = Kit(338); s = Kit(338); s.tube([(0, 0, -.1), (0, 0, .45), (.02, 0, 1.0)], [.74, .55, .52], 12)
    for i in range(7): a = i*.898; s.tube([polar(a, .30, .55), polar(a, .75, .28), polar(a+.1, 1.25+.18*(i % 2), -.12)], [.24, .17, .06], 7)
    s.prism([(-.30, .7), (.26, .7), (.24, 1.12), (.12, 1.28), (.05, 1.62), (-.07, 1.34), (-.20, 1.42), (-.29, 1.1)], .17, 'barkmoss', (.12, .43, 0), (0, 0, -8)); k.organic(s, 520, 'barkmoss', voxel=.05, deform=twist(.05, 7)); k.lathe([(.48, 0), (.44, .035)], 16, 'woodend', (.02, 0, 1.0))
    for a in (3.6, 4.9, .4): k.L.flat(polar(a, .95, .05), .42, 'moss', 'mosspad', .6, .08)
    for a in (4.2, 5.6, 2.9): k.L.cross(polar(a, .95), .42, .46, 'meadow', 'meadow', 2)
    for x, y, h, r in ((.62, -.62, .30, .13), (.80, -.46, .20, .09), (.50, -.78, .17, .08)): toadstool(k, x, y, h, r, 'mushorange')
    return k
@asset('Tree_LogMossy', 512)
def f():
    k = Kit(339); s = Kit(339); s.tube([(-2.4, 0, .36), (-1.2, .08, .38), (.2, -.05, .36), (1.6, .05, .33), (2.4, 0, .31)], [.42, .38, .36, .32, .28], 11); s.tube([(.7, 0, .5), (.95, .4, .85), (1.05, .62, 1.25)], [.14, .10, .04], 6); s.tube([(-1.3, -.1, .5), (-1.45, -.55, .75), (-1.4, -.8, 1.0)], [.12, .08, .03], 6); k.organic(s, 480, 'barkmoss', voxel=.05, deform=ground)
    for x, r, g in ((-2.40, .37, -90), (2.40, .24, 90)): k.lathe([(r, 0), (r*.92, .03)], 12, 'woodend', (x, 0, .36 if x < 0 else .31), (0, g, 0))
    for x, y in ((-1.7, -.5), (-.4, -.55), (1.2, -.5), (.3, .5)): k.L.flat((x, y, .04), .45, 'moss', 'mosspad', .6, .08)
    for x, y in ((-2.2, -.45), (.5, -.52), (1.9, .4)): k.L.cross((x, y, 0), .45, .5, 'meadow', 'meadow', 2)
    for x, y, h, r in ((-.75, -.55, .24, .11), (-.58, -.66, .16, .08)): toadstool(k, x, y, h, r, 'mushorange')
    return k
# --- ground plants ----------------------------------------------------------------
def toadstool(k, x, y, h, r, cap, n=9, glow=None, stem='mushcream', lean=0):
    """A round cap on a pale stem. glow names the light of the spots and of the gills under the cap."""
    with k.at(T(x, y, 0)@R(lean, lean*.6, 0)):
        k.lathe([(r*.42, -.03), (r*.26, h*.35), (r*.22, h*.8), (r*.30, h)], 7 if n > 9 else 5, stem, caps=False); k.lathe([(r*.28, h-.02*h), (r*.92, h-.16*r)], n, glow or stem, caps=False); prof = [(r*.92, h-.18*r), (r, h-.04*r), (r*.90, h+.26*r), (r*.58, h+.54*r), (.01, h+.68*r)]
        k.lathe(prof if n > 9 else prof[1:2]+prof[2:], n, cap, caps=False)
        if glow:
            for i, (q, z, w) in enumerate(((.74, .42, .15), (.74, .42, .10), (.76, .40, .13), (.74, .42, .11), (.76, .40, .14), (.30, .625, .13))): a = i*1.257+.4+x*9; k.lathe([(r*w, 0), (r*w*.6, r*.06)], 6, glow, polar(a, r*q, h+z*r), ((0, 48, math.degrees(a)) if i < 5 else (0, 12, math.degrees(a))))
@asset('Plant_Toadstools', 512)
def f():
    k = Kit(340)
    for x, y, h, r, l in ((0, 0, .95, .44, 2), (.50, -.12, .58, .27, 8), (-.42, -.20, .50, .24, -7), (.18, -.45, .28, .15, 5), (-.14, .42, .36, .17, -6)): toadstool(k, x, y, h, r, 'mushorange', 14 if r > .2 else 9, 'glowamber' if r > .2 else None, lean=l)
    for x, y in ((.35, .2), (-.35, .15), (-.1, -.45), (.62, -.4)): k.L.cross((x, y, 0), .34, .4, 'meadow', 'meadow', 2)
    return k
@asset('Plant_GhostCaps', 512)
def f():
    k = Kit(362)
    for x, y, h, r, l in ((0, 0, 1.15, .36, 3), (.40, -.10, .75, .25, 9), (-.36, -.14, .62, .22, -9), (.14, -.42, .34, .14, 6), (-.12, .36, .46, .17, -5)): toadstool(k, x, y, h, r, 'mushghost', 14 if r > .2 else 9, 'glowdim' if r > .2 else None, 'mushghost', l)
    for x, y in ((.30, .2), (-.32, .15), (-.1, -.42)): k.L.cross((x, y, 0), .30, .36, 'leafteal', 'meadow', 2)
    return k
@asset('Plant_CurlFern', 256)
def f():
    k = Kit(363)                                           # Young fern tips roll up like watch springs.
    for i in range(6):
        a = i*1.047+.2; h = .85+.28*(i % 3); c = polar(a, .42, h); R0 = .17; P = [polar(a, .03), polar(a, .10, h*.45), polar(a, .20, h*.85)]
        for j in range(9): t = j/8; b = math.pi*(.95-2.6*t); q = R0*(1-.72*t); P.append(c+polar(a, math.cos(b)*q, math.sin(b)*q))
        k.tube(P, [.028]*3+[.028-.0015*j for j in range(9)], 4, 'bamboo', False)
    paddles(k, 7, 0, .95, .42, 'fernteal', 'frond', .35, .75, .9, .5, 3, .2, .05); return k
@asset('Plant_DwarfBirch', 256)
def f():
    k = Kit(341)
    for i in range(7): a = i*.9; k.tube([(0, 0, -.02), polar(a, .30, .20), polar(a, .52, .40)], [.025, .018, .006], 4, 'barkspruce'); k.L.cross(polar(a, .36, .06), .52, .62, 'heathred', 'heath' if i % 2 else 'heath_b', 1, .5)
    k.L.cross((0, 0, .05), .62, .72, 'heathred', 'heath', 2); return k
@asset('Plant_ArcticWillow', 256)
def f():
    k = Kit(342)
    for x, y, r in ((0, 0, .46), (.48, -.12, .34), (-.42, -.15, .34)): k.L.clump((x, y, .12), (r, r, r*.46), 'sage', .34, 'heath', .1, .4, dens=.7, low=1.4)
    return k
@asset('Plant_Heather', 256)
def f():
    k = Kit(343)
    for i, (x, y) in enumerate(((0, 0), (.32, -.1), (-.28, -.12), (.05, .30), (.08, -.32))): k.L.cross((x, y, 0), .40, .50, 'violet' if i % 3 else 'heath', 'heath' if i % 2 else 'heath_b', 2, .3)
    return k
@asset('Plant_CottonGrass', 256)
def f():
    k = Kit(344); k.L.cross((0, 0, 0), .34, .55, 'hay', 'meadow', 3)
    for x, y in ((0, 0), (.14, .08), (-.13, .05)): k.L.cross((x, y, 0), .62, .34, 'white', 'cotton', 2, .2, .35, 1.)
    return k
@asset('Plant_Tussock', 256)
def f(): k = Kit(345); k.L.flat((0, 0, .02), .34, 'litterdark', 'mosspad', .5, .16); k.L.cross((0, 0, .10), .46, .72, 'hay', 'meadow', 3, .35); k.L.cross((.05, .03, .10), .36, .55, 'meadow', 'meadow', 2, .3); return k
@asset('Plant_MossPatch', 256)
def f():
    k = Kit(346)
    for x, y, r, t in ((0, 0, .60, .6), (.62, -.22, .38, .75), (-.55, .28, .34, .5)): k.L.flat((x, y, .02), r, 'moss' if t != .5 else 'mosscool', 'mosspad', t, .12)
    return k
@asset('Plant_LichenCushion', 256)
def f():
    k = Kit(347)
    for x, y, r in ((0, 0, .46), (.46, .10, .30)): k.L.flat((x, y, .02), r, 'lichen', 'mosspad', .75, .14)
    for x, y in ((0, 0), (.26, -.18), (-.24, .14)): k.L.cross((x, y, .03), .22, .42, 'lichen', 'lichen', 2, .4)
    return k
@asset('Plant_MeadowShort', 256)
def f():
    k = Kit(348)
    for x, y, h in ((0, 0, .26), (.26, .10, .22), (-.22, .14, .24), (.05, -.26, .22)): k.L.cross((x, y, 0), h, .46, 'meadow', 'meadow', 2, .4)
    return k
@asset('Plant_MeadowTall', 256)
def f():
    k = Kit(349)
    for x, y, h in ((0, 0, .72), (.22, .08, .60), (-.18, .12, .64), (.04, -.22, .55)): k.L.cross((x, y, 0), h, h*.95, 'meadow', 'meadow', 2, .22)
    return k
@asset('Plant_MeadowSeed', 256)
def f():
    k = Kit(350); k.L.cross((0, 0, 0), .60, .62, 'meadow', 'meadow', 2)
    for x, y, h in ((0, 0, 1.05), (.18, -.10, .92), (-.16, .10, .96)): k.L.cross((x, y, 0), h, h*.85, 'hay', 'seed', 2, .12)
    return k
@asset('Plant_SavannaGrass', 256)
def f():
    k = Kit(351); k.L.cross((0, 0, 0), .80, .95, 'hay', 'meadow', 3, .3)
    for x, y, h in ((.05, 0, 1.45), (-.12, .10, 1.25)): k.L.cross((x, y, 0), h, h*.80, 'hay', 'seed', 2, .15)
    return k
def bloom(k, x, y, h, r, paint, t=.85): k.L.cross((x, y, 0), h, .05, 'meadow', 'blade', 1, .1); k.L.flat((x, y, h), r, paint, 'daisy', t, -.03, (k.u(-.3, .3), k.u(-.5, .1)))
@asset('Plant_Wildflowers', 256)
def f():
    k = Kit(352); k.L.cross((0, 0, 0), .34, .60, 'meadow', 'meadow', 2); L = k.L; old = foliage.LIGHT; foliage.LIGHT = True
    for i, (x, y) in enumerate(((0, .05), (.26, -.05), (-.24, -.02), (.10, -.28), (-.12, -.26), (.30, .24), (-.28, .26), (.02, .34))): L.cross((x, y, 0), .36+.09*(i % 3), .035, 'meadow', 'blade', 1, 0); L.flat((x, y, .34+.09*(i % 3)), .10, ('white', 'poppy', 'yellow')[i % 3], 'daisy', .85, 0, (k.u(-.3, .3), k.u(-.4, .1)))
    foliage.LIGHT = old
    for x, y in ((.25, .1), (-.22, .12), (0, -.26)): L.cross((x, y, 0), .46, .38, 'meadow', 'meadow', 2)
    return k
@asset('Plant_Lupins', 256)
def f():
    k = Kit(353)
    for i, (x, y, h) in enumerate(((0, 0, .95), (.26, -.10, .78), (-.24, -.06, .82))): k.L.cross((x, y, 0), h, h*.42, ('violet', 'blossom', 'violet')[i], 'lupin', 2, .1, .35, .95)
    [k.L.cross((x, y, 0), .36, .46, 'meadow', 'meadow', 2) for x, y in ((0, -.06), (.27, -.14), (-.25, -.1))]; return k
@asset('Plant_Clover', 256)
def f():
    k = Kit(354)
    for x, y, r in ((0, 0, .38), (.45, .12, .30), (-.30, .34, .28)): k.L.flat((x, y, .05), r, 'meadow', 'clover', .65, .06)
    return k
@asset('Plant_LeafLitter', 256)
def f():
    k = Kit(355)
    for x, y, r, p in ((0, 0, .62, 'litter'), (.55, .30, .46, 'litterdark'), (-.42, -.34, .44, 'litter')): k.L.flat((x, y, .02+.01*(p == 'litter')), r, p, 'litter', .6, .04)
    return k
@asset('Plant_ElephantEar', 256)
def f():
    k = Kit(356)
    for i in range(9):
        a = i*2.399; t = i/8; el = .55+.75*t; h = .55+.75*t; p = polar(a, .50*(1.25-t*.7), h); k.tube([(0, 0, -.02), polar(a, .16, h*.6), p], [.028, .022, .014], 4, 'bamboo'); d = Vector((math.cos(a), math.sin(a), -.35)).normalized(); k.L.frond(p-d*.10, d, .78, .74, 'jungle' if i % 3 else 'junglepale', 'ear', .5, 2, .55+.2*t, .85+.12*t, .18)
    return k
@asset('Plant_JungleUndergrowth', 256)
def f():
    k = Kit(357)
    for x, y, r, p in ((0, 0, .72, 'jungle'), (.75, -.15, .52, 'junglepale'), (-.68, -.05, .55, 'jungle'), (.1, -.62, .45, 'junglepale')): k.L.clump((x, y, .32*r/.6), (r, r, r*.72), p, None, None, .14, .3, dens=.75)
    return k
@asset('Plant_Heliconia', 256)
def f():
    k = Kit(358); paddles(k, 8, 0, 1.75, .46, 'junglepale', 'banana', .85, 1.42, .75, 0, 3, .3, .10)
    for a, h in ((.6, 1.35), (2.9, 1.15), (4.6, 1.25)):
        p = polar(a, .24, 0); k.tube([polar(a, .05), p+Vector((0, 0, h*.6)), p*1.5+Vector((0, 0, h))], [.02, .018, .012], 4, 'bamboo')
        for j in range(5): q = p*(1.2+.08*j)+Vector((0, 0, h*(.62+.09*j))); s = 1 if j % 2 else -1; k.L.frond(q, (s*math.sin(a)*.8, -s*math.cos(a)*.8, .55), .30-.03*j, .12, 'poppy', 'petal', .1, 1, .45, .95, 0)
    return k
@asset('Plant_Liana', 256)
def f():
    k = Kit(359); H = 6.; P = [(.22*math.sin(i*.9), .22*math.cos(i*.9), H*i/12) for i in range(13)]; k.tube(P, [.055]*13, 5, 'barkjungle'); k.tube([(-x*.9, -y*.9, z) for x, y, z in P], [.035]*13, 4, 'barkjungle')
    for i in range(7): a = i*2.0; p = polar(a, .16, H-.4*i); k.L.quadstrip([p, p+polar(a, .12, -1.1), p+polar(a, .10, -2.1)], polar(a+1.5), .52, 'vine', [ramp('junglepale', x) for x in (.9, .65, .4)], [(math.cos(a), math.sin(a), .6)]*3, v0=1., v1=0.)
    return k
@asset('Plant_LilyPads', 256)
def f():
    k = Kit(360)
    for i, (x, y, r) in enumerate(((0, 0, .42), (.70, .15, .33), (-.55, .38, .30), (.25, -.62, .34), (-.55, -.40, .26), (.85, -.48, .20))): k.L.flat((x, y, .02+.004*i), r, 'pad', 'pad', .55+.05*(i % 3), .01, spread=.05)
    for x, y in ((.12, .05), (-.50, .42)):
        for q in range(6): a = q*1.047; k.L.frond((x, y, .05), (math.cos(a), math.sin(a), .85), .19, .11, 'blossom', 'petal', -.2, 1, .55, 1., 0)
    return k
@asset('Plant_Cattails', 256)
def f():
    k = Kit(361); r = k.r
    for i in range(3): k.L.cross((r.uniform(-.25, .25), r.uniform(-.2, .2), 0), 1.35, 1.0, 'meadow', 'meadow', 2, .1)
    for i in range(6): x, y, h = r.uniform(-.38, .38), r.uniform(-.28, .28), r.uniform(1.4, 2.0); k.tube([(x, y, -.02), (x*1.1, y*1.1, h)], [.012, .010], 3, 'bamboo', False); k.lathe([(.015, 0), (.05, .04), (.05, .26), (.012, .30)], 6, 'bark', (x*1.1, y*1.1, h-.08), caps=False)
    return k
# --- thickets: one piece of the dense wall between two biomes, about 6 m wide, 3 m deep and 6 m tall -------------
def thorns(k, paint, z=.34, n=5, r=.62):
    """Bushes along both long sides, so no gap shows between the trunks."""
    if foliage.LIGHT: n, r, z = 3, .95, .62
    for i in range(n):
        for side in (-1, 1): x = -2.5+5*i/(n-1)+side*.28; k.L.clump((x, side*1.12+k.u(-.1, .1), z), (r*k.u(.9, 1.15), r*.8, r*k.u(.75, 1.)), paint, None, None, .14, .3, dens=.6)
SPOTS = ((-2.25, -.35, 5.1), (-1.15, .55, 6.2), (-.1, -.5, 5.5), (.95, .45, 6.4), (2.15, -.25, 5.3))
def conifer_thicket(k, snow):
    """Five wide trees, with young ones in front and behind that hide the trunks."""
    for x, y, h in SPOTS:
        with k.at(T(x, y)): conifer(k, h, 1.42, 9, foot=.05, m0=5 if foliage.LIGHT else 7, snow=snow)
    if foliage.LIGHT: return k
    for i, x in enumerate((-2.75, -1.6, -.55, .5, 1.55, 2.7)):
        with k.at(T(x, 1.05*(-1)**i)): conifer(k, 1.9+.25*(i % 3), .85, 4, foot=.02, m0=6, snow=snow, thick=.004)
    return k
@asset('Tree_ThicketConifer', 256)
def f(): return conifer_thicket(Kit(370), False)
@asset('Tree_ThicketSnow', 256)
def f(): return conifer_thicket(Kit(371), True)
def leafy_thicket(k, paint, bark, bush):
    for i, (x, y, h) in enumerate(SPOTS):
        k.tube([(x, y, -.05), (x+.06, y, h*.4), (x, y, h*.8)], [.13, .10, .05], 6, bark)
        k.L.clump((x, y, h-.75), (1.02, .98, .72), paint, None, None, .14, .3, dens=.75); foliage.LIGHT and i % 2 or k.L.clump((x+.45*(-1)**i, -y*.9, h*.5), (.88, .80, .62), paint, None, None, .14, .3, dens=.7)
    thorns(k, bush); return k
@asset('Tree_ThicketLeafy', 256)
def f(): return leafy_thicket(Kit(372), 'beech', 'barkbeech', 'birch')
@asset('Tree_ThicketJungle', 256)
def f():
    k = leafy_thicket(Kit(373), 'jungle', 'barkjungle', 'junglepale')
    for x, y in ((-1.7, -1.2), (.4, -1.35), (2.3, -1.1)):
        with k.at(T(x, y, 0)): paddles(k, 6, .1, 2.0, .62, 'fernteal' if x > 2 else 'junglepale', 'banana', .7, 1.35, .9, x, 3)
    return k
