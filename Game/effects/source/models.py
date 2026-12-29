"""Builds every 3D shape the effects use and writes Effekseer .efkmodel files. Run: python3 models.py
The ghost train is our own design: an old express steam engine with a tender and coaches.
Its cel shading is baked into the vertex colors. Outlines are a second, slightly fatter shell."""

import os, struct
import numpy as np

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "models")
os.makedirs(OUT, exist_ok=True)


def hx(h):
    h = h.lstrip("#")
    return np.array([int(h[i : i + 2], 16) for i in range(0, len(h), 2)] + ([255] if len(h) == 6 else []), float)


def unit(v):
    v = np.asarray(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def write(name, pos, nor, uv, col, tri):
    pos, nor, uv, col, tri = (
        np.asarray(pos, "<f4"),
        unit(nor).astype("<f4"),
        np.asarray(uv, "<f4"),
        np.clip(col, 0, 255).astype("u1"),
        np.asarray(tri)[:, ::-1].astype("<i4"),
    )
    up = np.where(np.abs(nor[:, 1:2]) > 0.9, [[1.0, 0, 0]], [[0.0, 1, 0]])
    tan = unit(np.cross(up, nor))
    bi = np.cross(nor, tan)
    dt = np.dtype([("p", "<f4", 3), ("n", "<f4", 3), ("b", "<f4", 3), ("t", "<f4", 3), ("u", "<f4", 2), ("c", "u1", 4)])
    v = np.zeros(len(pos), dt)
    v["p"], v["n"], v["b"], v["t"], v["u"], v["c"] = pos, nor, bi, tan, uv, col
    open(os.path.join(OUT, name + ".efkmodel"), "wb").write(
        struct.pack("<iii", 1, 1, len(v)) + v.tobytes() + struct.pack("<i", len(tri)) + tri.tobytes()
    )
    return len(tri)


class Mesh:
    def __init__(s):
        s.P, s.N, s.U, s.M, s.T, s.k = [], [], [], [], [], 0

    def add(s, p, n, tri, mat, uv=None):
        p = np.asarray(p, float)
        s.P.append(p)
        s.N.append(np.asarray(n, float))
        s.U.append(np.zeros((len(p), 2)) if uv is None else np.asarray(uv, float))
        s.M += [mat] * len(p)
        s.T.append(np.asarray(tri) + s.k)
        s.k += len(p)

    def quad(s, a, b, c, d, mat, uv=((0, 1), (1, 1), (1, 0), (0, 0))):
        p = np.array([a, b, c, d], float)
        n = np.cross(p[1] - p[0], p[2] - p[0])
        s.add(p, [n] * 4, [(0, 1, 2), (0, 2, 3)], mat, uv)

    def box(s, c, e, mat, taper=1.0, taperz=None):
        x, y, z = np.array(e) / 2.0
        tz = taper if taperz is None else taperz
        c = np.array(c, float)
        v = [
            np.array(q) + c
            for q in (
                (-x, -y, z),
                (x, -y, z),
                (x * taper, y, z * tz),
                (-x * taper, y, z * tz),
                (-x, -y, -z),
                (x, -y, -z),
                (x * taper, y, -z * tz),
                (-x * taper, y, -z * tz),
            )
        ]
        for f in ((0, 1, 2, 3), (5, 4, 7, 6), (1, 5, 6, 2), (4, 0, 3, 7), (3, 2, 6, 7), (4, 5, 1, 0)):
            s.quad(*(v[i] for i in f), mat)

    def lathe(s, base, axis, prof, mat, seg=20, a0=0, a1=2 * np.pi):
        "prof: [(distance along axis, radius), ...] smooth around, hard between rings."
        axis = unit(axis)
        u = unit(np.cross(axis, (0, 1, 0) if abs(axis[1]) < 0.9 else (1, 0, 0)))
        w = np.cross(axis, u)
        t = np.linspace(a0, a1, seg + 1)
        rim = np.cos(t)[:, None] * u + np.sin(t)[:, None] * w
        base = np.array(base, float)
        for (d0, r0), (d1, r1) in zip(prof, prof[1:]):
            p = np.vstack([base + axis * d0 + rim * r0, base + axis * d1 + rim * r1])
            n = unit(rim * (d1 - d0) - axis * (r1 - r0))
            n = np.vstack([n, n])
            m = seg + 1
            tri = [q for i in range(seg) for q in ((i, i + 1, m + i + 1), (i, m + i + 1, m + i))]
            s.add(p, n, tri, mat)

    def merged(s):
        return np.vstack(s.P), unit(np.vstack(s.N)), np.vstack(s.U), np.array(s.M), np.vstack(s.T)


SUN = unit([0.35, 0.85, 0.45])


def save(name, mesh, pal, line=None, thick=0.05, fade=None):
    P, N, U, M, T = mesh.merged()
    l = N @ SUN
    col = np.zeros((len(P), 4))
    for m, (dark, mid, light) in pal.items():
        k = M == m
        if not k.any():
            continue
        c = np.where((l > 0.52)[:, None], hx(light), np.where((l > -0.05)[:, None], hx(mid), hx(dark)))
        col[k] = c[k]
    if fade:
        lo, hi, amin = fade
        col[:, 3] *= amin + (1 - amin) * np.clip((P[:, 1] - lo) / (hi - lo), 0, 1)
    n = write(name, P, N, U, col, T)
    if line:
        q, inv = np.unique(np.round(P, 3), axis=0, return_inverse=True)
        inv = inv.ravel()
        s = np.zeros_like(q)
        fn = unit(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]))
        for f, nn in zip(inv[T], fn):
            for i in f:
                s[i] += nn
        write(name + "_line", q + unit(s) * thick, -unit(s), np.zeros((len(q), 2)), np.tile(hx(line), (len(q), 1)), inv[T][:, ::-1])
    return n


