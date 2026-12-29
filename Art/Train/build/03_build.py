"""Builds every game object of the train from the retopologised shells plus hand-placed parts.
LOW holds the game meshes. HIGH holds plates, seams and rivets that are only painted onto the hull textures."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils.bvhtree import BVHTree
from nt_kit import *
from nt_dims import *
WORK = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
UP = V(0, 0, 1)
EXPORT_LOC = {}
PIPE_ENDS = {}          # both ends of every pipe, so check_structure.py can tell whether they lead into something


def load_quads(name):
    vs, fs = [], []
    for l in open(os.path.join(WORK, name + "_low.obj")):
        t = l.split()
        if t and t[0] == "v":
            vs.append(tuple(map(float, t[1:4])))
        elif t and t[0] == "f":
            fs.append([int(q.split("/")[0]) - 1 for q in t[1:]])
    me = bpy.data.meshes.new(name + "_low")
    me.from_pydata(vs, [], fs)
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    return me


# ------------------------------------------------------------------ shared pieces

def panels(p, quad, rng, size=2.8, th=0.012, gap=0.065, role="Iron", lift=0.0):
    """Covers a flat four-sided area with plates. Real rivets go on afterwards, along the same seams (see joint)."""
    a, b, c, d = [Vector(q) for q in quad]
    n = (b - a).cross(d - a).normalized()
    P = lambda u, v: a.lerp(b, u).lerp(d.lerp(c, u), v)
    if role != "Deck":                                   # dark backing, so the seams between plates read as drawn lines
        p.poly([P(u, v) + n * (lift + 0.004) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))], "Dark")
    lu, lv = ((b - a).length + (c - d).length) / 2, ((d - a).length + (c - b).length) / 2

    def split(u0, v0, u1, v1):
        w, h = (u1 - u0) * lu, (v1 - v0) * lv
        if max(w, h) < size * (0.9 + 0.5 * rng.random()):
            gu, gv = gap / 2 / lu, gap / 2 / lv
            q = [P(u0 + gu, v0 + gv), P(u1 - gu, v0 + gv), P(u1 - gu, v1 - gv), P(u0 + gu, v1 - gv)]
            t = th * (0.7 + 0.8 * rng.random())
            p.slab(q, n, t, role, bev=0.014, lift=lift, tint=rng.random())
            return
        k = 0.38 + 0.24 * rng.random()
        if w > h:
            m = u0 + (u1 - u0) * k
            split(u0, v0, m, v1); split(m, v0, u1, v1)
        else:
            m = v0 + (v1 - v0) * k
            split(u0, v0, u1, m); split(u0, m, u1, v1)
    split(0, 0, 1, 1)


def ladder(p, lo, hi, side, out, top=0.9, w=0.8, off=0.2):
    """Climbable ladder, held `off` metres from the hull on six feet. `side` is the direction across the rungs and `out` points away from the hull."""
    lo, hi, side, out = map(Vector, (lo, hi, side, out))
    for s in (-1, 1):
        a, b = lo + side * s * w / 2, hi + side * s * w / 2
        c = b + UP * top - Vector((out.x, out.y, 0)).normalized() * 0.32
        p.beam(a + out * off, b + out * off, 0.13, 0.13, "IronDark", up=out)
        p.beam(b + out * off, c, 0.13, 0.12, "IronDark", up=out)
        p.beam(c, Vector((c.x, c.y, hi.z)) - Vector((out.x, out.y, 0)).normalized() * 0.3, 0.13, 0.12, "IronDark", up=out)
        for t in (0.06, 0.5, 0.94):
            q = a.lerp(b, t)
            p.beam(q + out * off, q - out * 0.03, 0.07, 0.07, "IronDark", up=side)
            foot = Matrix((side, out.cross(side), out)).transposed()
            p.box(q + out * 0.015, (0.17, 0.2, 0.05), "IronDark", rot=foot)
    n = round((hi - lo).length / 0.42)
    for i in range(n + 1):
        q = lo.lerp(hi, (i + 0.4) / (n + 0.6)) + out * off
        p.cyl(q - side * w / 2, q + side * w / 2, 0.05, "Copper", n=6)


def rail(p, a, b, h=0.95, role="IronDark", caps=False):
    """Dark posts and bars under a round copper handrail."""
    a, b = Vector(a), Vector(b)
    n = max(1, round((b - a).length / 1.9))
    d = (b - a).normalized()
    rot = Matrix.Rotation(math.atan2(d.y, d.x), 3, "Z")
    for i in range(n + 1):
        q = a.lerp(b, i / n)
        p.box(q + UP * (h - 0.04) / 2, (0.13, 0.13, h - 0.04), role, rot=rot)
        p.box(q + UP * 0.03, (0.26, 0.26, 0.06), role, rot=rot)
    p.cyl(a + UP * h - d * 0.09, b + UP * h + d * 0.09, 0.082, "RailTop", n=8)
    for q in (a, b):
        p.lathe(q + UP * h - d * 0.11, d, [(0.0, 0), (0.115, 0.0), (0.115, 0.22), (0, 0.22)], "RailTop", n=8)
        if caps:
            p.lathe(q + UP * (h + 0.04), UP, [(0.1, 0), (0.12, 0.12), (0, 0.24)], "RailTop", n=8)
    for k in (0.62, 0.32):
        p.beam(a + UP * h * k, b + UP * h * k, 0.05, 0.065, role)


def pipe(p, pts, r, role="Copper", n=8, collar=True, ends=(True, True)):
    """Plumbing: straight runs, round elbows, and a collar at both sides of every elbow."""
    P = [Vector(q) for q in pts]
    path, rings = [P[0]], []
    PIPE_ENDS.setdefault(p.name, []).extend((p.xf @ q, (p.xf.to_3x3() @ (q - o)).normalized(), r) for q, o in ((P[0], P[1]), (P[-1], P[-2])))
    if ends[0]:
        rings.append((P[0], (P[1] - P[0]).normalized()))
    for a, b, c in zip(P, P[1:], P[2:]):
        u, v = (a - b), (c - b)
        k = min(2.4 * r, 0.45 * u.length, 0.45 * v.length)
        s, e = b + u.normalized() * k, b + v.normalized() * k
        path += [s.lerp(b, 0) * (1 - q) ** 2 + b * 2 * q * (1 - q) + e * q ** 2 for q in (0, 0.33, 0.67, 1)]
        rings += [(s + u.normalized() * r * 0.5, u.normalized()), (e + v.normalized() * r * 0.5, v.normalized())]
    path.append(P[-1])
    if ends[1]:
        rings.append((P[-1], (P[-2] - P[-1]).normalized()))
    p.tube(path, r, role, n=n)
    if collar:
        for q, d in rings:
            p.lathe(q - d * r * 0.3, d, [(r * 0.9, 0), (r * 1.38, 0), (r * 1.38, r * 0.7), (r * 0.9, r * 0.7)], role, n=n)


def valve(p, c, axis, r=0.24, role="Bronze"):
    """Hand wheel on a short stem."""
    c, z = Vector(c), Vector(axis).normalized()
    x = z.orthogonal().normalized(); y = z.cross(x)
    p.cyl(c, c + z * 0.16, 0.05, role, n=6)
    p.lathe(c + z * 0.16, z, [(r * 0.78, -0.035), (r, -0.035), (r, 0.035), (r * 0.78, 0.035)], role, n=12, close=True)
    for i in range(4):
        d = x * math.cos(i * math.pi / 2) + y * math.sin(i * math.pi / 2)
        p.beam(c + z * 0.16, c + z * 0.16 + d * r * 0.85, 0.05, 0.05, role, up=z)


def flange(p, c, axis, r, role="Bronze", dome=0.0):
    """Riveted round port, as on the ends of the cars in the second concept."""
    p.lathe(c, axis, [(r, 0), (r, 0.07), (r * 0.74, 0.1), (r * 0.7, 0.05), (r * 0.42, 0.05 + dome), (0, 0.07 + dome)], role, n=14)


def flat_dir(axis, n, d):
    """Round shapes are made of n flat strips. Returns the middle direction of the strip nearest to d, where a rivet sits flat."""
    z = Vector(axis).normalized(); x = z.orthogonal().normalized(); y = z.cross(x)
    i = round(math.atan2(Vector(d).dot(y), Vector(d).dot(x)) / (2 * math.pi / n) - 0.5) + 0.5
    return x * math.cos(2 * math.pi * i / n) + y * math.sin(2 * math.pi * i / n)


def band(p, c, axis, r, w, role="Bronze", n=20, bolts=0, th=0.07):
    """Bronze hoop round a pipe, chimney or tank, with bolt heads."""
    c, z = Vector(c), Vector(axis).normalized()
    p.lathe(c, z, [(r - 0.03, -w / 2), (r + th, -w / 2), (r + th, w / 2), (r - 0.03, w / 2)], role, n=n)
    x = z.orthogonal().normalized(); y = z.cross(x)
    for i in range(bolts):
        a = 2 * math.pi * (i + 0.5) / bolts
        d = x * math.cos(a) + y * math.sin(a)
        d = flat_dir(z, n, d)
        p.rivet(c + d * (r + th * 0.95), d, min(0.07, w * 0.33), role)


def grate(p, x0, x1, y0, y1, z, step=0.3, bar=0.07, frame="IronDark", role="Deck"):
    """Flat diamond grating. Only painted on, so the floor stays flat and calm."""
    q = lambda x, y, h=0.0: V(x, y, z + h)
    p.poly([q(x0, y0, 0.006), q(x1, y0, 0.006), q(x1, y1, 0.006), q(x0, y1, 0.006)], "IronDark", tint=0.1)
    w, d = x1 - x0, y1 - y0
    for sg in (1, -1):
        k = -d
        while k < w:
            a, b = max(0.0, k), min(w, k + d)            # the bar runs from (a, a-k) to (b, b-k)
            if b - a > 0.05:
                ya, yb = a - k, b - k
                if sg < 0: ya, yb = d - ya, d - yb
                p.beam(q(x0 + a, y0 + ya, 0.012), q(x0 + b, y0 + yb, 0.012), bar, 0.012, role)
            k += step * 1.414
    for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        p.beam(q(*a, 0.02), q(*b, 0.02), 0.13, 0.03, frame)


def trim(p, a, b, n1, n2, w=0.26, th=0.05, role="IronDark", rivets=True, step=1.1, head=0.085):
    """Riveted angle iron over a hull edge. n1 and n2 are the normals of the two faces that meet there."""
    a, b, n1, n2 = map(Vector, (a, b, n1, n2))
    e = (b - a).normalized()
    m = (n1 + n2).normalized() * (th / max(0.35, (n1 + n2).normalized().dot(n1)))
    t1 = e.cross(n1); t1 = t1 if t1.dot(n2) < 0 else -t1
    t2 = e.cross(n2); t2 = t2 if t2.dot(n1) < 0 else -t2
    c = 0.028 if role == "Bronze" else 0.02                 # worn edges: a narrow flat along every corner, which catches the light
    head = min(head, (w * 0.48 - c) / 1.18)
    sec = [m + t1 * c, t1 * (w - c) + n1 * th, t1 * w + n1 * (th - c), t1 * w - n1 * 0.02, -m * 0.4,
           t2 * w - n2 * 0.02, t2 * w + n2 * (th - c), t2 * (w - c) + n2 * th, m + t2 * c]
    ra, rb = p._verts([a + s for s in sec]), p._verts([b + s for s in sec])
    f = p.bm.faces.new; k = len(sec)
    fs = [f((ra[i], ra[(i + 1) % k], rb[(i + 1) % k], rb[i])) for i in range(k)]
    for r in (ra, rb):
        fs += [f((r[4], r[1], r[2], r[3])), f((r[4], r[8], r[0], r[1])), f((r[4], r[5], r[6], r[7])), f((r[4], r[7], r[8]))]
    p._closed(fs)
    p._finish(fs, role)
    if rivets:
        p.rivets(a + t1 * w * 0.52 + n1 * th, b + t1 * w * 0.52 + n1 * th, n1, step, head, role, inset=0.3)
        p.rivets(a + t2 * w * 0.52 + n2 * th, b + t2 * w * 0.52 + n2 * th, n2, step, head, role, inset=0.3)


def corner_angle(p, a, b, n1, n2, w=0.2, th=0.045, role="IronDark", step=0.6):
    """Riveted angle iron in an inside corner, where one plate runs into another. n1 and n2 point out of the two plates."""
    a, b, n1, n2 = map(Vector, (a, b, n1, n2))
    e = (b - a).normalized()
    t1 = e.cross(n1); t1 = t1 if t1.dot(n2) > 0 else -t1
    t2 = e.cross(n2); t2 = t2 if t2.dot(n1) > 0 else -t2
    m = (n1 + n2) * (th / (1 + n1.dot(n2)))
    c = 0.018
    sec = [m, t1 * (w - c) + n1 * th, t1 * w + n1 * (th - c), t1 * w - n1 * 0.03, -m, t2 * w - n2 * 0.03, t2 * w + n2 * (th - c), t2 * (w - c) + n2 * th]
    ra, rb = p._verts([a + s for s in sec]), p._verts([b + s for s in sec])
    f = p.bm.faces.new; k = len(sec)
    fs = [f((ra[i], ra[(i + 1) % k], rb[(i + 1) % k], rb[i])) for i in range(k)]
    for r in (ra, rb):
        fs += [f((r[0], r[1], r[2], r[3])), f((r[0], r[3], r[4])), f((r[0], r[4], r[5])), f((r[0], r[5], r[6], r[7]))]
    p._closed(fs); p._finish(fs, role)
    for t, n in ((t1, n1), (t2, n2)):
        p.rivets(a + t * w * 0.56 + n * th, b + t * w * 0.56 + n * th, n, step, 0.055, role, inset=0.2)


def gusset(p, corner, along, down, th, role="IronDark"):
    """Three-cornered bracket plate. `along` runs out under the load and `down` runs back along the wall."""
    c, u, v = Vector(corner), Vector(along), Vector(down)
    n = u.cross(v).normalized() * th / 2
    tri = [c, c + u, c + u + v * 0.12, c + v + u * 0.12, c + v]
    p.prism([q - n for q in tri], [q + n for q in tri], role)


class Big:
    """Draws whatever is inside it larger, about one point. Props are oversized so they read from the game camera."""

    def __init__(self, p, c, k):
        self.p, self.c, self.k = p, Vector(c), k

    def __enter__(self):
        self.old = self.p.xf
        self.p.xf = self.old @ Matrix.Translation(self.c) @ Matrix.Scale(self.k, 4) @ Matrix.Translation(-self.c)

    def __exit__(self, *a):
        self.p.xf = self.old


def wall_lantern(p, at, n, k=1.5):
    """Lantern that hangs from an arm on a sloped wall. `at` is the wall behind the lantern and n points away from it."""
    at, n = Vector(at), Vector(n)
    out = V(n.x, n.y, 0).normalized(); side = UP.cross(out)
    wall = lambda h: at - out * (h * n.z / n.dot(out)) + UP * h        # the wall leans back as it goes up
    c = at + out * 0.36 - UP * 0.1
    top = 0.4 * k - 0.1 + 0.06                                         # just above the lantern's roof
    rot = Matrix((side, n.cross(side), n)).transposed()
    p.box(wall(top - 0.06) + n * 0.02, (0.24, 0.42, 0.06), "Bronze", rot=rot, bev=0.012)
    end = at + out * 0.44 + UP * (top + 0.08)
    p.beam(wall(top + 0.08) - out * 0.02, end, 0.09, 0.1, "Bronze", up=UP)
    p.beam(wall(top - 0.2) - n * 0.01, wall(top + 0.06) + out * 0.42, 0.07, 0.07, "Bronze", up=UP)
    p.box(V(c.x, c.y, at.z + top + 0.01), (0.07, 0.07, 0.14), "Bronze")
    with Big(p, c, k):
        lantern(p, c, 0.4)


def lantern(p, at, h=0.42):
    at = Vector(at)
    p.box(at + UP * 0.03, (0.2, 0.2, 0.06), "Bronze")
    p.box(at + UP * h / 2, (0.15, 0.15, h - 0.12), "Flame")
    p.box(at + UP * (h - 0.02), (0.24, 0.24, 0.1), "Bronze", taper=(0.35, 0.35))
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.box(at + V(sx * 0.085, sy * 0.085, h / 2), (0.03, 0.03, h - 0.1), "Bronze")


# ------------------------------------------------------------------ mitred bronze work

def _at(n, d, m, e, z):
    """Point at height z on two planes n.p = d and m.p = e."""
    a, b = d - n.z * z, e - m.z * z
    k = n.x * m.y - n.y * m.x
    return V((a * m.y - n.y * b) / k, (n.x * b - a * m.x) / k, z)


def mitred(p, line, prof, role="Bronze", ends=None):
    """One unbroken bar round several corners. `line` is a level row of points and `prof` lists (height, plane) pairs, where plane(i)
    gives the normal and distance of the plane that point of the section slides on along stretch i. Neighbouring stretches share corners."""
    n = len(line) - 1
    rows = []
    for k in range(n + 1):
        row = []
        for z, plane in prof:
            if 0 < k < n:
                a, b = plane(k - 1), plane(k)
            else:
                i = 0 if k == 0 else n - 1
                e = ends[0 if k == 0 else 1] if ends and ends[0 if k == 0 else 1] else (line[i + 1] - line[i]).normalized()
                a, b = plane(i), (e, e.dot(line[k]))
            row.append(_at(*a, *b, z))
        rows.append(p._verts(row))
    m = len(prof)
    fs = [p.bm.faces.new((a[i], a[(i + 1) % m], b[(i + 1) % m], b[i])) for a, b in zip(rows, rows[1:]) for i in range(m)]
    for r in (rows[0], rows[-1]):
        fs += [p.bm.faces.new((r[0], r[i], r[i + 1])) for i in range(1, m - 1)]
    p._closed(fs); p._finish(fs, role)
    return rows


def frame(p, pts, n, w, th, role="Bronze", lift=0.0, bev=0.03, rivet=0.085, step=0.9, inner=0.0, back=0.12):
    """Flat picture frame with mitred corners round a planar polygon. w reaches outwards from the points.
    inner > 0 adds a lower step of that width round the opening, the way a window bead holds the glass. back is how deep the frame reaches."""
    n = Vector(n).normalized(); P = [Vector(q) for q in pts]; c = sum(P, Vector()) / len(P); k = len(P)
    def off(d):
        out = []
        for i in range(k):
            a, b = (P[i] - P[i - 1]).normalized(), (P[(i + 1) % k] - P[i]).normalized()
            na, nb = a.cross(n), b.cross(n)
            if na.dot(P[i] - c) < 0: na, nb = -na, -nb
            s = (na + nb).normalized(); out.append(P[i] + s * (d / max(0.3, s.dot(na))))
        return out
    bead = [(0.0, lift - back), (0.0, lift + th * 0.35), (0.018, lift + th * 0.35 + 0.018), (inner, lift + th * 0.35 + 0.018)] if inner else [(0.0, lift - back)]
    prof = bead + [(inner, lift + th - bev), (inner + bev, lift + th), (w - bev, lift + th), (w, lift + th - bev), (w, lift - 0.12)]
    R_ = [p._verts([q + n * h for q in off(d)]) for d, h in prof]
    fs = [p.bm.faces.new((a[i], a[(i + 1) % k], b[(i + 1) % k], b[i])) for a, b in zip(R_, R_[1:]) for i in range(k)]
    face = (len(bead) + 1) * k
    for f in fs: f.normal_update()
    if fs[face].normal.dot(n) < 0: bmesh.ops.reverse_faces(p.bm, faces=fs)
    p._finish(fs, role)
    mid = off((w + inner) / 2)
    for i in range(k):
        a, b = mid[i] + n * (lift + th), mid[(i + 1) % k] + n * (lift + th)
        m = max(1, round((b - a).length / step))
        for j in range(m): p.rivet(a.lerp(b, j / m), n, rivet, role)


def seam(p, tree, a, b, off=0.16, w=0.045):
    """Plate seam across the hull: a dark line that hugs the surface, with a matching row of rivets on each plate.
    The rows fill the part of the seam that no edge iron covers, so they start and stop the same distance from every iron."""
    a, b = Vector(a), Vector(b); n = max(2, round((b - a).length / 0.5))
    on = lambda q: tree.find_nearest(q)[:2]
    pts = [on(a.lerp(b, i / n)) for i in range(n + 1)]
    for (q, nq), (r_, nr) in zip(pts, pts[1:]):
        s = (r_ - q).normalized().cross((nq + nr).normalized()) * w / 2
        f = [q - s + nq * 0.012, r_ - s + nr * 0.012, r_ + s + nr * 0.012, q + s + nq * 0.012]
        p.poly(f if (f[1] - f[0]).cross(f[3] - f[0]).dot(nq) > 0 else f[::-1], "Dark")

    def rows(full, mats):
        d = (b - a).normalized(); L = (b - a).length
        for k in (1, -1):
            free, m = [], 120
            for i in range(m + 1):
                q, nq = on(a + d * L * i / m); c, nc = on(q + d.cross(nq).normalized() * off * k)
                h = full.ray_cast(c + nc * 0.3, -nc, 0.4)
                free.append(h[0] is not None and (h[0] - c).length < 0.02 and mats[h[2]] != R["Dark"])
            runs, st = [], None
            for i, f in enumerate(free + [False]):
                if f and st is None: st = i
                if not f and st is not None: runs.append((st, i - 1)); st = None
            for i0, i1 in runs:
                u, v = L * i0 / m + 0.13, L * i1 / m - 0.13
                if v < u: continue
                c = max(1, round((v - u) / PITCH))
                for j in range(c + 1):
                    q, nq = on(a + d * (u + (v - u) * j / c)); z, nz = on(q + d.cross(nq).normalized() * off * k)
                    p.rivet(z, nz, RV_PLATE, "Iron", tint=0.5)
    p.late.append(rows)


def knuckle(p, node, arms, th=0.1, role="Bronze"):
    """Cast joint over a corner where several edge irons meet. Each arm is (direction, normal, normal, length, width)."""
    pts = []
    for e, n1, n2, l, w in arms:
        e = e.normalized(); q = node + e * l
        t1 = e.cross(n1); t1 = t1 if t1.dot(n2) < 0 else -t1
        t2 = e.cross(n2); t2 = t2 if t2.dot(n1) < 0 else -t2
        m = (n1 + n2).normalized() * (th / max(0.35, (n1 + n2).normalized().dot(n1)))
        for c in (q, node - e * 0.02):                     # the near section too, so no iron pokes out of the joint
            pts += [c + m, c + t1 * w + n1 * th, c + t2 * w + n2 * th, c + t1 * w - n1 * 0.05, c + t2 * w - n2 * 0.05]
    p.hull(pts, role)


# ------------------------------------------------------------------ hull parts used by both cars

LADDER_OFF = 0.46                                  # the engine's ladders stand clear of the steam main that runs behind them


def hull_common(p, engine):
    down = V(0, 0, -1)
    ex, ew, eb = end_x(DECK_HW), end_x(WAIST_HW), end_x(BOTTOM_HW)
    for s in (1, -1):
        n = slope_n(s)
        fd, fw = (6.6, 8.0) if engine else (ex, ew)
        nu = V(0, s * (WAIST_Z - BOTTOM_Z), -(WAIST_HW - BOTTOM_HW)).normalized()
        trim(p, slope(-ex, 1, s), slope(fd, 1, s), UP, n, w=0.4)
        for a, b in (((-ew, -DORMER_HW - 0.02), (DORMER_HW + 0.02, fw)) if not engine else ((-ew, fw),)):
            trim(p, slope(a, 0, s), slope(b, 0, s), n, nu)
        # Corner irons where the side meets the cut-back end.
        c = CHAMFER
        for sx in ((-1,) if engine else (-1, 1)):
            nc = V(sx, s * c, 0).normalized()
            trim(p, slope(sx * ew, 0, s), slope(sx * ex, 1, s), n, nc, w=0.24, th=0.042)     # each iron at a corner has its own thickness, so no two faces share a plane
            trim(p, slope(sx * ex, 1, s), (sx * H, s * GANG_HW, DECK_Z), UP, nc, w=0.22, th=0.034)
        if not engine:
            for k in (1, -1):
                # Rib beside the boarding bay. It carries the edge of the deck down to the cross-bearer under the floor.
                x = k * RIB_X
                p.beam(slope(x, 0.045, s, 0.07), slope(x, 0.93, s, 0.07), 0.2, 0.2, "IronDark", up=n, bev=0.022)
                for t, l in ((0.075, 0.3), (0.895, 0.26)):
                    q = [slope(x + a * 0.25, t + b * l / 6.4, s, 0.02) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                    q = q if (q[1] - q[0]).cross(q[3] - q[0]).dot(n) > 0 else [q[1], q[0], q[3], q[2]]
                    p.slab(q, n, 0.04, "IronDark", bev=0.012)
                    for a in (-1, 1): p.rivet(slope(x + a * 0.175, t, s, 0.06), n, RV_SMALL, "IronDark")
        for k in ((-1,) if engine else (1, -1)):
            joint(p, slope(k * (LADDER_X + 0.42), SEAM_T, s), slope(k * 6.4, SEAM_T, s), n, ends=0.1)
        for x in (-LADDER_X, LADDER_X):
            ladder(p, slope(x, 0.02, s), slope(x, 1.0, s), (1, 0, 0), n, off=LADDER_OFF if engine else 0.2)
            k = 1 if x > 0 else -1
            wall_lantern(p, slope(x + k * 1.05, 0.55, s), n)
            if not engine:
                pipe(p, [slope(x - k * 0.72, 0.18, s, -0.03), slope(x - k * 0.72, 0.18, s, 0.2), slope(x - k * 0.72, 0.62, s, 0.2), slope(x - k * 0.72, 0.62, s, -0.03)], 0.06)
        # Safety rails, open at the ladders.
        y = s * (DECK_HW - 0.16)
        g = 0.5
        runs = [(-ex + 0.1, -LADDER_X - g), (-LADDER_X + g, LADDER_X - g), (LADDER_X + g, (fd if engine else ex) - 0.1)]
        for a, b in runs:
            rail(p, (a, y, DECK_Z), (b, y, DECK_Z))
        for sx in ((-1,) if engine else (-1, 1)):
            rail(p, (sx * (ex - 0.12), y, DECK_Z), (sx * (end_x(OPEN_HW) - 0.12), s * OPEN_HW, DECK_Z), caps=True)
        for sx in ((-1,) if engine else (-1, 1)):
            # Plumbing on the cut-back ends. It stays shallow, because this is where cars meet in a curve.
            nc = V(sx, s * CHAMFER, 0).normalized()
            q = lambda y, z, o=0.0: V(sx * end_x(y), s * y, z) + nc * o
            flange(p, q(4.35, 2.05), nc, 0.42, "Copper", 0.05)
            for i in range(8):
                a = math.pi * i / 4; p.rivet(q(4.35, 2.05, 0.09) + V(-nc.y, nc.x, 0) * math.cos(a) * 0.365 + UP * math.sin(a) * 0.365, nc, 0.036, "Copper")
            joint(p, q(END_SEAM, 1.36), q(END_SEAM, DECK_Z - 0.24), nc)
            p.rivets(q(GANG_HW + 0.1, 1.3), q(6.0, 1.3), nc, PITCH, RV_PLATE, "Iron", inset=0.15)
            if sx > 0 and not engine:
                flange(p, q(3.0, 3.45), nc, 0.42, "Copper")
                pipe(p, [q(3.0, 3.45, 0.0), q(3.0, 3.45, 0.14), q(3.0, 2.35, 0.14), q(3.0, 2.35, 0.0)], 0.2, n=10)
                flange(p, q(3.0, 2.35), nc, 0.38, "Copper")
                frame(p, [q(3.65, 2.75), q(4.35, 2.75), q(4.35, 3.75), q(3.65, 3.75)], nc, 0.11, 0.05, role="IronDark", bev=0.012, rivet=0.034, step=0.5)
            else:
                flange(p, q(2.7, 3.7), nc, 0.24, "Copper"); flange(p, q(3.4, 2.7), nc, 0.24, "Copper")
                pipe(p, [q(2.7, 3.7, 0.0), q(2.7, 3.7, 0.16), q(3.4, 3.7, 0.16), q(3.4, 2.7, 0.16), q(3.4, 2.7, 0.0)], 0.09, ends=(False, False))
    # Frame and buffers under the hull.
    for s in (1, -1):
        p.box((0, s * 2.4, 0.86), (15.2 if not engine else 14.0, 0.45, 0.3), "IronDark")
        for sx in ((-1,) if engine else (-1, 1)):
            p.lathe((sx * (H - 0.02), s * 1.0, 1.35), (sx, 0, 0), [(0.34, 0), (0.34, 0.07), (0.2, 0.1), (0, 0.1)], "Bronze", n=12)
    for x in (-4.9, 4.9):
        p.box((x, 0, 0.92), (0.5, 11.2, 0.2), "IronDark")            # bolster: hands the weight of the car to the two bogies
        for s in (1, -1):
            p.box((x, s * TRACK_Y, 0.93), (1.0, 1.0, 0.2), "IronDark")
    for s in (1, -1):
        # Side sill with a truss rod below it, the way old carriages were kept from sagging between their wheels.
        y = s * 5.72
        p.box((0, y, 0.93), (11.2, 0.22, 0.24), "IronDark", bev=0.02)
        for x in (-1.5, 1.5):
            p.beam((x, y, 0.85), (x, y, 0.46), 0.16, 0.16, "IronDark", up=(1, 0, 0))
            p.box((x, y, 0.45), (0.26, 0.2, 0.08), "Bronze")
        for u, v in (((-3.3, 0.83), (-1.5, 0.42)), ((-1.5, 0.42), (1.5, 0.42)), ((1.5, 0.42), (3.3, 0.83))):
            p.beam((u[0], y, u[1]), (v[0], y, v[1]), 0.08, 0.08, "Copper")
        for x in (-3.3, 3.3): p.box((x, y, 0.82), (0.26, 0.24, 0.12), "Bronze")
        if not engine:                                              # cross-bearers carry the ribs and the floor of the boarding bay
            for x in (-RIB_X, -1.75, 1.75, RIB_X):
                e = 6.3 if abs(x) > 3.5 else DORMER_Y - 0.04
                p.box((x, s * (2.4 + e) / 2, 0.95), (0.2, e - 2.4, 0.18), "IronDark")
                if e > 6.5: gusset(p, (x, s * 5.8, 0.88), (0, s * (e - 5.8), 0), (0, 0, -0.26), 0.12)
    for sx in ((-1,) if engine else (-1, 1)):                       # draft box: the coupler pulls on the frame, not on the plates
        p.box((sx * (H - 0.01), 0, 1.35), (0.09, 0.8, 0.62), "Bronze", bev=0.02)
        for a in (-1, 1):
            for b in (-1, 1): p.rivet((sx * (H + 0.035), a * 0.325, 1.35 + b * 0.235), (sx, 0, 0), RV_SMALL, "Bronze")


RIB_X = 3.74                                       # ribs either side of the boarding bay


def deck_plates(p, x0, x1, rng, holes=(), front=None):
    """Large quiet plates, about 3 m, because the deck is the arena that heroes stand out against."""
    ys = [-4.6, -1.6, 1.6, 4.6]
    n = round((x1 - x0) / 3.1)
    for y0, y1 in zip(ys, ys[1:]):
        lim = end_x(max(abs(y0), abs(y1))) - 0.32
        a0, a1 = max(x0, -lim), min(x1, front if front else lim)
        cuts = [a0] + [x0 + (x1 - x0) * i / n for i in range(1, n)] + [a1]
        for a, b in zip(cuts, cuts[1:]):
            if any(a < hx1 and b > hx0 and y0 < hy1 and y1 > hy0 for hx0, hx1, hy0, hy1 in holes):
                continue
            q = [(a, y0, DECK_Z), (b, y0, DECK_Z), (b, y1, DECK_Z), (a, y1, DECK_Z)]
            panels(p, q, rng, size=99, th=0.012, gap=0.09, role="Deck")


# Rivet sizes and spacing, the same on every car. Edge irons get big heads, plate seams medium ones and small fittings little ones.
RV_EDGE, RV_PLATE, RV_SMALL = 0.085, 0.06, 0.045
PITCH = 0.6


def joint(p, a, b, n, off=0.15, step=PITCH, r=RV_PLATE, ends=0.18, sides=(1, -1)):
    """Two matching rows of rivets, one on each plate, along the seam from a to b."""
    a, b, n = Vector(a), Vector(b), Vector(n).normalized()
    w = (b - a).normalized().cross(n) * off
    for k in sides:
        p.rivets(a + w * k, b + w * k, n, step, r, "Iron", inset=ends)


def plate_rivets(p, quad, n, edge=0.16, step=0.95, r=RV_PLATE):
    """One rivet in every corner of a loose plate, all the same distance from its edges, and even spacing in between."""
    q = [Vector(c) for c in quad]; k = len(q); inn = []
    for i in range(k):
        a, b = (q[i - 1] - q[i]).normalized(), (q[(i + 1) % k] - q[i]).normalized()
        inn.append(q[i] + (a + b) * (edge / a.cross(b).length))
    for i in range(k):
        a, b = inn[i], inn[(i + 1) % k]; m = max(1, math.ceil((b - a).length / step - 0.05))
        for j in range(m): p.rivet(a.lerp(b, j / m), n, r, "Iron", tint=0.5)


# Side plates meet behind the ladders, where the ladder hides the upright seam.
SEAM_T = 0.27                                      # height of the level seam in the plates outside the ladders


def side_plates(p, spans):
    rng = random.Random(3)
    for s in (1, -1):
        for x0, x1, t0, t1 in spans:
            q = [slope(x0, t0, s), slope(x1, t0, s), slope(x1, t1, s), slope(x0, t1, s)]
            panels(p, q if (q[1] - q[0]).cross(q[3] - q[0]).dot(slope_n(s)) > 0 else [q[1], q[0], q[3], q[2]], rng, size=99)


END_SEAM = 2.15                                    # upright seam on the ends, between the gangway and the pipes


def end_plates(p, rng, sx):
    def wall(y0, y1):
        q = [V(sx * end_x(y0), y0, 1.15), V(sx * end_x(y1), y1, 1.15), V(sx * end_x(y1), y1, DECK_Z - 0.2), V(sx * end_x(y0), y0, DECK_Z - 0.2)]
        q = q if (q[1] - q[0]).cross(q[3] - q[0]).x * sx > 0 else [q[1], q[0], q[3], q[2]]
        panels(p, q, rng, size=99)
    wall(-GANG_HW + 0.1, GANG_HW - 0.1)
    for s in (1, -1):
        for y0, y1 in ((GANG_HW + 0.1, END_SEAM), (END_SEAM, 4.85)): wall(*sorted((s * y0, s * y1)))


# ------------------------------------------------------------------ carriage

def carriage():
    rng = random.Random(7)
    hi = Part("Carriage_HIGH")
    sh = load_quads("Carriage")
    add_mesh(hi, sh, "Iron", 0.5)
    for f in hi.bm.faces:
        c = f.calc_center_median()
        if f.normal.z > 0.99 and c.z > 4:
            f.material_index = R["Deck"]
        if abs(c.x) < DOOR_HW + 0.01 and DOOR_Z0 - 0.01 < c.z < DOOR_Z1 + 0.01 and abs(c.y) < DORMER_Y - 0.02 and abs(c.y) > 5.0:
            f.material_index = R["Dark"]
    ex = end_x(DECK_HW)
    deck_plates(hi, -7.9, 7.9, rng, [])
    for x0, x1 in ((-7.4, -6.1), (6.1, 7.4)):
        grate(hi, x0, x1, -1.45, 1.45, DECK_Z + 0.014)
    d = DORMER_HW + 0.08
    side_plates(hi, [(x0, x1, t0, t1) for x0, x1, t0, t1 in ((-6.75, -LADDER_X, 0.09, SEAM_T), (-6.75, -LADDER_X, SEAM_T, 0.92), (-LADDER_X, -d, 0.09, 0.92),
                                                             (d, LADDER_X, 0.09, 0.92), (LADDER_X, 6.75, 0.09, SEAM_T), (LADDER_X, 6.75, SEAM_T, 0.92))])
    for sx in (1, -1):
        end_plates(hi, rng, sx)
    # Dormer face, either side of and above the doors.
    for s in (1, -1):
        y = s * DORMER_Y
        for x0, x1, z0, z1 in ((-DORMER_HW, -DOOR_HW - 0.2, 1.12, 3.6), (DOOR_HW + 0.2, DORMER_HW, 1.12, 3.6)):
            q = [V(x0, y, z0), V(x1, y, z0), V(x1, y, z1), V(x0, y, z1)]
            panels(hi, q if s < 0 else [q[1], q[0], q[3], q[2]], rng, size=99)
    hi.obj("HIGH")

    lo = Part("Carriage_SHELL"); add_mesh(lo, sh, "Iron", 0.5); lo.obj("LOW")
    p = Part("Carriage_PARTS"); p.under = sh
    hull_common(p, False)
    for s in (1, -1):
        y = s * DORMER_Y
        # Awning, door frame, sliding rail and lamps.
        p.hull([(sx * (DORMER_HW + 0.18), yy, zz) for sx in (-1, 1) for yy, zz in
                ((s * (DORMER_Y + 0.42), DORMER_Z1 - 0.1), (s * (DORMER_Y + 0.42), DORMER_Z1 + 0.02), (s * 5.12, DORMER_Z1 + 0.62), (s * 5.12, DORMER_Z1 + 0.42))], "IronDark")
        # Four roof plates, laid out as in the art: one full-height plate, and beside it a long one over two short ones.
        A = lambda u, v: V((u - 0.5) * 2 * (DORMER_HW + 0.24), s * (DORMER_Y + 0.46 - (DORMER_Y - 4.66) * v), DORMER_Z1 + 0.02 + 0.6 * v)
        na = V(0, 0.6, DORMER_Y - 4.66).normalized(); na = V(0, s * na.y, na.z)
        for u0, u1, v0, v1 in ((0, 0.36, 0, 0.98), (0.36, 1, 0.5, 0.98), (0.36, 0.68, 0, 0.5), (0.68, 1, 0, 0.5)):
            q = [A(u0, v0), A(u1, v0), A(u1, v1), A(u0, v1)]
            ex_, ey_ = (q[1] - q[0]).normalized(), (q[3] - q[0]).normalized()
            q = [c + ex_ * a * 0.03 + ey_ * b * 0.02 for c, a, b in zip(q, (1, -1, -1, 1), (1, 1, -1, -1))]
            p.slab(q if (q[1] - q[0]).cross(q[3] - q[0]).dot(na) > 0 else [q[1], q[0], q[3], q[2]], na, 0.05, "Iron", bev=0.012, tint=0.05 + 0.3 * rng.random())
            plate_rivets(p, [c + na * 0.05 for c in q], na)
        # The roof rests on a beam along its front edge, and the beam rests on a braced bracket at each end, clear of the sliding doors.
        p.box((0, y + s * 0.34, DORMER_Z1 - 0.12), (2 * DORMER_HW + 0.3, 0.13, 0.16), "WoodDark", bev=0.015)
        for sx in (-1, 1):
            x = sx * (DORMER_HW + 0.06)
            p.beam((x, y - s * 0.05, DORMER_Z1 - 0.12), (x, y + s * 0.42, DORMER_Z1 - 0.12), 0.13, 0.15, "WoodDark")
            p.beam((x, y + s * 0.02, 2.86), (x, y + s * 0.36, DORMER_Z1 - 0.16), 0.11, 0.13, "WoodDark", up=(1, 0, 0))
        for sx in (-1, 1):
            p.box((sx * (DOOR_HW + 0.1), y + s * 0.03, (DOOR_Z0 + DOOR_Z1) / 2), (0.2, 0.12, DOOR_Z1 - DOOR_Z0 + 0.1), "WoodDark")
            p.box((sx * (DORMER_HW), y - s * 0.02, 2.3), (0.16, 0.2, 2.5), "IronDark")
            lantern(p, (sx * (DORMER_HW - 0.12), y + s * 0.34, 2.94), 0.36)      # hangs from the roof beam on a short hook
            p.box((sx * (DORMER_HW - 0.12), y + s * 0.34, 3.37), (0.06, 0.06, 0.16), "Bronze")
        p.box((0, y + s * 0.03, DOOR_Z1 + 0.09), (2 * DOOR_HW + 0.4, 0.14, 0.18), "WoodDark")
        p.box((0, y + s * 0.13, DOOR_Z1 + 0.02), (2 * DORMER_HW - 0.1, 0.07, 0.1), "Bronze")
        p.box((0, y + s * 0.06, DOOR_Z0 - 0.08), (2 * DORMER_HW + 0.1, 0.22, 0.16), "IronDark")
        p.rivets((-DORMER_HW, y + s * 0.17, DOOR_Z0 - 0.08), (DORMER_HW, y + s * 0.17, DOOR_Z0 - 0.08), (0, s, 0), 0.75, RV_SMALL, "IronDark", inset=0.1)
        for x in (-1.3, 0, 1.3):                                             # hinge lugs that the ramp's pin turns in
            p.box((x, y + s * 0.2, DOOR_Z0 - 0.03), (0.12, 0.2, 0.17), "IronDark", bev=0.02)
        for sx in (-1, 1):
            p.rivets((sx * DORMER_HW, y + s * 0.08, 1.35), (sx * DORMER_HW, y + s * 0.08, 3.5), (0, s, 0), 0.75, RV_SMALL, "IronDark", inset=0.1)
        # Something warm to see through the open door: a lantern and bunks for the citizens.
        lantern(p, (0, s * 5.55, 2.5), 0.4); p.cyl((0, s * 5.55, 2.9), (0, s * 5.55, DOOR_Z1 + 0.03), 0.025, "IronDark", n=6)
        for sx in (-1, 1):                                                  # posts that carry the bunks at the open end
            for dy in (-0.2, 0.2): p.box((sx * 0.72, s * (5.55 + dy), (DOOR_Z0 + DOOR_Z1) / 2), (0.08, 0.08, DOOR_Z1 - DOOR_Z0 + 0.04), "WoodDark")
        for z in (1.75, 2.45):
            for sx in (-1, 1):
                p.box((sx * 1.15, s * 5.55, z), (0.94, 0.5, 0.07), "Wood")
                p.box((sx * 1.17, s * 5.55, z + 0.08), (0.78, 0.46, 0.1), "ClothRed" if sx > 0 else "ClothTeal", bev=0.03)
    p.obj("LOW")


# ------------------------------------------------------------------ engine

def tip(a):
    """Where a trim from point a stops on the way to the prow's point: inside the nose cap, not sticking out of it."""
    return BEAK_TIP + (a - BEAK_TIP).normalized() * 0.75


