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


def loft(name, rows, bones, tag, tip=None):
    """Closed skin through rows of hand-placed points, all with the same number of columns. `bones` has one entry per row.
    `tag` is a function of (row, column). `tip` is where the last row closes; without it the row closes on its own middle."""
    n = len(rows[0])
    verts, w = [np.array(p, float) for r in rows for p in r], [as_w(b) for b in bones for _ in range(n)]
    faces, tags = [], []
    for i in range(len(rows) - 1):
        for k in range(n):
            a, b, c, d = i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k
            faces += [(a, b, c), (a, c, d)] if k % 2 else [(a, b, d), (b, c, d)]
            tags += [tag(i, k)] * 2
    for row, end, flip in ((0, None, True), (len(rows) - 1, tip, False)):
        m = len(verts)
        verts.append(np.mean(rows[row], 0) if end is None else np.array(end, float))
        w.append(as_w(bones[row]))
        for k in range(n):
            a, b = row * n + k, row * n + (k + 1) % n
            faces.append((b, a, m) if flip else (a, b, m))
            tags.append(tag(min(row, len(rows) - 2), k))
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