def wheel(m, c, r, w, mat, rim="rim"):
    "The iron wheel used across the game: a smooth rim round a disc with five openings, never open spokes."
    c = np.array(c, float)
    ax = np.array([0, 0, 1.0])
    m.lathe(c - ax * w / 2, ax, [(0, r * 0.8), (0, r), (w, r), (w, r * 0.8), (0, r * 0.8)], rim, 28)
    m.lathe(c - ax * w * 0.6, ax, [(0, 0), (0, r * 0.2), (w * 1.2, r * 0.2), (w * 1.2, 0)], mat, 10)

    def slab(a0, a1, r0, r1):
        for z, o in ((w * 0.3, 1), (-w * 0.3, -1)):
            q = [c + ax * z + np.array([np.cos(a), np.sin(a), 0]) * r * k for a, k in ((a0, r0), (a0, r1), (a1, r1), (a1, r0))]
            m.quad(*(q[::-1] if o > 0 else q), mat)

    for i in range(5):
        t = np.pi / 2 + i * 2 * np.pi / 5
        gap, step = np.radians(20), 2 * np.pi / 5
        slab(t + gap, t + step / 2, 0.15, 0.82)
        slab(t + step / 2, t + step - gap, 0.15, 0.82)
        for a in (t - gap, t):
            slab(a, a + gap, 0.15, 0.36)
            slab(a, a + gap, 0.66, 0.82)