def engine():
    rng = random.Random(11)
    sh = load_quads("Engine")
    hi = Part("Engine_HIGH")
    add_mesh(hi, sh, "Iron", 0.5)
    lx, hw = HATCH_LX, HATCH_HW
    for f in hi.bm.faces:
        c = f.calc_center_median()
        if f.normal.z > 0.99 and c.z > 4:
            f.material_index = R["Deck"]
        if abs(c.x - HATCH_X) < lx + 0.06 and abs(c.y) < hw + 0.06 and c.z < DECK_Z - 0.02:
            f.material_index = R["WoodDark"]
    deck_plates(hi, -7.9, 6.3, rng, [(HATCH_X - lx, HATCH_X + lx, -hw, hw)], front=6.3)
    # The rows cut by the hole get plates of their own, so the floor pattern runs right up to the rim.
    rm = HATCH_RIM
    for x0, x1, y0, y1 in ((-7.6, HATCH_X - lx - rm, -1.6, 1.6), (HATCH_X + lx + rm, 5.9, -1.6, 1.6)):
        panels(hi, [(x0, y0, DECK_Z), (x1, y0, DECK_Z), (x1, y1, DECK_Z), (x0, y1, DECK_Z)], rng, size=99, th=0.012, gap=0.09, role="Deck")
    grate(hi, -7.3, -6.0, -1.45, 1.45, DECK_Z + 0.014)
    grate(hi, -5.35, -4.0, -0.95, 0.95, DECK_Z + 0.014, step=0.26); grate(hi, 3.4, 4.9, -1.05, 1.05, DECK_Z + 0.014, step=0.26)
    side_plates(hi, [(-6.75, -LADDER_X, 0.09, SEAM_T), (-6.75, -LADDER_X, SEAM_T, 0.92), (-LADDER_X, 0, 0.09, 0.92), (0, LADDER_X, 0.09, 0.92), (LADDER_X, 6.5, 0.09, 0.92)])
    end_plates(hi, rng, -1)
    down_n = lambda q: q if sum(((q[1] - q[0]).cross(q[2] - q[0])).normalized()[:3]) > -9 else q
    outward = lambda q, ref: q if (q[1] - q[0]).cross(q[3] - q[0]).dot(ref) > 0 else [q[1], q[0], q[3], q[2]]
    for s in (1, -1):
        m = (lambda v: v) if s > 0 else mir
        # Plates round the visor and on the front corners.
        for u0, u1, v0, v1 in ((0.02, 0.98, 0.02, 0.17), (0.02, 0.98, 0.87, 0.98)):
            panels(hi, outward([visor(u0, v0, s), visor(u1, v0, s), visor(u1, v1, s), visor(u0, v1, s)], V(1, s * 0.6, 0.3)), rng, size=2.4)
    hi.obj("HIGH")
    lo = Part("Engine_SHELL"); add_mesh(lo, sh, "Iron", 0.5); lo.obj("LOW")

    p = Part("Engine_PARTS"); p.under = sh
    tree = BVHTree.FromPolygons([v.co.copy() for v in sh.vertices], [list(f.vertices) for f in sh.polygons])
    hull_common(p, True)
    nf = V(2.8, 0, 1.4).normalized()
    nv = (HEAD_Tc - HEAD_Bc).cross(HEAD_Bo - HEAD_Bc).normalized()
    nv = nv if nv.x > 0 else -nv
    for s in (1, -1):
        m = (lambda v: v) if s > 0 else mir
        nvs = m(nv)
        trim(p, slope(8.0, 0, s), slope(6.6, 1, s), slope_n(s), nf, w=0.26, th=0.042)
        trim(p, (6.6, s * 5.0, DECK_Z), (6.6, s * 3.62, DECK_Z), UP, nf, w=0.22, th=0.034)
        trim(p, (8.0, s * 6.6, WAIST_Z), (8.0, s * 4.6, WAIST_Z), nf, V(0.6, 0, -0.4).normalized(), w=0.24, th=0.058)
        F = lambda y, z, o=0.0: V(8.0 - 0.5 * (z - WAIST_Z), s * y, z) + nf * o
        rf = Matrix.Rotation(math.atan2(-nf.z, nf.x), 3, "Y")
        def cheek(z):
            """How far out the side of the prow is where it meets the front wall at height z."""
            lo, hi = 3.0, 6.55
            for _ in range(30):
                y = (lo + hi) / 2
                on_prow = tree.ray_cast(V(20, s * y, z), V(-1, 0, 0))[0].x > F(0, z).x + 0.01
                lo, hi = (y, hi) if on_prow else (lo, y)
            return lo
        q = [F(cheek(2.6) + 0.34, 2.6), F(5.5, 2.6), F(4.9, 3.9), F(cheek(3.9) + 0.34, 3.9)]
        frame(p, q, nf, 0.11, 0.05, role="IronDark", bev=0.012, rivet=0.034, step=0.55)
        hy = lambda z: (cheek(z) + 0.34 + 5.5 - (z - 2.6) * 0.46) / 2          # middle of the hatch
        pipe(p, [F(hy(3.64), 3.64, 0.0), F(hy(3.64), 3.64, 0.3), F(hy(2.86), 2.86, 0.3), F(hy(2.86), 2.86, 0.0)], 0.085)
        for z in (3.64, 2.86):
            p.box(F(hy(z), z, 0.05), (0.09, 0.3, 0.3), "Copper", rot=rf, bev=0.02)
        # Angle iron down the inside corner where the prow is bolted to the front of the hull.
        zs = (4.12, 2.95, 1.8)
        for z0, z1 in zip(zs, zs[1:]):
            A_, B_ = F(cheek(z0), z0), F(cheek(z1), z1)
            nc_ = tree.ray_cast(A_.lerp(B_, 0.5) + V(0.12, s * 0.6, 0), V(0, -s, 0))[1]
            corner_angle(p, A_, B_, nf, nc_)
        # Short rail that closes the shoulder.
        rail(p, (6.42, s * (DECK_HW - 0.16), DECK_Z), (6.42, s * 3.95, DECK_Z))
        a, b = m(HEAD_Tc), m(HEAD_To)
        ns = V(0, s * 0.906, 0.423)
        # Pale skirt plate under the beak.
        k4 = [V(8.75, s * 5.42, 0.98), V(15.7, s * 0.42, 0.5), V(14.6, s * 0.7, 0.1), V(9.9, s * 4.1, 0.26)]
        nk = (k4[1] - k4[0]).cross(k4[3] - k4[0]).normalized(); nk = nk if nk.y * s > 0 else -nk
        k4[2] = k4[2] - nk * (k4[2] - k4[0]).dot(nk)          # keep the plate flat, so its rivets sit on it
        p.slab(k4 if (k4[1] - k4[0]).cross(k4[3] - k4[0]).dot(nk) > 0 else [k4[1], k4[0], k4[3], k4[2]], nk, 0.06, "Plate", bev=0.0)
        p.rivets(k4[0].lerp(k4[3], 0.45) + nk * 0.06, k4[1].lerp(k4[2], 0.5) + nk * 0.06, nk, 0.8, 0.06, "Plate", inset=0.4)
        trim(p, b, m(HEAD_Bo), nvs, ns, w=0.23, th=0.07, role="Bronze")
        # Visor frame and furnace glow.
        W = window(s)
        frame(p, W, nvs, 0.235, 0.13, step=0.9, rivet=0.05, inner=0.06, back=0.24, bev=0.022)
        G = [q - nvs * 0.22 for q in W]
        f = lambda u, v: G[0].lerp(G[1], u).lerp(G[3].lerp(G[2], u), v)
        for u0, u1, role in ((0, 0.33, "Glass"), (0.33, 0.67, "Glass"), (0.67, 1, "Glass")):
            q = [f(u0, 0), f(u1, 0), f(u1, 1), f(u0, 1)]
            p.poly(q if (q[1] - q[0]).cross(q[3] - q[0]).dot(nvs) > 0 else q[::-1], role, tint=0.5)
        cg = sum(G, Vector()) / 4 + nvs * 0.015
        up_in = ((G[3] - G[0]) + (G[2] - G[1])).normalized()
        sd = nvs.cross(up_in)
        # One bright flame per window, off-round so it never looks like an eye.
        fl = [(0.02, 0.5), (-0.07, 0.24), (-0.05, 0.12), (-0.15, 0.2), (-0.21, -0.06), (-0.17, -0.26), (-0.06, -0.36), (0.07, -0.36), (0.18, -0.25), (0.21, -0.04), (0.13, 0.16), (0.08, 0.1)]
        pts = [cg + sd * x * 1.25 + up_in * y * 0.9 for x, y in fl]
        for idx in ((0, 1, 11), (1, 2, 10, 11), (2, 3, 4), (2, 4, 9, 10), (4, 5, 8, 9), (5, 6, 7, 8)):
            q = [pts[i] for i in idx]
            p.poly(q if (q[1] - q[0]).cross(q[2] - q[0]).dot(nvs) > 0 else q[::-1], "WindowFire")
        for t in (0.33, 0.67):
            p.beam(W[0].lerp(W[1], t) - nvs * 0.02, W[3].lerp(W[2], t) - nvs * 0.02, 0.1, 0.16, "Bronze", up=nvs, bev=0.02)
        # Beak edges.
        nA = (HEAD_Bc - HEAD_Bo).cross(BEAK_TIP - HEAD_Bo).normalized(); nA = nA if nA.z > 0 else -nA
        nB = (BEAK_Co - HEAD_Bo).cross(BEAK_TIP - HEAD_Bo).normalized(); nB = nB if nB.y > 0 else -nB
        nC = (BEAK_Co - BEAK_TIP).cross(BEAK_Co2 - BEAK_TIP).normalized(); nC = nC if nC.y > 0 else -nC
        trim(p, m(HEAD_Bo), m(tip(HEAD_Bo)), m(nA), m(nB), w=0.25, th=0.07, role="Bronze")
        trim(p, m(BEAK_Co), m(tip(BEAK_Co)), m(nB), m(nC), w=0.24, th=0.05, role="Bronze")
        # Cast joints where the edge irons of the visor and the beak come together.
        B0 = m(HEAD_Bo)
        knuckle(p, B0, [(b - B0, nvs, ns, 0.34, 0.26), (m(HEAD_Bc) - B0, nvs, m(nA), 0.3, 0.2), (m(BEAK_TIP) - B0, m(nA), m(nB), 0.42, 0.29)])
        for e, n in ((b - B0, nvs), (b - B0, ns), (m(BEAK_TIP) - B0, m(nA)), (m(BEAK_TIP) - B0, m(nB))):
            e = e.normalized(); side = n.cross(e); side = side if side.dot((nvs if n == ns else ns) + V(0, 0, -0.01)) < 0 else -side
            p.rivet(B0 + e * 0.24 + side * 0.13 + n * 0.1, n, 0.075, "Bronze")
        # Bronze strap down the joint between the corner plates and the beak's lower iron.
        C0 = m(BEAK_Co)
        knuckle(p, C0, [(m(BEAK_TIP) - C0, m(nB), m(nC), 0.42, 0.27)], th=0.08)
        p.rivet(C0 + (m(BEAK_TIP) - C0).normalized() * 0.24 + (B0 - C0).normalized() * 0.16 + m(nB) * 0.08, m(nB), 0.07, "Bronze")
        # Plate seams on the prow, laid out as in the art.
        T = lambda A, B, u, v: m(Vector(A).lerp(B, u).lerp(BEAK_TIP, v))
        lv = lambda u: 0.42 - 0.05 * u                      # the long seam; the others run into it, so plates meet at T joints
        for q0, q1 in ((T(HEAD_Bo, HEAD_Bc, 0.01, lv(0.01)), T(HEAD_Bo, HEAD_Bc, 0.99, lv(0.99))), (T(HEAD_Bo, HEAD_Bc, 0.5, 0.05), T(HEAD_Bo, HEAD_Bc, 0.57, lv(0.57))),
                       (T(HEAD_Bo, HEAD_Bc, 0.5, lv(0.5) + 0.002), T(HEAD_Bo, HEAD_Bc, 0.99, 0.66)),
                       (T(HEAD_Bo, BEAK_Co, 0.02, 0.36), T(HEAD_Bo, BEAK_Co, 0.98, 0.4)), (T(HEAD_Bo, BEAK_Co, 0.02, 0.62), T(HEAD_Bo, BEAK_Co, 0.98, 0.64)),
                       (m(V(8.45, 3.95, 3.7)), F(cheek(3.5), 3.5).lerp(m(V(8.45, 3.95, 3.7)), 0.24))):
            seam(p, tree, q0, q1)
        # Slotted intakes beside the prow.
        g = lambda x, y, z: V(x, s * y, z)
        p.hull([g(7.2, 3.9, 0.3), g(7.2, 6.0, 0.42), g(8.6, 3.9, 0.3), g(8.45, 5.9, 0.42), g(7.4, 3.9, 1.5), g(7.4, 6.35, 1.5), g(8.05, 3.9, 1.5), g(8.0, 6.35, 1.5)], "Dark")
        fa = [g(8.63, 3.9, 0.3), g(8.48, 5.95, 0.42), g(8.05, 6.35, 1.5), g(8.1, 3.9, 1.5)]
        nn = (fa[1] - fa[0]).cross(fa[3] - fa[0]).normalized(); nn = nn if nn.x > 0 else -nn
        for i in range(4):
            p.beam(fa[i], fa[(i + 1) % 4], 0.17, 0.2, "Bronze", up=nn)
        for i in range(1, 8):
            t = i / 8
            p.beam(fa[0].lerp(fa[1], t), fa[3].lerp(fa[2], t), 0.13, 0.14, "Bronze", up=nn)
        so = [g(7.2, 6.03, 0.42), fa[1], fa[2], g(7.4, 6.4, 1.5)]
        for i in range(4):
            p.beam(so[i], so[(i + 1) % 4], 0.14, 0.12, "Bronze", up=(0, 1, 0))
        n = slope_n(s)
        # Side boiler, kept off the deck.
        by, bz, br = 5.42, 2.72, 1.02
        prof = [(0, -3.75), (0.45, -3.7), (0.85, -3.5), (br, -3.2), (br, 3.2), (0.85, 3.5), (0.45, 3.7), (0, 3.75)]
        p.lathe((0, s * by, bz), (1, 0, 0), prof, "Iron", n=20)
        for x in (-3.1, -1.05, 1.05, 3.1):
            # Each strap ends in a riveted foot above the tank and in a cradle below it.
            nh = slope_n(s); up_ = (slope(0, 1, s) - slope(0, 0, s)).normalized()
            for t, l, k in ((0.785, 0.3, 1), (0.155, 0.34, -1)):
                q = [slope(x + a * 0.27, t, s, 0.02) + up_ * b * l / 2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                q = q if (q[1] - q[0]).cross(q[3] - q[0]).dot(nh) > 0 else [q[1], q[0], q[3], q[2]]
                p.slab(q, nh, 0.05, "Bronze", bev=0.014)
                for a in (-1, 1): p.rivet(slope(x + a * 0.19, t, s, 0.07) + up_ * k * l * 0.22, nh, RV_SMALL, "Bronze")
                web = [up_ * k * 0.1, up_ * k * -0.28, up_ * k * -0.28 + nh * 0.3]       # upright fin between the foot and the strap
                p.prism(*[[slope(x + a, t, s, 0.03) + c for c in web] for a in (0.075, -0.075)], "Bronze")
            p.lathe((x, s * by, bz), (1, 0, 0), [(br - 0.02, -0.17), (br + 0.09, -0.17), (br + 0.09, 0.17), (br - 0.02, 0.17)], "Bronze", n=20)
            for a in (-55, -20, 15, 50):
                a = math.radians(a + 10)
                n = flat_dir((1, 0, 0), 20, V(0, s * math.cos(a), math.sin(a)))
                p.rivet(V(x, s * by, bz) + n * (br + 0.08), n, 0.09, "Bronze")
        # Plumbing as drawn: a zigzag from the deck into a box, a loop from a hand wheel, and a main along the bottom.
        B = lambda x, a, o=0.0: V(x, s * by, bz) + V(0, s * math.cos(math.radians(a)), math.sin(math.radians(a))) * (br + o)
        p.box(B(-2.35, 38, 0.03), (0.5, 0.42, 0.14), "Copper", rot=Matrix.Rotation(-s * math.radians(52), 3, "X"), bev=0.03)
        pipe(p, [(-3.95, s * 4.55, DECK_Z + 0.02), (-3.95, s * 4.55, DECK_Z + 0.3), (-3.95, s * 5.2, DECK_Z + 0.3), slope(-3.95, 0.72, s, 0.28), slope(-2.35, 0.72, s, 0.42), B(-2.35, 38, 0.08)], 0.1)
        valve(p, B(1.45, 30, 0.0), B(1.45, 30, 1.0) - B(1.45, 30, 0.0), 0.27)
        pipe(p, [B(1.75, 34, 0.0), B(1.75, 40, 0.3), slope(2.3, 0.88, s, 0.3), slope(4.1, 0.88, s, 0.3), slope(4.1, 0.3, s, 0.2), slope(4.1, 0.3, s, 0.0)], 0.1)
        for k in (-1, 1):                                       # steam main: out of the tank, behind the ladder, and back into the hull
            M_ = lambda x, o=0.2: slope(k * x, 0.14, s, o)
            pipe(p, [(k * 3.45, s * 5.95, 2.2), M_(3.95), M_(6.65), M_(6.65, -0.02)], 0.16, ends=(True, False))
            flange(p, M_(6.65, 0.0), slope_n(s), 0.29, "Bronze")
            for x in (4.35, 5.95):
                band(p, M_(x), (1, 0, 0), 0.16, 0.18, "Bronze", n=12, th=0.06)
                p.box(M_(x, 0.05), (0.18, 0.5, 0.1), "Bronze", rot=Matrix((V(1, 0, 0), slope_n(s).cross(V(1, 0, 0)), slope_n(s))).transposed(), bev=0.015)
        # Round porthole in the middle of the tank.
        gn = V(0, s * 0.9, 0.43).normalized()
        gp = V(-0.05, s * by, bz) + gn * br
        p.lathe(gp, gn, [(0.52, -0.12), (0.52, 0.12), (0.4, 0.16), (0.36, 0.08), (0.24, 0.08), (0.2, 0.15), (0.1, 0.15), (0.06, 0.08), (0, 0.08)], "Bronze", n=16)
        # Safety hoops on the rear ladder.
        for tt in (0.3, 0.62, 0.94):
            pipe(p, [slope(-LADDER_X - 0.4, tt, s, LADDER_OFF), slope(-LADDER_X - 0.42, tt, s, LADDER_OFF + 0.42), slope(-LADDER_X + 0.42, tt, s, LADDER_OFF + 0.42), slope(-LADDER_X + 0.4, tt, s, LADDER_OFF)], 0.045, n=6, collar=False)
        for k in (-0.3, 0.3):
            p.beam(slope(-LADDER_X + k, 0.28, s, LADDER_OFF + 0.43), slope(-LADDER_X + k, 0.96, s, LADDER_OFF + 0.43), 0.06, 0.05, "Copper", up=slope_n(s))
    trim(p, HEAD_Bc, tip(HEAD_Bc), (lambda n: n)((HEAD_Bc - HEAD_Bo).cross(BEAK_TIP - HEAD_Bo).normalized() * (1 if (HEAD_Bc - HEAD_Bo).cross(BEAK_TIP - HEAD_Bo).z > 0 else -1)),
         mir((HEAD_Bc - HEAD_Bo).cross(BEAK_TIP - HEAD_Bo).normalized() * (1 if (HEAD_Bc - HEAD_Bo).cross(BEAK_TIP - HEAD_Bo).z > 0 else -1)), w=0.25, th=0.07, role="Bronze")
    # The lip round the prow deck and the bar at the foot of the visor each run unbroken round the point.
    top = [V(6.62, -3.6, DECK_Z), mir(HEAD_To), Vector(HEAD_Tc), Vector(HEAD_To), V(6.62, 3.6, DECK_Z)]
    face = [V(0, -0.906, 0.423), mir(nv), nv, V(0, 0.906, 0.423)]
    flat = []
    for q, r in zip(top, top[1:]):
        n = (r - q).normalized().cross(UP); flat.append(n if n.dot(q + r - V(16, 0, 0)) > 0 or abs(n.y) > 0.99 and n.y * (q + r).y > 0 else -n)
    on = lambda ns_, pts, o: (lambda i: (ns_[i], ns_[i].dot(pts[i]) + o))
    TH = 0.1
    rows = mitred(p, top, [(DECK_Z + TH, on(flat, top, -0.36)), (DECK_Z + TH, on(face, top, TH - 0.03)), (DECK_Z + TH - 0.05, on(face, top, TH)), (DECK_Z - 0.17, on(face, top, TH)), (DECK_Z - 0.2, on(face, top, TH - 0.03)),
                           (DECK_Z - 0.2, on(face, top, -0.03)), (DECK_Z - 0.03, on(face, top, -0.03)), (DECK_Z - 0.03, on(flat, top, -0.36))])
    for i in range(4):
        q, r = [(V(*(a.co + b.co)) / 2) for a, b in ((rows[i][0], rows[i][1]), (rows[i + 1][0], rows[i + 1][1]))]
        p.rivets(q, r, UP, 0.95, 0.09, "Bronze", inset=0.3)
        q, r = [(V(*(a.co + b.co)) / 2) for a, b in ((rows[i][2], rows[i][3]), (rows[i + 1][2], rows[i + 1][3]))]
        p.rivets(q, r, face[i], 1.1, 0.07, "Bronze", inset=0.4)
    TH = 0.115                                                # clears a small bump in the hull mesh along this fold
    foot = [mir(HEAD_Bo.lerp(HEAD_Bc, 0.055)), Vector(HEAD_Bc), HEAD_Bo.lerp(HEAD_Bc, 0.055)]
    nA0 = (HEAD_Bc - HEAD_Bo).cross(BEAK_TIP - HEAD_Bo).normalized(); nA0 = nA0 if nA0.z > 0 else -nA0
    vis, bk, z = [mir(nv), nv], [mir(nA0), nA0], HEAD_Bo.z
    kz = (_at(nv, nv.dot(HEAD_Bo) + TH, V(0, 1, 0), 0.0, 0), _at(nA0, nA0.dot(HEAD_Bo) + TH, V(0, 1, 0), 0.0, 0))
    # Height where the two raised faces meet: solve along the centre line.
    x0 = lambda n, zz: (n.dot(HEAD_Bo) + TH - n.z * zz) / n.x
    lo_, hi_ = z - 0.5, z + 0.8
    for _ in range(40):
        c_ = (lo_ + hi_) / 2
        if (x0(nv, c_) - x0(nA0, c_)) * (x0(nv, hi_) - x0(nA0, hi_)) > 0: hi_ = c_
        else: lo_ = c_
    rows = mitred(p, foot, [(z + 0.2, on(vis, [foot[0], foot[1]], -0.02)), (z + 0.2, on(vis, [foot[0], foot[1]], TH - 0.03)), (z + 0.17, on(vis, [foot[0], foot[1]], TH)), (lo_, on(vis, [foot[0], foot[1]], TH)),
                            (z - 0.045, on(bk, [foot[0], foot[1]], TH)), (z - 0.07, on(bk, [foot[0], foot[1]], TH - 0.03)), (z - 0.07, on(bk, [foot[0], foot[1]], -0.02))])
    for i in range(2):
        q, r = [(V(*(a.co + b.co)) / 2) for a, b in ((rows[i][2], rows[i][3]), (rows[i + 1][2], rows[i + 1][3]))]
        p.rivets(q, r, vis[i], 1.0, 0.045, "Bronze", inset=0.5)
    # Bronze ram cap over the point, where all the edge irons meet.
    dA, dB = (HEAD_Bc - BEAK_TIP).normalized(), (BEAK_Co - BEAK_TIP).normalized()
    cap = [BEAK_TIP + V(0.42, 0, 0.0), BEAK_TIP + dA * 1.25 + UP * 0.16, BEAK_TIP + dB * 1.25 + V(0.1, 0.16, 0.1), mir(BEAK_TIP + dB * 1.25 + V(0.1, 0.16, 0.1)),
           BEAK_TIP + dB * 1.2 + V(0.05, 0.1, -0.45), mir(BEAK_TIP + dB * 1.2 + V(0.05, 0.1, -0.45)), BEAK_TIP + V(0.2, 0, -0.45)]
    q = (BEAK_TIP + (HEAD_Bo - BEAK_TIP).normalized() * 1.25) + V(0, 0.08, 0.16)
    p.hull(cap + [q, mir(q)], "Bronze")
    trim(p, HEAD_Tc.lerp(HEAD_Bc, 0.12), HEAD_Bc, nv, mir(nv), w=0.23, th=0.07, role="Bronze")
    knuckle(p, Vector(HEAD_Bc), [(HEAD_Tc - HEAD_Bc, nv, mir(nv), 0.34, 0.26), (BEAK_TIP - HEAD_Bc, nA0, mir(nA0), 0.42, 0.29)], th=0.12)
    for n in (nv, mir(nv)):
        p.rivet(HEAD_Bc + (HEAD_Tc - HEAD_Bc).normalized() * 0.3 + V(0, 0.17 if n.y > 0 else -0.17, 0) + n * 0.14, n, 0.08, "Bronze")
    # Keel and braces under the prow: they hang the nose from the front bolster.
    p.beam((4.8, 0, 0.88), (8.4, 0, 0.76), 0.5, 0.3, "IronDark"); p.beam((8.3, 0, 0.76), (15.0, 0, 0.34), 0.44, 0.26, "IronDark")
    for s in (1, -1): p.beam((6.9, s * 2.4, 0.84), (13.6, s * 0.3, 0.44), 0.26, 0.2, "IronDark")
    fuel_hole(p)
    main_stack(p)
    p.obj("LOW")


def fuel_hole(p):
    """Long open pit in the deck with a low brass rim, a fence on all four sides, pipes on its walls and a coal fire at the bottom.
    The fence is waist high, so fuel is thrown over it."""
    lx, ly, rm, X = HATCH_LX, HATCH_HW, HATCH_RIM, HATCH_X
    top = RIM_H
    c = V(X, 0, DECK_Z)
    ring = lambda d, z: [c + V(sx * (lx + d), sy * (ly + d), z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    R_ = [p._verts(ring(d, z)) for d, z in ((rm, -0.04), (rm, top - 0.03), (rm - 0.03, top), (0.03, top), (0.0, top - 0.03), (0.0, -0.3))]
    fs = [p.bm.faces.new((a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i])) for a, b in zip(R_, R_[1:]) for i in range(4)]
    for f in fs: f.normal_update()
    if fs[8].normal.z < 0: bmesh.ops.reverse_faces(p.bm, faces=fs)
    p._finish(fs, "Bronze")
    k = rm * 0.5
    for q, r in zip(ring(k, top), ring(k, top)[1:] + ring(k, top)[:1]):
        m = 4 if abs((r - q).x) > 1 else 2                   # as many bays as the fence has
        for i in range(m):
            for u in (0.36, 0.64): p.rivet(q.lerp(r, (i + u) / m), UP, 0.06, "Copper")
    # Riveted bronze plates over the corners.
    for sx in (-1, 1):
        for sy in (-1, 1):
            o = c + V(sx * (lx + k), sy * (ly + k), 0)
            p.box(o + UP * (top + 0.02), (rm + 0.14, rm + 0.14, 0.07), "Bronze", bev=0.02)
            for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                p.rivet(o + V(u * 0.19, v * 0.19, top + 0.055), UP, 0.045, "Bronze")
    # Fence: four posts at the corners, more between them, and two rails that run all the way round.
    h, z = 0.86, DECK_Z + top
    P = ring(k, top)
    for i in range(4):
        a, b = P[i], P[(i + 1) % 4]
        d = (b - a).normalized(); m = 4 if abs(d.x) > 0.5 else 2
        p.cyl(a + UP * h, b + UP * h, 0.068, "RailTop", n=8)
        p.cyl(a + UP * h * 0.52, b + UP * h * 0.52, 0.042, "RailTop", n=6)
        for j in range(m):
            q = a.lerp(b, j / m)
            p.cyl(q, q + UP * h, 0.055, "RailTop", n=8)
            p.cyl(q, q + UP * 0.07, 0.1, "RailTop", n=8)
            if j: p.lathe(q + UP * h - d * 0.08, d, [(0.06, 0), (0.09, 0), (0.09, 0.16), (0.06, 0.16)], "RailTop", n=8)
        p.lathe(a + UP * (h - 0.09), UP, [(0.0, 0), (0.1, 0.03), (0.1, 0.15), (0, 0.19)], "RailTop", n=8)
    # The furnace is lined with fire bricks. The painted light on them comes from the coal.
    lean = lambda z: -0.12 + 0.17 * (z - PIT_Z) / 2.35 - 0.015        # the walls of the pit lean outwards
    lo, hi = (ring(lean(z), z - DECK_Z) for z in (PIT_Z + 0.1, DECK_Z - 0.29))
    for i in range(4):
        j = (i + 1) % 4
        p.poly([lo[j], lo[i], hi[i], hi[j]], "FireBrick")
    # Pipes and iron ribs on the walls you can see from above.
    yw = ly - 0.14
    pipe(p, [(X - 2.3, yw + 0.17, 3.75), (X - 2.3, yw, 3.75), (X - 0.2, yw, 3.75), (X - 0.2, yw, 3.2), (X + 1.9, yw, 3.2), (X + 1.9, yw + 0.17, 3.2)], 0.12)
    pipe(p, [(X - lx - 0.05, -0.9, 3.5), (X - lx + 0.14, -0.9, 3.5), (X - lx + 0.14, 0.5, 3.5), (X - lx + 0.14, 0.5, 2.7)], 0.13)
    for i in range(9):
        x = X - lx + 0.35 + i * (2 * lx - 0.7) / 8
        p.beam((x, ly + lean(PIT_Z + 0.2), PIT_Z + 0.2), (x, ly + lean(DECK_Z - 0.12), DECK_Z - 0.12), 0.09, 0.08, "IronDark", up=(0, 1, 0))
    c = V(X, 0, PIT_Z + 0.28)
    # A bed of burning coal, highest in the middle, with lumps half sunk in it. The game puts the flames on top.
    nx, ny = 14, 7
    rr = random.Random(5)
    zz = {(i, j): rr.random() * 0.2 + 0.16 * math.sin(math.pi * i / nx) * math.sin(math.pi * j / ny) for i in range(nx + 1) for j in range(ny + 1)}
    g = lambda a, b: c + V((a / nx * 2 - 1) * (lx - 0.06), (b / ny * 2 - 1) * (ly - 0.06), zz[a, b])
    for i in range(nx):
        for j in range(ny):
            p.poly([g(i, j), g(i + 1, j), g(i + 1, j + 1), g(i, j + 1)], "Embers")
    for k in range(58):
        a, b = rr.uniform(-lx + 0.3, lx - 0.3), rr.uniform(-ly + 0.25, ly - 0.25)
        w = rr.uniform(0.13, 0.27)
        p.lathe(c + V(a, b, 0.12), (rr.random() - 0.5, rr.random() - 0.5, 1), [(0, -0.1), (w, 0.0), (w * 0.85, 0.5 * w), (0, 0.95 * w)], "Embers", n=rr.choice((5, 6, 7)))


def main_stack(p):
    """The big chimney on the prow: footed base, elbow pipes into the deck, bronze hoops, flared collar and a spark cage."""
    c = V(STACK_X, 0, DECK_Z)
    p.lathe(c, UP, [(1.3, -0.03), (1.3, 0.12), (1.12, 0.2), (1.12, 1.0), (0.98, 1.16), (0.86, 1.22), (0.84, 3.35), (0.8, 3.45), (0.86, 3.7), (1.16, 4.1), (1.16, 4.36), (0.98, 4.42), (0.8, 4.4), (0.72, 4.0), (0, 3.9)], "IronDark", n=20)
    band(p, c + UP * 1.36, UP, 0.86, 0.3, bolts=10, n=20); band(p, c + UP * 3.3, UP, 0.84, 0.28, bolts=10, n=20)
    for i in range(8):
        a = math.pi * (i + 0.5) / 4
        d = V(math.cos(a), math.sin(a), 0); w = V(-d.y, d.x, 0) * 0.07
        # Feet at the bottom, brackets under the collar.
        p.prism([c + d * 1.08 + k * w + UP * z for k in (1, -1) for z in (0,)] + [c + d * 1.42 + k * w for k in (-1, 1)],
                [c + d * 1.08 + k * w + UP * 0.78 for k in (1, -1)] + [c + d * 1.18 + k * w + UP * 0.78 for k in (-1, 1)], "Bronze")
        p.beam(c + d * 0.9 + UP * 3.55, c + d * 1.12 + UP * 4.1, 0.12, 0.12, "Copper", up=d)
    fc = lambda i: V(math.cos(math.pi * (i + 0.5) / 10), math.sin(math.pi * (i + 0.5) / 10), 0)      # middle of a flat facet
    for i in range(0, 20, 4):                                 # upright seams on the shaft, each with a row on both plates
        d = fc(i + 1); w = V(-d.y, d.x, 0)
        for k in (-1, 1): p.late.append(lambda T, mats, d=d, w=w, k=k: p.rivets(c + d * 0.85 + w * 0.09 * k + UP * 1.55, c + d * 0.835 + w * 0.09 * k + UP * 3.08, d, 0.4, 0.036, "IronDark", inset=0.08))
        q = [c + d * 0.846 + w * o + UP * z for z, o in ((1.48, -0.018), (1.48, 0.018), (3.14, 0.018), (3.14, -0.018))]
        for v in q: v += d * (0.0 if v.z < 5.9 else -0.018)
        p.poly(q if (q[1] - q[0]).cross(q[3] - q[0]).dot(d) > 0 else q[::-1], "Dark")
    for r, z in ((1.12, 0.9), (1.16, 4.23)):
        for i in range(20): p.rivet(c + fc(i) * r + UP * z, fc(i), 0.05, "IronDark")
    # Spark cage: two hoops, uprights and crossed wire.
    r, z0, z1 = 0.9, 4.42, 5.5
    band(p, c + UP * (z0 + 0.05), UP, r - 0.02, 0.12, "Copper", n=20, th=0.08); band(p, c + UP * z1, UP, r - 0.02, 0.14, "Copper", n=20, th=0.08)
    P = lambda i, z: c + V(math.cos(i * math.pi / 10), math.sin(i * math.pi / 10), 0) * r + UP * z
    zm = (z0 + z1) / 2
    for i in range(20):
        o = (P(i, 0) - c).normalized()
        if i % 4 == 0:
            p.beam(P(i, z0), P(i, z1), 0.09, 0.07, "Copper", up=o)
        for a, b in ((z0, zm), (zm, z1)):
            p.beam(P(i, a), P(i + 1, b), 0.035, 0.03, "IronDark", up=o); p.beam(P(i + 1, a), P(i, b), 0.035, 0.03, "IronDark", up=o)
    # Elbow pipes, both sides.
    for s in (1, -1):
        pipe(p, [c + V(-0.35, s * 0.7, 2.35), c + V(-0.7, s * 1.62, 2.35), c + V(-0.7, s * 1.62, 0.02)], 0.2)
        flange(p, c + V(-0.7, s * 1.62, 0.0), UP, 0.36, "Copper")
        # Relief valve on top of the elbow, where steam escapes.
        p.lathe(c + V(-0.7, s * 1.62, 2.5), UP, [(0.13, -0.36), (0.13, 0.12), (0.19, 0.14), (0.19, 0.22), (0.09, 0.26), (0.09, 0.4), (0.13, 0.44), (0, 0.5)], "Copper", n=10)
        pipe(p, [c + V(-0.7, s * 0.8, 0.62), c + V(-1.5, s * 1.25, 0.62), c + V(-1.5, s * 1.25, 0.02)], 0.18)
        flange(p, c + V(-1.5, s * 1.25, 0.0), UP, 0.33, "Copper")

    # Head lamp.
    h = c + V(1.75, 0, 0)
    p.box(h + UP * 0.07, (0.7, 0.8, 0.14), "Bronze", bev=0.03)
    for s in (1, -1):
        p.box(h + V(0, s * 0.33, 0.36), (0.22, 0.09, 0.5), "Bronze")
    p.lathe(h + V(-0.36, 0, 0.58), (1, 0, 0), [(0, 0), (0.2, 0.0), (0.32, 0.2), (0.32, 0.66), (0.4, 0.68), (0.4, 0.8), (0.31, 0.82), (0.29, 0.76)], "Bronze", n=14)
    p.lathe(h + V(-0.36, 0, 0.58), (1, 0, 0), [(0.3, 0.77), (0.2, 0.85), (0, 0.88)], "Flame", n=14)
    # Thin deck pipe beside the grating.
    pipe(p, [(HATCH_X + HATCH_LX + 0.5, -1.35, DECK_Z + 0.09), (5.4, -1.35, DECK_Z + 0.09), (5.4, -1.35, DECK_Z - 0.02)], 0.06)


def deck_extras():
    """Loose deck pieces from the second concept. Each is its own object, so the game can place or leave them out."""
    p = Part("SM_Train_DeckBoiler")
    L, r, z = 3.7, 1.42, 0.86
    prof = [(0, -L), (r * 0.7, -L), (r, -L + 0.22), (r, L - 0.25), (r * 1.05, L - 0.25), (r * 1.05, L), (0, L)]
    p.lathe((0, 0, z), (1, 0, 0), prof, "IronDark", n=24)
    p.box((0, 0, 0.06), (2 * L + 0.3, 2 * r + 0.35, 0.14), "IronDark", bev=0.03)
    for x in (-2.55, 1.35):
        band(p, (x, 0, z), (1, 0, 0), r, 0.18, "IronDark", n=24, th=0.05)
        for a in range(12):                                   # even ring on every hoop
            a = math.radians(-33.75 + 22.5 * a); n = flat_dir((1, 0, 0), 24, V(0, math.cos(a), math.sin(a)))
            p.rivet(V(x, 0, z) + n * (r + 0.05), n, 0.05, "Copper")
    for s in (1, -1):                                         # one seam along the barrel on each side, from hoop to hoop
        n = flat_dir((1, 0, 0), 24, V(0, s * math.cos(math.radians(52.5)), math.sin(math.radians(52.5)))); w = V(0, -n.z * s, n.y * s)
        for x0, x1 in ((-3.46, -2.66), (-2.44, 1.24), (1.46, 3.43)):
            f = [V(x0, 0, z) + n * (r * 0.993) - w * 0.02, V(x1, 0, z) + n * (r * 0.993) - w * 0.02, V(x1, 0, z) + n * (r * 0.993) + w * 0.02, V(x0, 0, z) + n * (r * 0.993) + w * 0.02]
            p.poly(f if (f[1] - f[0]).cross(f[3] - f[0]).dot(n) > 0 else f[::-1], "Dark")
            for k in (-1, 1): p.rivets(V(x0, 0, z) + n * r + w * 0.11 * k, V(x1, 0, z) + n * r + w * 0.11 * k, n, 0.42, 0.04, "IronDark", inset=0.16)
        p.rivets((-3.75, s * (r + 0.03), 0.13), (3.75, s * (r + 0.03), 0.13), UP, PITCH, 0.036, "IronDark")
    for i in range(24):                                       # ring round the front plate
        a = 2 * math.pi * (i + 0.5) / 24; p.rivet((L, math.cos(a) * 1.25, z + math.sin(a) * 1.25), (1, 0, 0), 0.05, "IronDark") if math.sin(a) > -0.6 else None
    for i in range(12):
        a = 2 * math.pi * i / 12; p.rivet((L + 0.13, math.cos(a) * 0.88, z + math.sin(a) * 0.88), (1, 0, 0), 0.05, "Bronze") if math.sin(a) > -0.8 else None
    # Grille on the front end.
    f = V(L, 0, z)
    p.lathe(f, (1, 0, 0), [(1.02, 0), (1.02, 0.12), (0.74, 0.14), (0.7, 0.03)], "Bronze", n=20)
    p.lathe(f, (1, 0, 0), [(0.72, 0.03), (0, 0.035)], "Glass", n=20)
    for i in range(-4, 5):
        y = i * 0.155
        hh = math.sqrt(max(0.01, 0.72 ** 2 - y * y))
        p.box(f + V(0.08, y, 0), (0.08, 0.085, 2 * hh), "IronDark")
    # Cradle under each hoop, bolted to the base plate.
    for x in (-2.55, 1.35):
        for s in (1, -1):
            p.prism([(x + a * 0.16, s * y, zz) for a in (-1,) for y, zz in ((1.1, 0.1), (1.62, 0.1), (1.62, 0.22), (1.36, 0.62), (1.2, 0.62))],
                    [(x + a * 0.16, s * y, zz) for a in (1,) for y, zz in ((1.1, 0.1), (1.62, 0.1), (1.62, 0.22), (1.36, 0.62), (1.2, 0.62))], "IronDark")
    # Saddle and chimney.
    c = V(0.35, 0, z + r - 0.12)
    p.lathe(c, UP, [(1.0, -0.3), (0.95, 0.08), (0.72, 0.3), (0.68, 0.36), (0.68, 2.3), (0.72, 2.42), (1.04, 2.8), (1.04, 2.92), (0.8, 3.3), (0.68, 3.28), (0.6, 2.8), (0, 2.7)], "IronDark", n=16)
    band(p, c + UP * 0.34, UP, 0.7, 0.2, bolts=10, n=16); band(p, c + UP * 2.35, UP, 0.68, 0.2, bolts=10, n=16)
    # Hump, whistles and plumbing.
    p.hull([(x, y, z + r + q) for x in (-2.75, -1.75) for y, q in ((-0.62, -0.3), (0.62, -0.3), (-0.62, 0.12), (0.62, 0.12), (-0.3, 0.34), (0.3, 0.34))], "IronDark", bev=0.03)
    for x, y in ((-2.25, 0), (2.9, 0.35)):
        q = V(x, y, z + r + (0.3 if y == 0 else -0.08))
        p.lathe(q, UP, [(0.26, 0), (0.26, 0.08), (0.14, 0.14), (0.14, 0.22), (0.2, 0.26), (0.2, 0.66), (0.12, 0.72), (0.12, 0.86), (0, 0.9)], "Copper", n=10)
    pipe(p, [c + V(0.6, 0, 1.45), c + V(1.5, 0, 1.45), c + V(1.5, 0, 0.0)], 0.2)
    pipe(p, [(-1.35, 0.0, z + r - 0.05), (-1.35, 0.0, z + r + 0.8), (-0.3, 0.0, z + r + 0.8)], 0.17)
    for s in (1, -1):
        S = lambda x, a, o=0.0: V(x, 0, z) + V(0, s * math.cos(math.radians(a)), math.sin(math.radians(a))) * (r + o)
        pipe(p, [S(-1.35, 66, -0.04), S(-1.35, 66, 0.16), S(-1.35, 30, 0.16), S(-0.6, 12, 0.16), S(0.45, 12, 0.16), S(0.45, 42, 0.16), S(0.45, 42, -0.04)], 0.085)
        pipe(p, [S(-2.0, 20, 0.0), S(-2.0, 8, 0.2), S(-2.0, -14, 0.24), S(0.6, -14, 0.24), S(0.6, 2, 0.24), S(0.6, 2, -0.04)], 0.11)
        valve(p, S(-2.75, 24, 0.0), S(-2.75, 24, 1) - S(-2.75, 24, 0), 0.25, "Copper")
        for x in (2.1, 2.75):
            pipe(p, [S(x, 38, -0.05), S(x, 26, 0.3), V(x, s * (r + 0.24), 0.02)], 0.15)
            flange(p, V(x, s * (r + 0.24), 0.0), UP, 0.27, "Copper")
    p.obj("LOW")

    p = Part("SM_Train_SignalLamp")
    p.lathe((0, 0, 0), UP, [(0.24, 0), (0.24, 0.1), (0.13, 0.16), (0.1, 0.3), (0.1, 1.5), (0.16, 1.54), (0.16, 1.64), (0.08, 1.7), (0.08, 1.8)], "Copper", n=10)
    for z in (0.55, 1.1):
        band(p, (0, 0, z), UP, 0.1, 0.09, "Bronze", n=10, th=0.04)
    q = V(0, 0, 2.05)
    p.lathe(q - V(0.17, 0, 0), (1, 0, 0), [(0, 0), (0.24, 0.02), (0.3, 0.1), (0.3, 0.26), (0.36, 0.28), (0.36, 0.38), (0.25, 0.4), (0.24, 0.36)], "Copper", n=14)
    p.lathe(q - V(0.17, 0, 0), (1, 0, 0), [(0.25, 0.37), (0.14, 0.42), (0, 0.43)], "Flame", n=14)
    p.box(q + UP * 0.35, (0.14, 0.2, 0.14), "Bronze")
    p.obj("LOW")

    p = Part("SM_Train_Crates")
    crate(p, (-0.6, 0, 0.0), 0.95, 0.08); crate(p, (0.55, -0.1, 0.0), 0.95, -0.06)
    p.obj("LOW")


# ------------------------------------------------------------------ moving and repeated parts

def moving_parts():
    W, Hh = DOOR_HW, DOOR_Z1 - DOOR_Z0
    # Door leaf. Origin at the bottom middle, slides along X.
    p = Part("SM_Carriage_Door")
    k = 4
    for i in range(k):
        w = W / k
        p.box((-W / 2 + w * (i + 0.5), 0, Hh / 2), (w - 0.02, 0.07, Hh), "Wood")
    for z in (0.1, Hh - 0.1):
        p.box((0, 0.05, z), (W, 0.07, 0.2), "WoodDark")
    for x in (-1, 1):
        p.box((x * (W / 2 - 0.1), 0.05, Hh / 2), (0.2, 0.07, Hh - 0.4), "WoodDark")
    p.beam((-W / 2 + 0.2, 0.045, 0.22), (W / 2 - 0.2, 0.045, Hh - 0.22), 0.2, 0.06, "WoodDark", up=(0, 1, 0))
    p.beam((W / 2 - 0.2, 0.05, 0.22), (-W / 2 + 0.2, 0.05, Hh - 0.22), 0.2, 0.06, "WoodDark", up=(0, 1, 0))
    for x in (-0.5, 0.5):
        p.box((x, 0.06, Hh - 0.02), (0.12, 0.1, 0.34), "Bronze")
        p.lathe((x, 0.02, Hh + 0.08), (0, 1, 0), [(0, 0), (0.11, 0), (0.11, 0.09), (0, 0.09)], "Bronze", n=10)
    p.tube([(W / 2 - 0.12, 0.08, 0.85), (W / 2 - 0.12, 0.18, 0.9), (W / 2 - 0.12, 0.18, 1.2), (W / 2 - 0.12, 0.08, 1.25)], 0.03, "IronDark", n=6)
    p.obj("LOW")

    # Boarding ramp. Origin on its hinge, points along +Y when lowered flat.
    p = Part("SM_Carriage_Ramp")
    L, W2 = 2.5, 2 * DOOR_HW - 0.1
    for i in range(7):
        w = W2 / 7
        p.box((-W2 / 2 + w * (i + 0.5), L / 2, 0), (w - 0.025, L, 0.07), "Wood")
    for y in (0.12, 0.85, 1.6, L - 0.12):
        p.box((0, y, 0.05), (W2, 0.13, 0.05), "IronDark")
        for i in range(7): p.rivet((-W2 / 2 + W2 / 7 * (i + 0.5), y, 0.075), UP, 0.04, "IronDark")
    for s in (-1, 1):
        p.box((s * W2 / 2, L / 2, 0), (0.09, L, 0.13), "IronDark")
    p.cyl((-W2 / 2, 0, 0), (W2 / 2, 0, 0), 0.07, "Bronze", n=8)
    p.obj("LOW")

    # Wheelset: turns about its own Y axis.
    p = Part("SM_Train_Wheelset")
    r, g = WHEEL_R - 0.03, GAUGE / 2
    p.cyl((0, -g - 0.25, 0), (0, g + 0.25, 0), 0.075, "Steel", n=10)
    for s in (-1, 1):
        A = (0, s, 0)
        b = V(0, s * g, 0)
        p.lathe(b, A, [(r - 0.13, -0.06), (r + 0.05, -0.06), (r + 0.05, -0.01), (r, 0.0), (r - 0.015, 0.12), (r - 0.13, 0.12)], "Steel", n=20, close=True)
        p.lathe(b, A, [(0, -0.08), (0.15, -0.08), (0.15, 0.14), (0.09, 0.2), (0, 0.2)], "Bronze", n=10)
        for i in range(8):
            a = math.pi * i / 4
            d = V(math.cos(a), 0, math.sin(a))
            p.beam(b + d * 0.12 + V(0, s * 0.03, 0), b + d * (r - 0.1) + V(0, s * 0.03, 0), 0.085, 0.07, "IronDark", up=A)
    p.obj("LOW")

    # Bogie frame without wheels. Origin on the rails under its pivot.
    p = Part("SM_Train_Bogie")
    ax = 0.85
    for s in (-1, 1):
        y = s * (GAUGE / 2 + 0.36)
        prof = [(-1.5, 0.52), (-1.5, 0.72), (-0.45, 0.72), (-0.2, 0.86), (0.2, 0.86), (0.45, 0.72), (1.5, 0.72), (1.5, 0.52), (0.5, 0.52), (0.3, 0.34), (-0.3, 0.34), (-0.5, 0.52)]
        order = prof
        p.prism([(x, y - 0.07, z) for x, z in order], [(x, y + 0.07, z) for x, z in order], "IronDark")
        for x in (-ax, ax):
            p.box((x, y + s * 0.05, WHEEL_R - 0.03), (0.34, 0.2, 0.36), "Iron", bev=0.04)
            p.lathe((x, y + s * 0.14, WHEEL_R - 0.03), (0, s, 0), [(0.13, 0), (0.13, 0.07), (0, 0.09)], "Bronze", n=10)
        for x in (-0.16, 0, 0.16):
            p.lathe((x, y + s * 0.13, 0.36), UP, [(0.06, 0), (0.08, 0.06), (0.06, 0.12), (0.08, 0.18), (0.06, 0.24), (0.08, 0.3), (0.06, 0.36)], "Steel", n=6)
    p.box((0, 0, 0.72), (0.6, 2.2, 0.2), "IronDark")
    p.cyl((0, 0, 0.8), (0, 0, 0.92), 0.34, "Bronze", n=12)
    p.obj("LOW")

    # Gangway between two cars. Round ends keep the floor closed while the cars turn.
    p = Part("SM_Train_Gangway")
    hw, hl = 2.2, 1.25
    ring = [(-hl, -hw)] + [(hl * 0 + x, y) for x, y in ((hl, -hw), (hl, hw), (-hl, hw))]
    p.prism([(x, y, 0.0) for x, y in ring], [(x * 0.94, y, 0.045) for x, y in ring], "Deck")
    grate(p, -1.0, 1.0, -1.95, 1.95, 0.046, step=0.36, bar=0.08)
    for s in (-1, 1):
        y = s * (hw + 0.05)
        for x in (-0.75, 0.75):
            p.box((x, y, 0.5), (0.1, 0.1, 1.0), "IronDark")
            p.lathe((x, y, 1.0), UP, [(0.09, 0), (0.1, 0.07), (0, 0.16)], "Bronze", n=8)
        for h, sg in ((0.95, 0.18), (0.55, 0.12)):
            p.tube([(-0.75 + 1.5 * t / 6, y, h - sg * (1 - (t / 3 - 1) ** 2)) for t in range(7)], 0.035, "Bronze", n=6)
    # Coupler and safety chains below.
    z = 1.35 - DECK_Z
    p.box((0, 0, z), (0.95, 0.22, 0.2), "IronDark", bev=0.03)
    for x in (-0.28, 0.28):
        p.box((x, 0, z), (0.24, 0.5, 0.42), "Iron", bev=0.05)
    p.cyl((0, 0, z - 0.3), (0, 0, z + 0.34), 0.1, "Bronze", n=10)
    for s in (-1, 1):
        p.tube([(-0.42 + 0.84 * t / 6, s * 0.8, z + 0.1 - 0.3 * (1 - (t / 3 - 1) ** 2)) for t in range(7)], 0.045, "IronDark", n=6)
    p.obj("LOW")

    # Rail that closes the open end of the last car.
    p = Part("SM_Train_EndRail")
    rail(p, (0, -OPEN_HW, 0), (0, OPEN_HW, 0))
    p.box((-0.06, 0, 0.6), (0.2, 0.5, 0.16), "IronDark"); p.box((0, 0, 0.47), (0.13, 0.13, 0.94), "IronDark")   # post and bracket behind the tail lamp
    p.lathe((-0.12, 0, 0.62), (-1, 0, 0), [(0.0, 0), (0.34, 0), (0.34, 0.1), (0.2, 0.2), (0, 0.2)], "Bronze", n=12)
    p.lathe((-0.33, 0, 0.62), (-1, 0, 0), [(0.2, 0), (0, 0.02)], "AccentRed", n=12)
    p.obj("LOW")

    # Ballista: base stays put, head turns about Z and tilts about Y at its origin.
    p = Part("SM_Train_Ballista_Base"); p.xf = Matrix.Scale(1.25, 4)
    p.lathe((0, 0, 0), UP, [(0.85, 0), (0.85, 0.12), (0.7, 0.2), (0.42, 0.26), (0.34, 0.62), (0.5, 0.72), (0.5, 0.84), (0, 0.84)], "IronDark", n=16)
    for i in range(8):
        a = math.pi * i / 4
        p.rivet((0.76 * math.cos(a), 0.76 * math.sin(a), 0.16), UP, 0.06, "Bronze")
    p.lathe((0, 0, 0.3), UP, [(0.38, 0), (0.46, 0), (0.46, 0.1), (0.38, 0.1)], "Bronze", n=16)
    p.obj("LOW")
    p = Part("SM_Train_Ballista_Head"); p.xf = Matrix.Scale(1.3, 4)
    p.cyl((0, -0.4, 0), (0, 0.4, 0), 0.09, "Steel", n=10)             # axle through the stock and both cheeks
    p.box((0, 0, -0.4), (0.5, 0.7, 0.1), "Iron", bev=0.02)             # turntable that the cheeks stand on
    for s in (-1, 1):
        p.hull([(x, s * yy, z) for yy in (0.24, 0.36) for x, z in ((-0.3, -0.42), (0.3, -0.42), (0.16, 0.12), (-0.16, 0.12))], "Iron")
        p.lathe((0, s * 0.36, 0), (0, s, 0), [(0.14, 0), (0.14, 0.06), (0, 0.08)], "Bronze", n=10)
        # Shield plates protect whoever aims it.
        p.beam((0.12, s * 0.3, 0.1), (0.46, s * 0.3, 0.12), 0.08, 0.08, "Iron")
        p.hull([(0.42 + dx - 0.12 * k, s * y, z) for dx in (0, 0.07) for k, y, z in ((0, 0.2, 0.62), (0, 0.2, -0.3), (2, 0.85, -0.22), (2, 0.8, 0.5))], "Iron")
        # Recurve steel arms.
        arm = [(1.02, 0.12, 0.13), (1.0, 0.5, 0.16), (0.78, 0.95, 0.12), (0.55, 1.25, 0.08), (0.62, 1.42, 0.05)]
        for i, (a, b) in enumerate(zip(arm, arm[1:])):
            p.beam((a[0], s * a[1], 0.06), (b[0], s * b[1], 0.06), 0.13 - 0.02 * i, 0.17 - 0.025 * i, "Steel")
        p.beam((0.6, s * 1.4, 0.06), (-0.55, s * 0.03, 0.1), 0.025, 0.025, "Canvas")
    p.box((0.1, 0, -0.02), (2.1, 0.26, 0.2), "Wood", bev=0.03)
    p.box((0.95, 0, 0.03), (0.36, 0.46, 0.34), "Bronze", bev=0.04)
    p.box((0.2, 0, 0.1), (1.8, 0.1, 0.05), "Bronze")
    p.cyl((-0.6, 0, 0.17), (1.35, 0, 0.17), 0.04, "WoodDark", n=6)
    p.lathe((1.35, 0, 0.17), (1, 0, 0), [(0.04, 0), (0.12, 0.04), (0, 0.34)], "Steel", n=4)
    p.cyl((-0.75, -0.34, 0), (-0.75, 0.34, 0), 0.1, "Bronze", n=10)
    for s in (-1, 1):
        for i in range(4):
            a = math.pi * i / 2 + 0.4
            p.beam((-0.75, s * 0.34, 0), (-0.75 + 0.3 * math.cos(a), s * 0.36, 0.3 * math.sin(a)), 0.05, 0.05, "WoodDark")
    p.obj("LOW")


# ------------------------------------------------------------------ stations. Origin: middle of the 5 x 9.4 m station zone, on the deck.

def crate(p, c, s, rz=0.0, role="Wood"):
    old = p.xf
    p.xf = old @ Matrix.Translation(Vector(c)) @ Matrix.Rotation(rz, 4, "Z")
    p.box((0, 0, s / 2), (s * 0.94, s * 0.94, s * 0.94), role)
    w = s * 0.13
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.box((sx * (s - w) / 2, sy * (s - w) / 2, s / 2), (w, w, s), "WoodDark")
    for z in (w / 2, s - w / 2):
        for k in (-1, 1):
            p.box((0, k * (s - w) / 2, z), (s - 2 * w, w, w), "WoodDark")
            p.box((k * (s - w) / 2, 0, z), (w, s - 2 * w, w), "WoodDark")
    p.xf = old


def barrel(p, c, r=0.32, h=0.9):
    p.lathe(c, UP, [(0, 0), (r * 0.82, 0), (r, h * 0.35), (r, h * 0.65), (r * 0.82, h), (r * 0.72, h), (r * 0.72, h - 0.05), (0, h - 0.05)], "Wood", n=12)
    for t, k in ((0.12, 0.9), (0.38, 1.02), (0.62, 1.02), (0.88, 0.9)):
        p.lathe(Vector(c) + UP * h * t, UP, [(r * k * 0.95, -0.03), (r * k + 0.02, -0.03), (r * k + 0.02, 0.03), (r * k * 0.95, 0.03)], "IronDark", n=12)


def banner(p, c, role, h=3.1):
    old, p.xf = p.xf, p.xf @ Matrix.Translation(Vector(c)) @ Matrix.Rotation(-math.pi / 2, 4, "Z")
    c = V(0, 0, 0)
    p.lathe(c, UP, [(0.22, 0), (0.22, 0.08), (0.06, 0.16), (0.05, h), (0, h)], "WoodDark", n=8)
    p.lathe(c + UP * h, UP, [(0.05, 0), (0.12, 0.08), (0, 0.32)], "Bronze", n=6)
    p.beam(c + V(0, -0.5, h - 0.15), c + V(0, 0.5, h - 0.15), 0.06, 0.06, "WoodDark")
    k = 6
    for sd in (0, 1):
        vs = []
        for j in range(k + 1):
            z = h - 0.2 - 1.5 * j / k
            x = 0.06 + 0.1 * math.sin(j * 1.1) * j / k + (0.02 if sd else -0.02)
            vs.append([c + V(x, y, z - (0.28 * (1 - abs(y) / 0.42) * -1 if j == k else 0)) for y in (-0.42, 0, 0.42)])
        for a, b in zip(vs, vs[1:]):
            for i in range(2):
                q = [a[i], a[i + 1], b[i + 1], b[i]]
                p.poly(q if not sd else q[::-1], role, tint=0.4)
    p.lathe(c + V(0.12, 0, h - 0.8), (1, 0, 0), [(0.2, 0), (0.24, 0.02), (0.2, 0.03), (0.0, 0.03)], "Bronze", n=8)
    p.xf = old


def rug(p, x0, x1, y0, y1, role, edge):
    """Flat coloured floor that tells players from above which station this is."""
    p.prism([(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)], [(x0 + .03, y0 + .03, 0.03), (x1 - .03, y0 + .03, 0.03), (x1 - .03, y1 - .03, 0.03), (x0 + .03, y1 - .03, 0.03)], edge)
    i = 0.16
    p.prism([(x0 + i, y0 + i, 0.01), (x1 - i, y0 + i, 0.01), (x1 - i, y1 - i, 0.01), (x0 + i, y1 - i, 0.01)],
            [(x0 + i, y0 + i, 0.04), (x1 - i, y0 + i, 0.04), (x1 - i, y1 - i, 0.04), (x0 + i, y1 - i, 0.04)], role)


def emblem(p, kind, accent):
    """Round floor plate with a big picture: sword = heroes, shield = armour, gear = train."""
    p.lathe((0, 0, 0), UP, [(1.22, 0), (1.18, 0.05), (1.0, 0.05), (0.98, 0.035), (0, 0.035)], "Bronze", n=20)
    p.lathe((0, 0, 0), UP, [(1.0, 0.03), (0.98, 0.042), (0, 0.042)], "IronDark", n=20)
    f = lambda pts: p.prism([(x, y, 0.03) for x, y in pts], [(x, y, 0.075) for x, y in pts], accent)
    if kind == "sword":
        f([(-0.2, -0.11), (0.62, -0.11), (0.62, 0.11), (-0.2, 0.11)]); f([(0.62, -0.11), (0.86, 0), (0.62, 0.11)])
        f([(-0.32, -0.36), (-0.2, -0.36), (-0.2, 0.36), (-0.32, 0.36)]); f([(-0.68, -0.07), (-0.32, -0.07), (-0.32, 0.07), (-0.68, 0.07)])
        f([(-0.84, -0.12), (-0.66, -0.12), (-0.66, 0.12), (-0.84, 0.12)])
    elif kind == "shield":
        f([(-0.02, -0.55), (0.6, -0.55), (0.6, 0.55), (-0.02, 0.55)]); f([(-0.75, 0), (-0.42, -0.36), (-0.42, 0.36)]); f([(-0.42, -0.36), (-0.02, -0.55), (-0.02, 0.55), (-0.42, 0.36)])
        p.prism([(-0.55, -0.08, 0.05), (0.6, -0.08, 0.05), (0.6, 0.08, 0.05), (-0.55, 0.08, 0.05)], [(-0.55, -0.08, 0.1), (0.6, -0.08, 0.1), (0.6, 0.08, 0.1), (-0.55, 0.08, 0.1)], "Bronze")
    else:
        p.lathe((0, 0, 0), UP, [(0.28, 0.03), (0.6, 0.03), (0.6, 0.075), (0.28, 0.075)], accent, n=16, close=True)
        for i in range(8):
            a = math.pi * i / 4
            p.beam((0.56 * math.cos(a), 0.56 * math.sin(a), 0.052), (0.84 * math.cos(a), 0.84 * math.sin(a), 0.052), 0.24, 0.045, accent)


def station_camp():
    p = Part("SM_Station_Camp")
    emblem(p, "sword", "AccentRed")
    canvas = load_quads("Tent")
    for s in (1, -1):
        rug(p, -2.4, 2.4, 1.6 if s > 0 else -4.6, 4.6 if s > 0 else -1.6, "ClothRed", "Bronze")
    for (x, y, rz) in ((-0.75, 3.25, 0.06), (-0.75, -3.25, -0.05)):
        M = Matrix.Translation((x, y, 0.04)) @ Matrix.Rotation(rz, 4, "Z")
        add_mesh(p, canvas, "Canvas", 0.3 + 0.4 * (y > 0), xf=M)
        old, p.xf = p.xf, M
        for sx in (-1.42, 1.42):
            p.beam((sx, 0, 0), (sx, 0, 1.98), 0.08, 0.08, "WoodDark")
        p.beam((-1.62, 0, 1.68), (1.62, 0, 1.68), 0.07, 0.07, "WoodDark")
        for sx in (-1, 1):
            for sy in (-1, 1):
                p.beam((sx * 1.42, 0, 1.9), (sx * 1.95, sy * 1.0, 0.02), 0.025, 0.025, "Canvas")
                p.beam((sx * 1.92, sy * 0.96, -0.02), (sx * 2.0, sy * 1.06, 0.2), 0.05, 0.05, "WoodDark")
        p.box((-0.2, 0, 0.06), (2.0, 0.8, 0.14), "ClothTeal", bev=0.04)
        p.cyl((0.88, -0.35, 0.17), (0.88, 0.35, 0.17), 0.13, "Leather", n=8)
        p.xf = old
    # Campfire with seats.
    c = V(1.45, 2.6, 0.04)
    for i in range(9):
        a = 2 * math.pi * i / 9
        p.lathe(c + V(math.cos(a), math.sin(a), 0) * 0.42, UP, [(0.13, 0), (0.12, 0.1), (0, 0.17)], "Stone", n=5)
    for i in range(5):
        a = 2 * math.pi * i / 5
        d = V(math.cos(a), math.sin(a), 0)
        p.cyl(c + d * 0.34 + UP * 0.05, c + UP * 0.38, 0.05, "WoodDark", n=6)
    p.lathe(c, UP, [(0.2, 0.08), (0.24, 0.25), (0.13, 0.5), (0, 0.85)], "Glow", n=6)
    p.lathe(c + V(0.07, 0.05, 0), UP, [(0.09, 0.2), (0.1, 0.3), (0, 0.58)], "Flame", n=5)
    p.cyl((1.0, 1.85, 0.18), (2.0, 1.8, 0.18), 0.15, "Wood", n=8)
    p.cyl((2.2, 2.2, 0.18), (2.22, 3.0, 0.18), 0.15, "Wood", n=8)
    # Training posts: this is where heroes are upgraded. Bare and dull, so nobody mistakes them for a person.
    for x, y in ((1.32, -2.95), (1.32, -4.1)):
        q = V(x, y, 0.04)
        p.box(q + UP * 0.08, (0.8, 0.8, 0.16), "WoodDark", bev=0.03)
        p.box(q + UP * 0.8, (0.24, 0.24, 1.6), "Wood", bev=0.03)
        for z in (0.55, 1.0):
            p.box(q + UP * z, (0.32, 0.32, 0.2), "Leather", bev=0.03)
        p.beam(q + V(-0.62, 0, 1.35), q + V(0.62, 0, 1.35), 0.13, 0.13, "WoodDark")
    # Weapon rack.
    for y in (-4.6, -2.9):
        p.beam((2.25, y, 0.04), (2.25, y, 1.25), 0.1, 0.1, "WoodDark")
    for z in (0.35, 1.1):
        p.beam((2.25, -4.6, z), (2.25, -2.9, z), 0.08, 0.1, "WoodDark")
    for i, y in enumerate((-4.35, -3.75, -3.15)):
        p.beam((2.05, y, 0.06), (2.2, y, 1.5 + 0.25 * (i % 2)), 0.1, 0.1, "Leather" if i % 2 else "Wood")
        p.lathe((2.2, y, 1.46 + 0.25 * (i % 2)), UP, [(0, 0), (0.1, 0.01), (0.24, 0.22), (0, 0.77)], "Steel", n=4)
    for y, r in ((1.8, "AccentRed"), (-1.8, "AccentRed")):
        banner(p, (-2.15, y, 0.0), r)
    crate(p, (2.0, 4.15, 0.04), 0.7, 0.2); crate(p, (1.25, 4.3, 0.04), 0.5, -0.3)
    barrel(p, (2.1, 3.5, 0.04), 0.28, 0.75)
    p.obj("LOW")


def station_forge():
    p = Part("SM_Station_Forge")
    emblem(p, "shield", "AccentOrange")
    rug(p, -2.4, 2.4, 1.6, 4.6, "Stone", "IronDark"); rug(p, -2.4, 2.4, -4.6, -1.6, "Stone", "IronDark")
    # Furnace.
    c = V(-0.7, 3.4, 0.03)
    p.box(c + UP * 0.45, (2.1, 1.9, 0.9), "Stone", bev=0.07, taper=(0.94, 0.94))
    for sx in (-1, 1):
        p.box(c + V(sx * 0.78, 0.05, 1.25), (0.42, 1.6, 0.75), "Stone", bev=0.06)
    p.box(c + V(0, 0.65, 1.25), (1.2, 0.42, 0.75), "Stone", bev=0.05)
    p.box(c + V(0, -0.12, 0.93), (1.14, 1.2, 0.1), "Glow")
    rr = random.Random(3)
    for i in range(14):
        p.lathe(c + V(rr.uniform(-0.5, 0.5), rr.uniform(-0.6, 0.35), 1.0), (rr.random() - .5, rr.random() - .5, 1), [(0, -0.1), (0.13, 0), (0, 0.1)], "Coal" if i % 3 else "Glow", n=5)
    p.box(c + UP * 1.68, (2.15, 1.9, 0.14), "Bronze", bev=0.03)
    p.box(c + V(0, 0.05, 2.02), (1.95, 1.7, 0.54), "IronDark", taper=(0.36, 0.4))
    p.lathe(c + V(0, 0.05, 2.2), UP, [(0.36, 0), (0.34, 0.42), (0.5, 0.5), (0.5, 0.74), (0.38, 0.76), (0.3, 0.6), (0, 0.56)], "IronDark", n=12)
    p.lathe(c + V(0, 0.05, 2.5), UP, [(0.3, -0.05), (0.42, -0.05), (0.42, 0.07), (0.3, 0.07)], "Bronze", n=12)
    # Bellows.
    b = V(-0.7 + 1.65, 3.6, 0.0)
    p.box(b + V(0.1, 0, 0.3), (0.75, 0.9, 0.6), "WoodDark")
    for y in (-0.3, 0.3): p.box(b + V(0.42, y, 0.66), (0.1, 0.1, 0.16), "WoodDark")
    p.box(b + V(-0.05, 0, 0.7), (0.3, 0.24, 0.26), "WoodDark")
    p.hull([b + V(x, y, z) for x, y, z in ((-0.45, -0.1, 0.8), (-0.45, 0.1, 0.8), (-0.45, -0.1, 0.9), (-0.45, 0.1, 0.9), (0.5, -0.4, 0.62), (0.5, 0.4, 0.62), (0.55, -0.4, 1.25), (0.55, 0.4, 1.25))], "Leather")
    p.hull([b + V(x, y, z) for x, y, z in ((-0.5, -0.12, 0.92), (-0.5, 0.12, 0.92), (0.62, -0.44, 1.27), (0.62, 0.44, 1.27), (-0.5, -0.12, 0.98), (-0.5, 0.12, 0.98), (0.62, -0.44, 1.35), (0.62, 0.44, 1.35))], "Wood")
    p.beam(b + V(0.5, 0, 1.32), b + V(1.1, 0, 1.6), 0.07, 0.07, "WoodDark")
    # Anvil on a stump.
    a = V(0.6, 2.3, 0.03)
    with Big(p, a, 1.45):
        p.lathe(a, UP, [(0.4, 0), (0.34, 0.1), (0.34, 0.5), (0, 0.5)], "Wood", n=10)
        p.lathe(a, UP, [(0.33, 0.36), (0.37, 0.36), (0.37, 0.44), (0.33, 0.44)], "IronDark", n=10)
        p.box(a + UP * 0.58, (0.5, 0.36, 0.16), "Steel", taper=(0.6, 0.6)); p.box(a + UP * 0.7, (0.28, 0.2, 0.12), "Steel")
        p.box(a + V(-0.04, 0, 0.86), (0.72, 0.3, 0.22), "Steel", bev=0.03)
        p.lathe(a + V(0.32, 0, 0.88), (1, 0, 0.12), [(0.12, 0), (0, 0.42)], "Steel", n=8)
        p.beam(a + V(-0.2, -0.05, 1.0), a + V(0.25, 0.08, 1.0), 0.09, 0.045, "Glow")
        p.beam(a + V(-0.28, 0.3, 0.55), a + V(-0.1, 0.42, 0.02), 0.045, 0.045, "Wood"); p.box(a + V(-0.28, 0.3, 0.58), (0.26, 0.13, 0.13), "Steel")
    # Quench trough.
    q = V(2.0, 2.35, 0.03)
    p.box(q + UP * 0.05, (0.7, 1.2, 0.1), "WoodDark")
    for sx in (-1, 1):
        p.box(q + V(sx * 0.31, 0, 0.32), (0.08, 1.2, 0.5), "Wood")
        p.box(q + V(0, sx * 0.56, 0.32), (0.54, 0.08, 0.5), "Wood")
        p.box(q + V(0, sx * 0.4, 0.3), (0.74, 0.08, 0.08), "IronDark")
    p.box(q + UP * 0.42, (0.54, 1.04, 0.04), "ClothTeal")
    # Low armour rack: this is where armour is upgraded. Three plates lean back so their faces show from above.
    d = V(0.55, -3.45, 0.03)
    for sx in (-1, 1):
        p.beam(d + V(sx * 1.05, -0.35, 0), d + V(sx * 1.05, 0.3, 1.0), 0.12, 0.12, "WoodDark")
        p.beam(d + V(sx * 1.05, 0.6, 0), d + V(sx * 1.05, 0.25, 0.95), 0.1, 0.1, "WoodDark")
    p.beam(d + V(-1.15, 0.27, 0.95), d + V(1.15, 0.27, 0.95), 0.1, 0.1, "Wood")
    p.beam(d + V(-1.15, -0.34, 0.1), d + V(1.15, -0.34, 0.1), 0.14, 0.12, "Wood")
    ex, ey = V(1, 0, 0), V(0, 0.55, 0.84).normalized()
    ez = ex.cross(ey)
    for i, cl in ((-1, "Plate"), (0, "Leather"), (1, "Plate")):
        c = d + V(i * 0.68, 0.005, 0.53)
        out = [(-0.3, 0.42), (-0.3, 0.1), (-0.24, -0.34), (-0.07, -0.44), (0.07, -0.44), (0.24, -0.34), (0.3, 0.1), (0.3, 0.42)]
        lo = [c + ex * x + ey * y for x, y in out]
        p.prism(lo, [c + ex * x * 0.8 + ey * y * 0.84 + ez * 0.17 for x, y in out], cl)
        p.beam(c - ey * 0.3 + ez * 0.17, c + ey * 0.2 + ez * 0.17, 0.07, 0.05, "Bronze", up=ez)
    # Tool wall and grindstone.
    for y in (-4.5, -2.2):
        p.beam((-2.2, y, 0.03), (-2.2, y, 1.9), 0.12, 0.12, "WoodDark")
    p.box((-2.2, -3.35, 1.25), (0.06, 2.3, 1.0), "Wood")
    for i, y in enumerate((-4.05, -3.35, -2.65)):
        p.beam((-2.12, y, 0.95), (-2.12, y, 1.45), 0.1, 0.1, "Leather")
        p.box((-2.08, y, 1.55), (0.16, 0.5 if i % 2 else 0.3, 0.24 if i % 2 else 0.44), "Steel")
    g = V(-1.0, -3.9, 0.03)
    p.lathe(g + V(0, -0.1, 0.62), (0, 1, 0), [(0, 0), (0.42, 0), (0.42, 0.18), (0, 0.18)], "Stone", n=16)
    p.cyl(g + V(0, -0.4, 0.62), g + V(0, 0.4, 0.62), 0.045, "IronDark", n=6)
    for s in (-1, 1):
        for x in (-0.35, 0.35):
            p.beam(g + V(x, s * 0.28, 0), g + V(0, s * 0.28, 0.66), 0.08, 0.08, "WoodDark")
    for i in range(12):
        p.lathe(V(1.9 + rr.uniform(-0.35, 0.3), 4.1 + rr.uniform(-0.35, 0.3), 0.1 + rr.random() * 0.25), (rr.random() - .5, rr.random() - .5, 1), [(0, -0.17), (0.22, 0), (0, 0.18)], "Coal", n=5)
    for y in (1.8, -1.8):
        banner(p, (-2.15, y, 0), "AccentOrange")
    barrel(p, (2.0, -4.2, 0.03)); crate(p, (2.0, -2.1, 0.03), 0.62, 0.15)
    p.obj("LOW")


def gear(p, c, axis, r, w, teeth, role="Bronze"):
    c, z = Vector(c), Vector(axis).normalized()
    x = z.orthogonal().normalized(); y = z.cross(x)
    p.lathe(c - z * w / 2, z, [(r * 0.62, 0), (r * 0.86, 0), (r * 0.86, w), (r * 0.62, w)], role, n=teeth, close=True)
    p.lathe(c - z * w * 0.7, z, [(0, 0), (r * 0.22, 0), (r * 0.22, w * 1.4), (0, w * 1.4)], role, n=8)
    for i in range(teeth):
        a = 2 * math.pi * i / teeth
        d = x * math.cos(a) + y * math.sin(a)
        p.beam(c + d * r * 0.84, c + d * r, r * 2.6 / teeth, w * 0.9, role, up=z)
    for i in range(5):
        a = 2 * math.pi * i / 5
        d = x * math.cos(a) + y * math.sin(a)
        p.beam(c + d * r * 0.2, c + d * r * 0.66, r * 0.16, w * 0.6, role, up=z)


def station_workshop():
    p = Part("SM_Station_Workshop")
    emblem(p, "gear", "AccentTeal")
    rug(p, -2.4, 2.4, 1.6, 4.6, "ClothTeal", "Bronze"); rug(p, -2.4, 2.4, -4.6, -1.6, "ClothTeal", "Bronze")
    # Jib crane holding a gear.
    c = V(-1.6, 3.6, 0.03)
    p.lathe(c, UP, [(0.5, 0), (0.5, 0.15), (0.24, 0.25), (0.19, 2.75), (0.28, 2.8), (0.28, 3.0), (0, 3.02)], "IronDark", n=12)
    e = c + V(2.5, -0.7, 2.85)
    d = V(2.5, -0.7, 0).normalized()
    p.beam(c + UP * 2.85, e, 0.2, 0.26, "Hazard", bev=0.03)
    p.beam(c + UP * 1.7, c + d * 1.5 + UP * 2.75, 0.13, 0.13, "Hazard")
    p.box(e - d * 0.45, (0.36, 0.36, 0.4), "IronDark", bev=0.05)
    k = e - d * 0.45
    p.cyl(k - UP * 0.2, k - UP * 0.75, 0.03, "Steel", n=6)
    p.tube([k + V(0, 0, -0.72), k + V(0.12, 0, -0.84), k + V(0.1, 0, -0.98), k + V(-0.02, 0, -1.03), k + V(-0.12, 0, -0.95)], 0.045, "Steel", n=6)
    gear(p, k + V(0, 0, -1.62), (0.2, 0.55, 0.8), 0.85, 0.24, 10)
    # Donkey boiler.
    b = V(0.7, 3.95, 0.03)
    p.lathe(b, UP, [(0.5, 0), (0.5, 0.12), (0.42, 0.16), (0.42, 1.2), (0.3, 1.42), (0.12, 1.5), (0.12, 1.9), (0.2, 2.0), (0.1, 2.02), (0, 1.95)], "Iron", n=14)
    for z in (0.3, 0.75, 1.15):
        p.lathe(b + UP * z, UP, [(0.4, -0.05), (0.46, -0.05), (0.46, 0.05), (0.4, 0.05)], "Bronze", n=14)
    p.box(b + V(0, -0.42, 0.5), (0.3, 0.08, 0.26), "Glow"); p.box(b + V(0, -0.43, 0.68), (0.42, 0.12, 0.08), "Bronze"); p.box(b + V(0, -0.43, 0.33), (0.42, 0.12, 0.08), "Bronze")
    p.tube([b + V(0.35, 0, 1.0), b + V(0.75, 0, 1.0), b + V(0.95, 0, 0.8), b + V(0.95, 0, 0.05)], 0.07, "Bronze", n=8)
    # Workbench with a vise and a drawing: this is where the train is upgraded.
    w = V(0.0, -2.5, 0.03)
    p.box(w + UP * 0.86, (2.6, 0.95, 0.12), "Wood", bev=0.02)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.box(w + V(sx * 1.15, sy * 0.36, 0.4), (0.14, 0.14, 0.8), "WoodDark")
    p.box(w + UP * 0.28, (2.3, 0.75, 0.07), "WoodDark")
    p.box(w + V(0.1, 0.05, 0.93), (1.25, 0.8, 0.03), "Canvas", rot=Matrix.Rotation(0.12, 3, "Z"))
    p.cyl(w + V(-0.42, -0.32, 0.97), w + V(-0.42, 0.4, 0.97), 0.045, "Canvas", n=8)
    p.box(w + V(1.05, 0.25, 1.02), (0.3, 0.26, 0.2), "IronDark"); p.box(w + V(1.05, 0.5, 0.97), (0.14, 0.4, 0.08), "IronDark"); p.box(w + V(1.05, 0.52, 1.06), (0.34, 0.09, 0.26), "Steel"); p.box(w + V(1.05, 0.36, 1.16), (0.34, 0.07, 0.12), "Steel")
    p.cyl(w + V(1.05, 0.5, 1.02), w + V(1.05, 0.8, 1.02), 0.035, "Steel", n=6); p.beam(w + V(0.88, 0.78, 1.02), w + V(1.22, 0.78, 1.02), 0.035, 0.035, "Steel")
    gear(p, w + V(-0.95, 0.05, 0.99), (0, 0, 1), 0.36, 0.14, 8)
    p.beam(w + V(-0.25, -0.35, 0.96), w + V(0.35, -0.42, 0.96), 0.07, 0.04, "Steel")
    lantern(p, w + V(-1.2, -0.3, 0.92), 0.4)
    # Parts rack with gears, spare wheel and toolbox.
    for y in (-4.55, -3.1):
        for x in (-2.3, -1.75):
            p.beam((x, y, 0.03), (x, y, 1.7), 0.09, 0.09, "WoodDark")
    for z in (0.3, 0.95, 1.6):
        p.box((-2.02, -3.82, z), (0.66, 1.6, 0.07), "Wood")
    gear(p, (-2.0, -4.15, 0.6), (1, 0.15, 0), 0.27, 0.12, 10); gear(p, (-2.0, -3.5, 0.55), (1, -0.1, 0), 0.22, 0.1, 9, "Steel")
    gear(p, (-2.0, -3.8, 1.28), (1, 0, 0), 0.28, 0.12, 10); crate(p, (-2.0, -3.35, 0.99), 0.36, 0.1); barrel(p, (-2.0, -4.3, 1.63), 0.16, 0.36)
    p.lathe((1.1, -4.35, 0.52), (0.1, 1, 0.28), [(0.34, -0.06), (0.5, -0.06), (0.47, 0.08), (0.34, 0.08)], "Steel", n=18, close=True)
    for i in range(6):
        a = math.pi * i / 3
        zx, ax_ = V(0.1, 1, 0.28).normalized(), None
        xx = zx.orthogonal().normalized(); yy = zx.cross(xx)
        dd = xx * math.cos(a) + yy * math.sin(a)
        p.beam(V(1.1, -4.35, 0.52), V(1.1, -4.35, 0.52) + dd * 0.37, 0.08, 0.07, "IronDark", up=zx)
    p.box((2.0, -3.4, 0.2), (0.5, 0.85, 0.34), "ClothRed", bev=0.03); p.tube([(2.0, -3.65, 0.37), (2.0, -3.65, 0.52), (2.0, -3.15, 0.52), (2.0, -3.15, 0.37)], 0.035, "Steel", n=6)
    crate(p, (2.0, 4.1, 0.03), 0.8, 0.1); crate(p, (1.95, 4.1, 0.83), 0.5, -0.35)
    for y in (1.8, -1.8):
        banner(p, (-2.15, y, 0), "AccentTeal")
    p.obj("LOW")


def cull_hidden(ob, others=()):
    """Deletes faces nobody can see, such as the underside of a rug, so they cost no triangles or texture space."""
    from mathutils.bvhtree import BVHTree
    vs, ps = [], []
    for o in (ob, *others):
        k = len(vs)
        vs += [v.co.copy() for v in o.data.vertices]; ps += [[k + i for i in q.vertices] for q in o.data.polygons]
    tree = BVHTree.FromPolygons(vs, ps)
    dirs = []
    for i in range(14):
        h = 0.12 + 0.86 * (i + 0.5) / 14; a = i * 2.39996
        r = math.sqrt(1 - h * h); dirs.append((r * math.cos(a), r * math.sin(a), h))
    bm = bmesh.new(); bm.from_mesh(ob.data); kill = []
    bm.faces.index_update()
    for f in bm.faces:
        n = f.normal; x = n.orthogonal().normalized(); y = n.cross(x)
        c = f.calc_center_median(); co = [v.co for v in f.verts]
        pts = [c] + [c.lerp(q, 0.9) for q in co] + [c.lerp((co[i] + co[i - 1]) / 2, 0.9) for i in range(len(co))] + [c.lerp(q, 0.5) for q in co]
        seen = False
        for q in pts:
            for d in dirs:
                hit = tree.ray_cast(q + n * 0.002, x * d[0] + y * d[1] + n * d[2], 0.3)
                # A slightly bent four-sided face can hit itself. That says nothing about being covered.
                if hit[0] is None or hit[2] == f.index:
                    seen = True; break
            if seen:
                break
        if not seen:
            kill.append(f)
    k = len(kill)
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    bm.to_mesh(ob.data); bm.free()
    return k


carriage(); engine(); moving_parts(); deck_extras(); station_camp(); station_forge(); station_workshop()
O = bpy.data.objects
import check_structure
for ob in list(bpy.data.collections["LOW"].objects):
    if not ob.name.endswith("_SHELL"):
        base = O[ob.name.replace("_PARTS", "_SHELL")].data if ob.name.endswith("_PARTS") else None
        if ob.name == "SM_Train_Gangway":                 # held by the two car ends it lies between
            q = Part("ends"); q.box((-1.4, 0, -2.2), (2.0, 10, 4.39), "Iron"); q.box((1.4, 0, -2.2), (2.0, 10, 4.39), "Iron"); e = q.obj("LOW"); base = e.data.copy(); bpy.data.objects.remove(e)
        check_structure.report(ob.name, ob.data, base, 0.0 if ob.name.startswith(("SM_Station", "SM_Train_Crates")) else None, PIPE_ENDS.get(ob.name, ()))
for ob in list(bpy.data.collections["LOW"].objects):
    if not ob.name.endswith("_SHELL"):
        mate = [O[ob.name.replace("_PARTS", "_SHELL")]] if ob.name.endswith("_PARTS") else []
        if ob.name.startswith("SM_Station"):
            # The deck under a station hides its underside.
            fl = Part("floor"); fl.poly([(-3, -5, 0), (3, -5, 0), (3, 5, 0), (-3, 5, 0)], "Deck"); mate = [fl.obj("LOW")]
        print("hidden faces removed", ob.name, cull_hidden(ob, mate))
        if ob.name.startswith("SM_Station"):
            bpy.data.objects.remove(mate[0])
for c in ("LOW", "HIGH"):
    for ob in bpy.data.collections[c].objects:
        me = ob.data
        used = {q.material_index for q in me.polygons}
        n4 = sum(len(q.vertices) == 4 for q in me.polygons)
        print("%-4s %-26s quads %5d other %5d tris %6d" % (c, ob.name, n4, len(me.polygons) - n4, sum(len(q.vertices) - 2 for q in me.polygons)))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(WORK, "built.blend"))
