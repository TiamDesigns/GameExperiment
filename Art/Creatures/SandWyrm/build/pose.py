"""Pose the wyrm with its own bones. A pose is {bone: (turn, lift)} in degrees: turn is about the vertical, lift raises the far end.
Body bones are set in world space, so turning one does not swing the rest around. Other bones are relative to their parent."""
import json
import os

import numpy as np
from kit import Part, unit
from wyrm import CHAIN, JOINTS

BODY_BONES = {c[0] for c in CHAIN}
NAMES = list(JOINTS)
HEAD0 = np.array([JOINTS[b][0] for b in NAMES], float)
DIR0 = np.array([np.array(JOINTS[b][1], float) - np.array(JOINTS[b][0], float) for b in NAMES])
PAR = [NAMES.index(JOINTS[b][2]) if JOINTS[b][2] else -1 for b in NAMES]
FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'poses.json')


def rot(axis, deg):
    k, t = unit(axis), np.radians(deg)
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K


def solve(pose):
    """World rotation and head position of every bone. pose['root'] may hold a (dx, dy, dz) move under 'move'."""
    G, H = [None] * len(NAMES), [None] * len(NAMES)
    for i, b in enumerate(NAMES):
        turn, lift = pose.get(b, (0, 0))[:2]
        d = DIR0[i] * [1, 1, 0]
        if np.linalg.norm(d) < 1e-6:
            d = np.array([0, -1.0, 0])
        R = rot((0, 0, 1), turn) @ rot(np.cross(d, (0, 0, 1)), lift)
        p = PAR[i]
        H[i] = HEAD0[i] + np.array(pose.get('move', (0, 0, 0))) if p < 0 else H[p] + G[p] @ (HEAD0[i] - HEAD0[p])
        G[i] = R if p < 0 or b in BODY_BONES else G[p] @ R
    return np.array(G), np.array(H)


def weights(parts):
    W = np.zeros((sum(len(p.v) for p in parts), len(NAMES)))
    o = 0
    for p in parts:
        for i, w in enumerate(p.w):
            t = sum(w.values())
            for b, k in w.items():
                W[o + i, NAMES.index(b)] = k / t
        o += len(p.v)
    return W


def move(v, W, pose):
    G, H = solve(pose)
    A = np.einsum('vb,bij->vij', W, G)
    t = W @ (H - np.einsum('bij,bj->bi', G, HEAD0))
    return np.einsum('vij,vj->vi', A, v) + t


def apply(parts, pose):
    v = move(np.concatenate([p.v for p in parts]), weights(parts), pose)
    out, o = [], 0
    for p in parts:
        out.append(Part(p.name, v[o:o + len(p.v)], p.f, p.tag, p.w))
        o += len(p.v)
    return out


def load():
    return json.load(open(FILE)) if os.path.exists(FILE) else {}