def engine():
    m = Mesh()
    X = (1, 0, 0)
    Y = (0, 1, 0)
    by = 2.55
    m.lathe(
        (-2.2, by, 0), X, [(0, 0.98), (4.9, 0.9), (4.9, 0.98), (6.6, 0.98), (6.62, 0.9), (6.78, 0.62), (6.86, 0)], "body", 28
    )  # boiler and smokebox with a domed door
    for x in (-1.6, -0.2, 1.2, 2.55):
        m.lathe((x, by, 0), X, [(0, 0.9), (0, 1.04), (0.13, 1.04), (0.13, 0.9)], "trim", 28)  # bands
    m.lathe((4.55, by, 0), X, [(0, 0.5), (0, 0.56), (0.1, 0.56), (0.1, 0.5)], "trim", 20)
    m.box((4.66, by, 0), (0.1, 0.1, 1.0), "trim")
    m.box((4.68, by, 0), (0.1, 1.0, 0.1), "trim")  # door wheel, the sacred wheel
    m.lathe(
        (3.4, by + 0.85, 0), Y, [(0, 0.42), (0.35, 0.3), (1.0, 0.34), (1.05, 0.5), (1.28, 0.52), (1.28, 0.34), (1.0, 0.3)], "trim", 18
    )  # tall flared chimney
    for i in range(6):
        t = i / 6 * 2 * np.pi
        m.box((3.4 + np.cos(t) * 0.44, by + 2.22, np.sin(t) * 0.44), (0.12, 0.3, 0.12), "trim", 0.3)  # crown on the chimney
    m.lathe((0.7, by + 0.8, 0), Y, [(0, 0.5), (0.3, 0.44), (0.55, 0.3), (0.68, 0)], "trim", 16)
    m.lathe((-0.9, by + 0.85, 0), Y, [(0, 0.3), (0.32, 0.3), (0.36, 0.2), (0.52, 0)], "trim", 12)
    m.box((-1.5, by - 0.35, 0), (2.5, 2.2, 2.0), "body", 0.96, 0.72)  # square firebox
    m.box((-3.45, 2.75, 0), (1.9, 2.3, 2.75), "body")
    m.lathe((-4.65, 3.25, 0), X, [(0, 0), (0, 1.5), (2.6, 1.5), (2.6, 0)], "roof", 14, np.pi, 2 * np.pi)  # cab, arched roof
    for s in (-1, 1):
        q = [(-4.1, 2.85, s * 1.39), (-2.85, 2.85, s * 1.39), (-2.85, 3.6, s * 1.39), (-4.1, 3.6, s * 1.39)]
        m.quad(*(q if s > 0 else q[::-1]), "glow")
        m.box((0.9, 1.62, s * 1.22), (7.0, 0.12, 0.5), "trim")
        m.box((3.9, 1.0, s * 1.12), (1.4, 0.72, 0.55), "body")  # running board, cylinder
        for x in (-2.3, -0.35, 1.6):
            m.lathe((x, 1.0, s * 0.93 - 0.18), (0, 0, 1), [(0, 1.02), (0, 1.16), (0.5, 1.16), (0.5, 1.02)], "trim", 14, np.pi, 2 * np.pi)  # splashers
        m.box((-0.1, 0.92, s * 1.2), (4.2, 0.16, 0.1), "trim")
        m.box((2.7, 1.0, s * 1.24), (2.2, 0.1, 0.1), "trim")  # rods
        for x in (3.35, 4.45):
            wheel(m, (x, 0.5, s * 0.78), 0.48, 0.16, "trim")
        m.lathe((4.95, 1.25, s * 0.85), X, [(0, 0.12), (0.35, 0.12), (0.35, 0.28), (0.45, 0.28), (0.45, 0)], "trim", 12)
    m.box((4.85, 1.25, 0), (0.25, 0.5, 2.7), "accent")
    m.box((0.6, 1.1, 0), (8.0, 0.4, 1.1), "under")
    for i in range(7):
        z = (i - 3) * 0.36
        m.quad(
            (5.0, 1.0, z - 0.1),
            (5.0, 1.0, z + 0.1),
            (5.75 - abs(z) * 0.55, 0.18, z * 1.05 + 0.1),
            (5.75 - abs(z) * 0.55, 0.18, z * 1.05 - 0.1),
            "accent",
        )
        m.quad(
            (5.0, 1.0, z + 0.1),
            (5.0, 1.0, z - 0.1),
            (5.75 - abs(z) * 0.55, 0.18, z * 1.05 - 0.1),
            (5.75 - abs(z) * 0.55, 0.18, z * 1.05 + 0.1),
            "under",
        )
    m.lathe((4.6, 3.75, 0), X, [(-0.3, 0), (-0.3, 0.3), (0.2, 0.38), (0.26, 0.3)], "trim", 16)
    m.box((4.4, 3.5, 0), (0.3, 0.3, 0.3), "trim")
    m.lathe((4.84, 3.75, 0), X, [(0, 0.3), (0.03, 0)], "glow", 16)  # great lamp
    return m


