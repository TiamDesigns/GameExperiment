"""Pose the strider with its own skeleton, to compare it with the sheet's views that are drawn in another pose."""
import json
import os

import numpy as np
from kit import Part, unit
from strider import JOINTS


def turn(a, b):
    a, b = unit(np.array(a, float)), unit(np.array(b, float))
    v, c = np.cross(a, b), a.dot(b)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K / (1 + c)


def spin(axis, deg):
    k = unit(np.array(axis, float)); t = np.radians(deg)
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K


def solve(aim, roll=None):
    """aim: {bone: world direction it should point}, roll: {bone: extra degrees about that direction}. Others follow their parent."""
    G, H = {}, {}
    roll = roll or {}
    for b in JOINTS:
        order = [b]
        while JOINTS[order[-1]][2]:
            order.append(JOINTS[order[-1]][2])
        for x in reversed(order):
            if x in G:
                continue
            h, t, p = np.array(JOINTS[x][0], float), np.array(JOINTS[x][1], float), JOINTS[x][2]
            R = G[p] if p else np.eye(3)
            H[x] = H[p] + G[p] @ (h - np.array(JOINTS[p][0], float)) if p else h
            if x in aim:
                R = turn(R @ (t - h), aim[x]) @ R
                R = spin(aim[x], roll.get(x, 0)) @ R
            G[x] = R
    return G, H


def apply(parts, G, H):
    out = []
    for p in parts:
        v = np.zeros_like(p.v)
        for i, (x, w) in enumerate(zip(p.v, p.w)):
            for b, k in w.items():
                v[i] += k / sum(w.values()) * (H[b] + G[b] @ (x - np.array(JOINTS[b][0], float)))
        out.append(Part(p.name, v, p.f, p.tag, p.w))
    return out


m = np.array([-1, 1, 1])
# The sheet's overhead drawing: all four legs sprawled, arms reaching forward. Angles found by fit_pose.py.
_f = os.path.join(os.path.dirname(__file__), 'pose_above.json')
ABOVE = json.load(open(_f)) if os.path.exists(_f) else None


def aims(**k):
    out = {}
    for b, v in k.items():
        out[b + '.L'], out[b + '.R'] = np.array(v, float), np.array(v, float) * m
    return out


# Spider stance: knees high and out, all four feet down, claws ready. Reads best from the game camera.
STALK = dict(aim=aims(front_thigh=(.62, -.62, .30), front_shin=(.30, -.34, -1), front_foot=(.30, -.42, -.85), front_toes=(.62, -.70, -.12), front_spur=(-.1, .3, -.9),
                      rear_thigh=(.66, .62, .30), rear_shin=(.32, .36, -1), rear_foot=(.34, .36, -.85), rear_toes=(.72, .62, -.12), rear_spur=(-.2, -.3, -.9),
                      upper_arm=(.55, -.55, -.62), forearm=(.05, -.85, -.35), hand=(-.05, -.75, -.55)), roll={})
# A claw swipe, to check that shoulder, elbow and neck bend without tearing
SWIPE = dict(aim={**STALK['aim'], 'spine': (.1, -.6, 1), 'neck': (0, -1, .25), 'head': (0, -.75, .8), 'upper_arm.L': (.7, -.5, .55), 'forearm.L': (.15, -.7, .8), 'hand.L': (0, -.8, .5), 'upper_arm.R': (-.6, .2, -.8), 'forearm.R': (-.2, -.7, -.7)}, roll={})
