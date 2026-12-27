"""Small mesh kit for the sand-wyrm. Every part is a closed low-poly piece with a colour tag per face and bone weights per vertex.

Units while building are "u": one pixel of the reference sheet scaled to 2000 px wide.
Axes: +X is the wyrm's left, -Y is forward, +Z is up, z = 0 is the ground.
"""
import math

import numpy as np
from scipy.spatial import ConvexHull

V = lambda *a: np.array(a, float)


def unit(v):
    v = np.asarray(v, float)
    n = np.linalg.norm(v)
    return v / n if n > 1e-9 else v


class Part:
    def __init__(self, name, verts, faces, tags, weights):
        self.name = name
        self.v = np.array(verts, float)
        self.f = [tuple(int(i) for i in f) for f in faces]
        self.tag = list(tags)
        self.w = [dict(w) if isinstance(w, dict) else {w: 1.0} for w in weights]


def loft(name, rows, tags, weights, tip=None, tip_w=None):
    """Join equal-length closed rings with quads. `tags` is a function of (ring, column). Ends are closed with a fan."""
    n = len(rows[0])
    v = [p for r in rows for p in r]
    w = [weights[i] for i in range(len(rows)) for _ in range(n)]
    f, t = [], []
    for i in range(len(rows) - 1):
        for k in range(n):
            q = (k + 1) % n
            f.append((i * n + k, i * n + q, i * n + n + q, i * n + n + k))
            t.append(tags(i, k))
    for i, p, flip in ((0, np.mean(rows[0], 0), True), (len(rows) - 1, np.mean(rows[-1], 0) if tip is None else np.array(tip, float), False)):
        v.append(p)
        w.append(weights[i] if (flip or tip_w is None) else tip_w)
        for k in range(n):
            a, b = i * n + k, i * n + (k + 1) % n
            f.append((b, a, len(v) - 1) if flip else (a, b, len(v) - 1))
            t.append(tags(min(i, len(rows) - 2), k))
    return Part(name, v, f, t, w)


def tube(name, rings, side, tag, n=6, tip=None, tip_w=None, spin=0.5):
    """A ring is (centre, half width along `side`, half depth, weights)."""
    C = [np.array(r[0], float) for r in rings] + ([np.array(tip, float)] if tip is not None else [])
    rows = []
    for i, r in enumerate(rings):
        a = unit(C[i] - C[i - 1]) if i else V(0, 0, 0)
        b = unit(C[i + 1] - C[i]) if i + 1 < len(C) else V(0, 0, 0)
        t = unit(a + b)
        s = unit(np.array(side, float) - t * np.dot(side, t))
        d = np.cross(t, s)
        rows.append([C[i] + s * math.cos(2 * math.pi * (k + spin) / n) * r[1] + d * math.sin(2 * math.pi * (k + spin) / n) * r[2] for k in range(n)])
    return loft(name, rows, tag if callable(tag) else (lambda i, k: tag), [r[3] for r in rings], tip, tip_w)


def hull(name, pts, tag, w):
    """Closed convex hull of the given points."""
    P = np.array(pts, float)
    h = ConvexHull(P)
    use = sorted(set(h.simplices.ravel()))
    m = {a: i for i, a in enumerate(use)}
    c = P[use].mean(0)
    f = []
    for s in h.simplices:
        a, b, d = P[s]
        f.append(tuple(m[i] for i in (s if np.dot(np.cross(b - a, d - a), a - c) > 0 else s[::-1])))
    return Part(name, P[use], f, [tag] * len(f), [w] * len(use))


def spike(name, base, tip, width, thick, nrm, tag, w, mid=None, n=4):
    """A bent spike. `base` is its root, `mid` an optional bend; it is `width` across and `thick` deep along `nrm`, as half sizes."""
    base, tip = np.array(base, float), np.array(tip, float)
    pts = [base] + ([np.array(mid, float)] if mid is not None else []) + [tip]
    side = np.cross(unit(tip - base), nrm)
    rings = [(p, width * k, thick * k, w) for p, k in zip(pts[:-1], (1, .72))]
    return tube(name, rings, side, tag, n=n, tip=tip, spin=0)


def mirror(part, x0=0.0):
    """Mirror image across the plane x = x0, with .L and .R bones swapped."""
    r = lambda b: b[:-2] + '.R' if b.endswith('.L') else b
    v = part.v * V(-1, 1, 1) + V(2 * x0, 0, 0)
    return Part(r(part.name), v, [f[::-1] for f in part.f], part.tag, [{r(b): k for b, k in w.items()} for w in part.w])