def axle(r=1.0):
    m = Mesh()
    for s in (-1, 1):
        wheel(m, (0, 0, s * 0.8), r, 0.18, "trim")
    m.lathe((0, 0, -0.8), (0, 0, 1), [(0, 0.1), (1.6, 0.1)], "under", 8)
    return m


def tender():
    m = Mesh()
    m.box((0, 2.05, 0), (5.4, 1.7, 2.6), "body")
    m.box((0, 2.98, 0), (5.5, 0.16, 2.8), "trim")
    m.box((0.4, 3.15, 0), (4.2, 0.7, 2.0), "roof", 0.6)
    m.box((0, 1.12, 0), (5.6, 0.25, 2.4), "under")
    for s in (-1, 1):
        for x in (-1.8, 0, 1.8):
            wheel(m, (x, 0.55, s * 0.8), 0.55, 0.16, "trim")
        m.box((0, 2.05, s * 1.31), (4.6, 0.1, 0.06), "trim")
        m.box((0, 2.6, s * 1.31), (4.6, 0.08, 0.06), "trim")
    return m


def coach(panels=None):
    m = panels or Mesh()
    if panels is None:
        m.box((0, 1.75, 0), (10.6, 1.3, 2.75), "body")
        m.box((0, 2.95, 0), (10.6, 1.1, 2.7), "accent")
        m.box((0, 1.0, 0), (10.8, 0.25, 2.4), "under")
        m.box((0, 2.4, 0), (10.75, 0.12, 2.86), "trim")
        m.box((0, 3.5, 0), (10.8, 0.14, 2.95), "trim")
        m.lathe((-5.5, 3.45, 0), (1, 0, 0), [(0, 0), (0, 1.5), (11, 1.5), (11, 0)], "roof", 12, np.pi, 2 * np.pi)
        m.box((0, 4.85, 0), (8.6, 0.4, 1.0), "roof", 0.97, 0.7)
        for s in (-1, 1):
            for b in (-3.7, 3.7):
                for x in (-0.85, 0.85):
                    wheel(m, (b + x, 0.5, s * 0.8), 0.5, 0.16, "trim")
                m.box((b, 0.75, s * 0.95), (2.6, 0.3, 0.12), "under")
            for i in range(6):
                x = -4.4 + i * 1.76
                q = [(x - 0.55, 2.55, s * 1.37), (x + 0.55, 2.55, s * 1.37), (x + 0.55, 3.3, s * 1.37), (x - 0.55, 3.3, s * 1.37)]
                m.quad(*(q if s > 0 else q[::-1]), "glow")
    return m


def ticket_sides(L, n, y0, y1, z):
    m = Mesh()
    w = L / n
    for s in (-1, 1):
        for i in range(n):
            x = -L / 2 + w * (i + 0.5)
            a = 0.47 * w
            q = [(x - a, y0, s * z), (x + a, y0, s * z), (x + a, y1, s * z), (x - a, y1, s * z)]
            m.quad(*(q if s > 0 else q[::-1]), "w", ((0, 1), (1, 1), (1, 0), (0, 0)))
    return m


def split(m, mat):
    "Take one material out into a mesh of its own, so it can glow."
    a, b = Mesh(), Mesh()
    off = 0
    for p, n, u, t in zip(m.P, m.N, m.U, m.T):
        k = m.M[off]
        (b if k == mat else a).add(p, n, t - off, k, u)
        off += len(p)
    return a, b


