"""Shrink-wrap for outlines. Vertices on the model's outline in a view are pulled to the matching stretch of the sheet's outline,
in the pose and plane of that view, then turned back to the resting pose. Moves are capped, so it only polishes a shape already modelled by hand."""
import json
import sys

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

sys.path.insert(0, 'build')
from kit import Part
from pose import VIEW_POSE, load, matrices, solve
from score import S, draw, edge, is_smoke, project, ref
from wraith import build

CAP, ROUNDS = 8.0, 14
AX = dict(front=((1, 0, 0), (0, 0, 1), 1), back=((-1, 0, 0), (0, 0, 1), 1), side=((0, 1, 0), (0, 0, 1), 1), top=((0, 1, 0), (-1, 0, 0), .5), bottom=((0, 1, 0), (1, 0, 0), .5))   # image right, image up, trust
STIFF = ('skull', 'nose', 'tooth', 'fang', 'jaw', 'throat', 'gullet', 'glow', 'eye', 'rib', 'stern', 'smoke', 'fleck', 'slit', 'swirl', 'back_glow', 'belly_glow', 'claw', 'chin', 'vertebra')
HAND = ('palm', 'index', 'middle', 'ring', 'pinky', 'thumb')      # thin parts lose their shape if they are pulled far


def outline(m):
    ys, xs = np.nonzero(edge(m))
    f = ndimage.gaussian_filter(m.astype(np.float32), 2.5)      # softened, so the slope gives a steady outward direction
    gy, gx = np.gradient(f)
    n = -np.stack([gx[ys, xs], gy[ys, xs]], 1)
    return np.stack([xs, ys], 1).astype(float), n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-6)


def main():
    parts = [p for p in build(None) if not p.name.startswith(STIFF)]
    rigid = [p for p in build(None) if p.name.startswith(STIFF) and not is_smoke(p)]
    P = load()
    M = {k: matrices(parts, *solve(P[k])) for k in P}
    fixed = {k: [Part(p.name, np.einsum('vij,vj->vi', m, p.v) + o, p.f, p.tag, p.w) for p, (m, o) in zip(rigid, matrices(rigid, *solve(P[k])))] for k in P}
    base = [p.v.copy() for p in parts]
    R = {n: outline(ref(n)) for n in AX}
    for it in range(ROUNDS):
        acc, cnt = [np.zeros_like(p.v) for p in parts], [np.zeros(len(p.v)) for p in parts]
        for n, (right, up, trust) in AX.items():
            k = VIEW_POSE[n]
            q = [Part(p.name, np.einsum('vij,vj->vi', m, p.v) + o, p.f, p.tag, p.w) for p, (m, o) in zip(parts, M[k])]
            O, On = outline(draw(q + fixed[k], n))
            T, Tn = R[n]
            tree, tt = cKDTree(O), cKDTree(T)
            for pi, p in enumerate(q):
                X = np.stack(project(p.v, n), 1)
                d, _ = tree.query(X)
                for i in np.nonzero(d < 2.2 * S)[0]:
                    x = X[i]
                    nm = On[tree.query_ball_point(x, d[i] + 2.5)].mean(0)
                    nm /= np.linalg.norm(nm) + 1e-6
                    c = tt.query_ball_point(x, 14 * S)
                    if not c:
                        continue
                    c = np.array(c)
                    j = c[(np.hypot(*(T[c] - x).T) + 9 * S * (1 - Tn[c] @ nm)).argmin()]
                    mv = (T[j] - x) / S
                    acc[pi][i] += trust * (M[k][pi][0][i].T @ (np.array(right, float) * mv[0] - np.array(up, float) * mv[1]))
                    cnt[pi][i] += trust
        for p, a, c, b in zip(parts, acc, cnt, base):
            a[:p.pin] = 0
            t = p.v + .5 * a / np.maximum(c, 1)[:, None] - b
            p.v = b + t * np.minimum(1, (1.2 if p.name.startswith(HAND) else 4 if p.name.startswith(('spike', 'horn')) else CAP) / np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-6))
        # Left and right arms stay mirror images of each other
        by = {p.name: (p, b) for p, b in zip(parts, base)}
        for name, (p, b) in by.items():
            o = by.get(name[:-2] + '.R')
            if name.endswith('.L') and o and np.allclose(o[1], b * [-1, 1, 1]):
                d = (p.v - b + (o[0].v - o[1]) * [-1, 1, 1]) / 2
                p.v, o[0].v = b + d, o[1] + d * [-1, 1, 1]
    json.dump({p.name: (p.v - b).round(3).tolist() for p, b in zip(parts, base)}, open('build/snap.json', 'w'))
    d = np.concatenate([np.linalg.norm(p.v - b, axis=1) for p, b in zip(parts, base)])
    print('moved', (d > .5).sum(), 'of', len(d), 'vertices, mean', d[d > .5].mean().round(2), 'u, max', d.max().round(2))


main()
