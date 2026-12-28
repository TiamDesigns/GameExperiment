"""Small mesh kit for the humanoid dire wolf. Every part is a closed low-poly piece with a colour tag per face and bone weights per vertex.

Units while building are "u": one pixel of the reference sheet scaled to 2000 px wide.
Axes: +X is the wolf's left, -Y is forward, +Z is up, z = 0 is the ground.
"""
import math
import random

import bpy  # noqa: F401  (must load before bmesh)
import bmesh
import numpy as np

V = lambda *a: np.array(a, float)


def unit(v):
    n = np.linalg.norm(v)
    return v / n if n > 1e-9 else v


class Part:
    def __init__(self, name, verts, faces, tags, weights):
        self.name = name
        self.v = np.array(verts, float)
        self.f = [tuple(f) for f in faces]
        self.tag = list(tags)
        self.w = list(weights)      # one {bone: weight} per vertex
        self.pin = 0                # the first `pin` vertices are buried in another part and must stay there


def as_w(bone):
    return dict(bone) if isinstance(bone, dict) else {bone: 1.0}


def tube(name, rings, side, tag, n=8, jitter=0.05, seed=1, cap=(True, True), tip=None, tip_bone=None, spin=0.5, stagger=0.0):
    """Loft closed rings. A ring is (centre, half width along `side`, half depth, bone or {bone: weight}[, tangent]).

    `tag` is a colour tag or a function of (ring index, column index). `stagger` slides every other column along the limb,
    so the facets form muscle-like diamonds instead of stacked bands.
    """
    rnd = random.Random(seed)
    C = [np.array(r[0], float) for r in rings]
    if tip is not None:
        C.append(np.array(tip, float))
    verts, w, rows = [], [], []
    for i, r in enumerate(rings):
        if len(r) > 4:
            t = unit(np.array(r[4], float))
        else:
            a = unit(C[i] - C[i - 1]) if i else V(0, 0, 0)
            b = unit(C[i + 1] - C[i]) if i + 1 < len(C) else V(0, 0, 0)
            t = unit(a + b)
        s = np.array(side, float)
        s = unit(s - t * s.dot(t))
        d = np.cross(t, s)
        row = []
        for k in range(n):
            ang = 2 * math.pi * (k + spin) / n
            j = 1 + rnd.uniform(-jitter, jitter)
            row.append(len(verts))
            slide = 0
            if stagger and 0 < i < len(rings) - 1:
                q = 1 if (i + k) % 2 else -1
                slide = (C[i + q] - C[i]) * stagger
            verts.append(C[i] + s * math.cos(ang) * r[1] * j + d * math.sin(ang) * r[2] * j + slide)
            w.append(as_w(r[3]))
        rows.append(row)
    faces, tags = [], []
    T = tag if callable(tag) else (lambda i, k: tag)
    for i in range(len(rows) - 1):
        for k in range(n):
            a, b = rows[i][k], rows[i][(k + 1) % n]
            c, d = rows[i + 1][(k + 1) % n], rows[i + 1][k]
            tris = [(a, b, c), (a, c, d)] if ((i + k) % 2) != bool(stagger) else [(a, b, d), (b, c, d)]
            faces += tris
            tags += [T(i, k)] * 2

    def close(row, point, bone, ring, flip):
        verts.append(point)
        w.append(as_w(bone))
        m = len(verts) - 1
        for k in range(n):
            a, b = row[k], row[(k + 1) % n]
            faces.append((b, a, m) if flip else (a, b, m))
            tags.append(T(ring, k))
    if cap[0]:
        close(rows[0], C[0], rings[0][3], 0, True)
    if tip is not None:
        close(rows[-1], C[-1], tip_bone or rings[-1][3], len(rows) - 1, False)
    elif cap[1]:
        close(rows[-1], C[len(rows) - 1], rings[-1][3], len(rows) - 2, False)
    return Part(name, verts, faces, tags, w)