PAL = {  # material: (shadow, middle, light)
    "ghost": dict(
        body=("#0e3b52", "#1c7488", "#4fc4bf"),
        roof=("#0c3348", "#17606f", "#2f9ba0"),
        trim=("#1f7f8c", "#7feadb", "#f2fffb"),
        accent=("#155a70", "#38aeb2", "#b9fbee"),
        under=("#0a2638", "#0f3c50", "#1c6474"),
        rim=("#1f7f8c", "#7feadb", "#f2fffb"),
        glow=("#fff3b0", "#fff3b0", "#fff3b0"),
    ),
    "bone": dict(
        body=("#120a1e", "#251538", "#4c2f74"),
        roof=("#170d26", "#34204f", "#6b469c"),
        trim=("#6a5a7c", "#cfc2dc", "#fffaff"),
        accent=("#4a1030", "#a01f4a", "#ff5a78"),
        under=("#0b0713", "#150d20", "#251738"),
        rim=("#6a5a7c", "#cfc2dc", "#fffaff"),
        glow=("#ff4fd0", "#ff4fd0", "#ff4fd0"),
    ),
    "paper": dict(
        body=("#9a5a1c", "#e3a52c", "#ffd95e"),
        roof=("#8e2018", "#c23a24", "#e2573c"),
        trim=("#6e1a16", "#a92c1e", "#e0553a"),
        accent=("#8e2018", "#c23a24", "#f0694a"),
        under=("#4a2418", "#7a4420", "#b0702c"),
        rim=("#6e1a16", "#a92c1e", "#e0553a"),
        glow=("#fffbe0", "#fffbe0", "#fffbe0"),
    ),
}


def sheet(nx, nz, sx, sz, fn=lambda x, z: 0):
    m = Mesh()
    xs, zs = np.linspace(-0.5, 0.5, nx + 1), np.linspace(-0.5, 0.5, nz + 1)
    p = [(x * sx, fn(x, z), z * sz) for z in zs for x in xs]
    uv = [(x + 0.5, z + 0.5) for z in zs for x in xs]
    tri = [q for j in range(nz) for i in range(nx) for a in [j * (nx + 1) + i] for q in ((a, a + nx + 1, a + 1), (a + 1, a + nx + 1, a + nx + 2))]
    m.add(p, [(0, 1, 0)] * len(p), tri, "w", uv)
    return m


def tube(prof, seg=40, turns=1.0, vflip=False, twist=0.0):
    "Open surface around +Y. prof: [(height, radius), ...]. u goes around, v goes up."
    m = Mesh()
    t = np.linspace(0, 1, seg + 1)
    k = len(prof)
    p, n, uv = [], [], []
    for j, (h, r) in enumerate(prof):
        for a in t:
            th = a * 2 * np.pi * turns + twist * j / (k - 1)
            p.append((np.cos(th) * r, h, np.sin(th) * r))
            n.append((np.cos(th), 0.001, np.sin(th)))
            uv.append((a, 1 - j / (k - 1)))
    m.add(
        p,
        n,
        [
            q
            for j in range(k - 1)
            for i in range(seg)
            for a in [j * (seg + 1) + i]
            for q in ((a, a + seg + 1, a + 1), (a + 1, a + seg + 1, a + seg + 2))
        ],
        "w",
        uv,
    )
    return m


WHITE = {"w": ("#ffffff",) * 3}


def plain(name, m, alpha=None):
    P, N, U, M, T = m.merged()
    c = np.full((len(P), 4), 255.0)
    if alpha is not None:
        c[:, 3] = 255 * np.clip(alpha(P, U), 0, 1)
    return write(name, P, N, U, c, T)


