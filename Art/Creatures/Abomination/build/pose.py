"""Pose the model with its own skeleton. A pose is {bone: (x, y, z) turn in degrees, added to its parent's turn} plus an optional 'move'."""
import json
import os

import numpy as np
from kit import Part
from wraith import JOINTS

ORDER = []


def _add(b):
    p = JOINTS[b][2]
    if p and p not in ORDER:
        _add(p)
    if b not in ORDER:
        ORDER.append(b)


for _b in JOINTS:
    _add(_b)


def rot(v):
    v = np.radians(np.array(v, float))
    t = np.linalg.norm(v)
    if t < 1e-9:
        return np.eye(3)
    k = v / t
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K


def solve(pose):
    G, H = {}, {}
    for b in ORDER:
        h, p = np.array(JOINTS[b][0], float), JOINTS[b][2]
        G[b] = (G[p] if p else np.eye(3)) @ rot(pose.get(b, (0, 0, 0)))
        H[b] = H[p] + G[p] @ (h - np.array(JOINTS[p][0], float)) if p else h + np.array(pose.get('move', (0, 0, 0)), float)
    return G, H


def matrices(parts, G, H):
    """One 3x3 matrix and offset per vertex, for each part."""
    names = list(JOINTS)
    g = np.array([G[b] for b in names])
    o = np.array([H[b] - G[b] @ np.array(JOINTS[b][0], float) for b in names])
    out = []
    for p in parts:
        W = np.zeros((len(p.v), len(names)))
        for i, w in enumerate(p.w):
            s = sum(w.values())
            for b, k in w.items():
                W[i, names.index(b)] = k / s
        out.append((np.einsum('vb,bij->vij', W, g), W @ o))
    return out


def apply(parts, pose):
    if not pose:
        return parts
    return [Part(p.name, np.einsum('vij,vj->vi', M, p.v) + o, p.f, p.tag, p.w) for p, (M, o) in zip(parts, matrices(parts, *solve(pose)))]


def load():
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'poses.json')
    P = json.load(open(f)) if os.path.exists(f) else {}
    return {k: P.get(k, {}) for k in ('hover', 'glide', 'above')}


# Which pose each of the sheet's views is drawn in
VIEW_POSE = dict(front='hover', back='hover', side='glide', top='above', bottom='above')