def hull(name, pts, tag, bone):
    """Closed convex hull of the given points."""
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in pts]
    for i, v in enumerate(vs):
        v.index = i
    res = bmesh.ops.convex_hull(bm, input=vs)
    drop = [g for g in set(res['geom_interior'] + res['geom_unused']) if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.delete(bm, geom=drop, context='VERTS')
    bm.verts.index_update()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    V_ = [np.array(v.co) for v in bm.verts]
    F = [tuple(v.index for v in f.verts) for f in bm.faces]
    bm.free()
    T = tag if callable(tag) else (lambda c, nrm: tag)
    tags = []
    for f in F:
        p = [V_[i] for i in f]
        tags.append(T(sum(p) / len(p), unit(np.cross(p[1] - p[0], p[2] - p[0]))))
    return Part(name, V_, F, tags, [as_w(bone)] * len(V_))


def fur(name, root, tip, width, normal, tag, bone, up=0.0, under=6.0, drop=4.0, at=0.35):
    """A tuft of fur: a flat leaf from `root` to `tip`. `up` lifts its ridge above the straight root-tip line."""
    root, tip, nrm = np.array(root, float), np.array(tip, float), unit(np.array(normal, float))
    d = tip - root
    nrm = unit(nrm - unit(d) * nrm.dot(unit(d)))
    s = np.cross(nrm, unit(d))
    m = root + d * at
    return hull(name, [root, m + s * width - nrm * drop, m - s * width - nrm * drop, m + nrm * up, m - nrm * under, tip], tag, bone)


def poly(name, verts, faces, tags, bone):
    """Hand-placed mesh. Faces may be n-gons and are split into fans."""
    F, T = [], []
    for f, t in zip(faces, tags if isinstance(tags, (list, tuple)) else [tags] * len(faces)):
        for i in range(1, len(f) - 1):
            F.append((f[0], f[i], f[i + 1]))
            T.append(t)
    return Part(name, verts, F, T, [as_w(bone)] * len(verts))


def mirror(part, swap=True):
    m = Part(part.name, part.v * V(-1, 1, 1), [f[::-1] for f in part.f], part.tag, part.w)
    if swap:
        r = lambda b: b[:-2] + '.R' if b.endswith('.L') else (b[:-2] + '.L' if b.endswith('.R') else b)
        m.w = [{r(b): x for b, x in w.items()} for w in part.w]
        m.name = r(part.name)
    return m


def strand(name, path, tag, bones, flat=.7, n=4, seed=1, close=True):
    """A torn, wavy strip of cloth or smoke. `path` is (x, y, z, half width) from root to tip; the last point is the tip.
    `bones` is one entry per path point (the last one repeats if the list is short)."""
    b = [bones] if isinstance(bones, (str, dict)) else list(bones)
    b += [b[-1]] * (len(path) - len(b))
    rings = [((x, y, z), w * flat, w, b[i]) for i, (x, y, z, w) in enumerate(path[:-1])]
    p = tube(name, rings, (1, 0, 0), tag, n=n, jitter=.06, seed=seed, spin=0, tip=path[-1][:3], tip_bone=b[len(path) - 1])
    p.pin = n
    return p


def slab(name, rows, thick, centre, tag, bones):
    """A closed sheet of cloth. `rows` is a grid of outer points; the inner face lies `thick` closer to `centre(point)`."""
    rows = [[np.array(p, float) for p in r] for r in rows]
    R, C = len(rows), len(rows[0])
    outer = [p for r in rows for p in r]
    inner = [p + unit(np.array(centre(p), float) - p) * thick for p in outer]
    I = lambda s, i, k: s * R * C + i * C + k
    F, T = [], []
    tg = tag if callable(tag) else (lambda i, k: tag)
    for i in range(R - 1):
        for k in range(C - 1):
            for s in (0, 1):
                a, b, c, d = I(s, i, k), I(s, i, k + 1), I(s, i + 1, k + 1), I(s, i + 1, k)
                t = [(a, b, c), (a, c, d)] if (i + k) % 2 else [(a, b, d), (b, c, d)]
                F += t if s == 0 else [q[::-1] for q in t]
                T += [tg(i, k) if s == 0 else 'void'] * 2
    rim = [(0, k) for k in range(C)] + [(i, C - 1) for i in range(1, R)] + [(R - 1, k) for k in range(C - 2, -1, -1)] + [(i, 0) for i in range(R - 2, 0, -1)]
    for (i, k), (j, m) in zip(rim, rim[1:] + rim[:1]):
        a, b, c, d = I(0, i, k), I(0, j, m), I(1, j, m), I(1, i, k)
        F += [(a, c, b), (a, d, c)]
        T += ['dark'] * 2
    w = bones if callable(bones) else (lambda i, k: bones)
    return Part(name, outer + inner, F, T, [as_w(w(i, k)) for i in range(R) for k in range(C)] * 2)


def on_surface(parts, p, toward):
    """Where a ray from p along `toward` first meets the given parts: (point, weights of the nearest corner)."""
    o, d = np.array(p, float), unit(np.array(toward, float))
    best = (1e9, None, None)
    for q in parts:
        t = q.v[np.array(q.f)]
        e1, e2 = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]
        h = np.cross(d, e2)
        det = (e1 * h).sum(1)
        ok = np.abs(det) > 1e-9
        inv = np.where(ok, 1 / np.where(ok, det, 1), 0)
        s = o - t[:, 0]
        u = (s * h).sum(1) * inv
        c = np.cross(s, e1)
        v = (c @ d) * inv
        L = (e2 * c).sum(1) * inv
        hit = ok & (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (L > 0)
        if hit.any():
            i = np.where(hit, L, 1e9).argmin()
            if L[i] < best[0]:
                pt = o + d * L[i]
                j = min(q.f[i], key=lambda k: np.linalg.norm(q.v[k] - pt))
                best = (L[i], pt, q.w[j])
    return best[1], best[2]


def ribbon(name, parts, path, toward, side, tag, lift=1.5):
    """A glowing stroke laid on the surface. `path` is (x, y, z, half width) along the stroke, `side` the direction of its width."""
    s = unit(np.array(side, float))
    pts = [np.array(p[:3], float) + s * p[3] * q for p in path for q in (1, -1)]
    f = [t for i in range(0, 2 * len(path) - 2, 2) for t in ((i, i + 1, i + 3), (i, i + 3, i + 2))]
    return decal(name, parts, pts, toward, tag, lift, False, f)


def decal(name, parts, outline, toward, tag, lift=1.2, mid=True, faces=None):
    """A thin patch laid on the surface of other parts, such as a glowing slit. Points are given in space and projected along `toward`."""
    d = unit(np.array(toward, float))
    pts = [np.array(p, float) for p in outline]
    if mid:
        pts.append(sum(pts) / len(pts))
    hit = [on_surface(parts, p - d * 90, d) for p in pts]
    if any(h[0] is None for h in hit):
        good = [h for h in hit if h[0] is not None]
        if not good:
            raise ValueError('decal misses the model: ' + name)
        depth = np.mean([h[0] @ d for h in good])
        hit = [h if h[0] is not None else (p + d * (depth - p @ d), good[0][1]) for h, p in zip(hit, pts)]
    v = [h[0] - d * lift for h in hit]
    n = len(outline)
    f = faces or [(i, (i + 1) % n, n) for i in range(n)] if faces or mid else [(0, i, i + 1) for i in range(1, n - 1)]
    a = sum(np.cross(v[i[1]] - v[i[0]], v[i[2]] - v[i[0]]) for i in f)
    if a @ d > 0:
        f = [q[::-1] for q in f]
    return Part(name, v, f, [tag] * len(f), [h[1] for h in hit])