def rock(seed, stretch=(1, 1, 1), rough=0.28):
    r = np.random.default_rng(seed)
    g = (1 + 5**0.5) / 2
    v = [
        (-1, g, 0),
        (1, g, 0),
        (-1, -g, 0),
        (1, -g, 0),
        (0, -1, g),
        (0, 1, g),
        (0, -1, -g),
        (0, 1, -g),
        (g, 0, -1),
        (g, 0, 1),
        (-g, 0, -1),
        (-g, 0, 1),
    ]
    v = unit(v) * r.uniform(1 - rough, 1 + rough, (12, 1)) * np.array(stretch)
    f = [
        (0, 11, 5),
        (0, 5, 1),
        (0, 1, 7),
        (0, 7, 10),
        (0, 10, 11),
        (1, 5, 9),
        (5, 11, 4),
        (11, 10, 2),
        (10, 7, 6),
        (7, 1, 8),
        (3, 9, 4),
        (3, 4, 2),
        (3, 2, 6),
        (3, 6, 8),
        (3, 8, 9),
        (4, 9, 5),
        (2, 4, 11),
        (6, 2, 10),
        (8, 6, 7),
        (9, 8, 1),
    ]
    m = Mesh()
    for a, b, c in f:
        n = np.cross(v[b] - v[a], v[c] - v[a])
        m.add([v[a], v[b], v[c]], [n] * 3, [(0, 1, 2)], "b", [(0, 1), (1, 1), (0.5, 0)])
    return m


def crystal(seed):
    m = Mesh()
    r = np.random.default_rng(seed)
    for i in range(7):
        t = i / 7 * 6.28 + r.uniform(-0.3, 0.3)
        tilt = 0 if i == 0 else r.uniform(0.3, 0.75)
        L = 1.5 if i == 0 else r.uniform(0.7, 1.15)
        w = 0.2 if i == 0 else r.uniform(0.1, 0.17)
        ax = unit([np.cos(t) * tilt, 1, np.sin(t) * tilt])
        m2 = Mesh()
        m2.lathe((0, -0.15, 0), ax, [(0, w * 0.8), (L * 0.7, w), (L, 0)], "b", 6)
        for p, n, tr in zip(m2.P, m2.N, m2.T):
            for a, b, c in tr:
                q = p[[a, b, c]] if tr.min() == 0 else p[np.array([a, b, c]) - tr.min()]
                m.add(q, [np.cross(q[1] - q[0], q[2] - q[0])] * 3, [(0, 1, 2)], "b")
    return m


def arch():
    "A tunnel mouth of stone blocks that faces +X. Our own shape, with a wheel keystone."
    m = Mesh()
    n = 13
    for i in range(n):
        t = np.pi * (i + 0.5) / n
        r = 2.9 + (0.28 if i % 2 else 0)
        c, s = np.cos(t), np.sin(t)
        w = np.pi / n * 0.47
        q = [(np.cos(t - w), np.sin(t - w)), (np.cos(t + w), np.sin(t + w))]
        a, b = 2.35, r + 0.35
        v = lambda x, R, k: (x, 2.2 + q[k][1] * R, q[k][0] * R)
        f = [v(0.5, a, 0), v(0.5, b, 0), v(0.5, b, 1), v(0.5, a, 1)]
        g = [(-0.5,) + p[1:] for p in f]
        m.quad(*f[::-1], "s")
        m.quad(*g, "s")
        m.quad(f[1], g[1], g[2], f[2], "s")
        m.quad(f[0], f[3], g[3], g[0], "s")
        m.quad(f[0], g[0], g[1], f[1], "s")
        m.quad(f[2], g[2], g[3], f[3], "s")
    for s in (-1, 1):
        for k in range(3):
            m.box((0, 0.36 + k * 0.74, s * (2.8 + 0.1 * (k % 2))), (1.0, 0.7, 1.0 + 0.16 * (k % 2)), "s")
    wheel(m, (0, 0, 0), 0.8, 0.2, "g", "g")
    return m


if __name__ == "__main__":
    tot = {}
    for k, pal in PAL.items():
        line = {"ghost": "#062433", "bone": "#1a1220", "paper": "#3a1410"}[k]
        fade = {"ghost": (0.0, 2.4, 0.35)}.get(k)
        for nm, fn in (("engine", engine), ("axle", axle), ("tender", tender), ("coach", coach)):
            a, g = split(fn(), "glow")
            tot[k + nm] = save("%s_%s" % (nm, k), a, pal, line, 0.055, fade)
            if g.P:
                save("%s_%s_lamp" % (nm, k), g, pal)
    plain("coach_tickets", ticket_sides(10.2, 6, 1.2, 4.2, 1.45))
    plain("tender_tickets", ticket_sides(5.0, 3, 1.25, 3.0, 1.35))
    plain("sheet", sheet(24, 24, 1, 1))
    plain(
        "sheet_wavy",
        sheet(40, 24, 1, 1, lambda x, z: 0.06 * np.sin(x * 15 + z * 6) * (1 - (2 * z) ** 2)),
        lambda P, U: np.minimum(np.clip(np.minimum(U[:, 0], 1 - U[:, 0]) / 0.22, 0, 1), np.clip(np.minimum(U[:, 1], 1 - U[:, 1]) / 0.2, 0, 1)),
    )
    ends = lambda lo, hi: (lambda P, U: np.clip(U[:, 1] / hi, 0, 1) * np.clip((1 - U[:, 1]) / lo, 0, 1))
    plain("pillar", tube([(h, 1) for h in np.linspace(0, 1, 9)]), ends(0.08, 0.7))
    plain("cone_up", tube([(h, 0.45 + 0.9 * h**1.4) for h in np.linspace(0, 1, 11)]), ends(0.1, 0.6))
    plain("twister", tube([(h, 0.35 + 0.75 * h**1.3) for h in np.linspace(0, 1, 17)], 40, 1, twist=3.2), ends(0.1, 0.3))
    plain("dome", tube([(np.sin(t), np.cos(t)) for t in np.linspace(0, np.pi / 2 - 0.02, 13)], 44), ends(0.05, 0.2))
    plain("shock", tube([(0, 1), (0.06, 1.02), (0.2, 0.98), (0.42, 0.86), (0.62, 0.7)], 48), ends(0.05, 0.55))
    plain("tunnel", tube([(h, 1) for h in np.linspace(0, 1, 9)], 32), ends(0.12, 0.3))
    sw = Mesh()
    n = 32
    for k in range(2):
        t = np.linspace(-2.1, 0, n + 1)
        p = [(np.cos(a) * r, h, np.sin(a) * r) for a in t for r, h in ((1.0, 0), (0.42, 0.1))]
        uv = [(i / n, j) for i in range(n + 1) for j in (0, 1)]
    sw.add(p, [(0, 1, 0)] * len(p), [q for i in range(n) for q in ((2 * i, 2 * i + 1, 2 * i + 2), (2 * i + 1, 2 * i + 3, 2 * i + 2))], "w", uv)
    plain("slash", sw)
    save("coal", rock(5), {"b": ("#0f0c14", "#2b2333", "#6d6078")}, "#1a1220", 0.06)
    save("rock", rock(9, (1, 0.8, 1.1)), {"b": ("#3b2f36", "#6b5753", "#b5937f")}, "#1a1220", 0.06)
    save("meteor", rock(12, (1.25, 1, 1)), {"b": ("#5a1230", "#e0531c", "#ffc24a")}, "#1a1220", 0.06)
    for s in (1, 2):
        save("crystal%d" % s, crystal(s), {"b": ("#3558b8", "#7fc0f5", "#f0fcff")}, "#15204a", 0.03)
    save("arch_ghost", arch(), {"s": ("#0e3b52", "#1f7084", "#5cc8c4"), "g": ("#7feadb", "#b9fbee", "#ffffff")}, "#062433", 0.06)
    print(tot)
