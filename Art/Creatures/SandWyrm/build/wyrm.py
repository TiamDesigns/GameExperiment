"""Serpentine sand-wyrm: every number is read off the reference sheet, in u. See kit.py for units.

The resting shape follows the side view for length and height, and the front view for how far the body swings left and right."""
import json
import math
import os

import numpy as np
from kit import Part, V, hull, loft, mirror, spike, tube, unit

SCALE = 0.01            # 1 u = 1 cm: the horn tips are 2.4 m above the ground. The sheet gives no size, so this is a guess.

# The body, ring by ring as the sheet draws it: back (y, z), belly (y, z), sideways position x, half width as a share of half height
BODY = [
    ((-112, 201), (-128, 166), 1.5, .92), ((-94, 191), (-118, 160), 2, 1.0), ((-79, 170), (-114.5, 150), 3, 1.04), ((-75, 143), (-115.5, 139), 3, 1.0),
    ((-84, 117), (-124.5, 126), 1, 1.0), ((-94, 102), (-133, 110), -4, 1.0), ((-99, 88), (-142, 91), -8, 1.0), ((-97, 80), (-142, 67), -10, .98),
    ((-91, 73), (-130, 42), -7, .96), ((-82, 69), (-109, 27), 0, .95), ((-73, 69), (-83, 22), 6, .92), ((-62, 71), (-56, 24), 18, .92),
    ((-48, 78), (-33, 34), 36, .92), ((-26, 90), (-14, 46), 51, .92), ((0, 102), (4, 56), 58, .92), ((29, 103), (23, 59), 56, .92),
    ((56, 94), (41, 55), 50, .92), ((78, 79), (57, 43), 44, .92), ((95, 63), (77, 26), 35, .95), ((112, 52), (98, 19), 22, .95),
    ((128, 47), (124, 15), 5, 1), ((146, 46), (148, 15), -14, 1), ((163, 49), (170, 21), -32, 1), ((182, 55), (189, 30), -48, 1),
    ((201, 63), (206, 42), -61, 1), ((221, 69.5), (222, 50), -70, 1), ((240, 71), (240, 52), -74, 1), ((261, 66), (256, 49), -73, 1),
    ((277, 58), (270, 44), -68, 1), ((291, 49), (285, 37), -61, 1), ((306, 43), (302, 32), -52, 1), ((321, 41), (320, 31), -43, 1),
    ((334, 42), (336, 33), -35, 1), ((346, 45), (348, 38), -29, 1)]
TIP = V(-22, 365, 50.5)
INK = 1.1       # the measurements are to the middle of the drawn line; the outline is its outer edge
B = np.array([(b[2], *b[0]) for b in BODY], float)
L = np.array([(b[2], *b[1]) for b in BODY], float)
C = (B + L) / 2
_u = (B - L) / np.linalg.norm(B - L, axis=1, keepdims=True)
B, L = B + _u * INK, L - _u * np.where(np.arange(len(B)) < 7, 1.6, np.where(abs(np.arange(len(B)) - 14) < 4, -.2, .5))[:, None]
CHAIN = [       # bone, first ring, last ring, parent
    ('hips', 19, 17, 'root'), ('spine_1', 17, 15, 'hips'), ('spine_2', 15, 13, 'spine_1'), ('spine_3', 13, 11, 'spine_2'), ('chest', 11, 9, 'spine_3'),
    ('neck_1', 9, 7, 'chest'), ('neck_2', 7, 5, 'neck_1'), ('neck_3', 5, 3, 'neck_2'), ('neck_4', 3, 1, 'neck_3'),
    ('tail_1', 19, 21, 'hips'), ('tail_2', 21, 23, 'tail_1'), ('tail_3', 23, 25, 'tail_2'), ('tail_4', 25, 27, 'tail_3'),
    ('tail_5', 27, 29, 'tail_4'), ('tail_6', 29, 31, 'tail_5'), ('tail_7', 31, 33, 'tail_6')]
HX = 1.5        # the head's own middle, in x

# Legs: joints from root to toe base, then toe tips. The sheet shows the left legs back and the right legs forward.
LEGS = {
    'arm.L': dict(j=((28, -84, 46.5), (47.5, -59, 32.5), (47.5, -72.5, 10), (49, -84, 6)), tips=((31, -94, -1), (43, -104.5, 1), (53, -99.5, -2), (67, -87.5, -2)), p='chest'),
    'arm.R': dict(j=((-24, -94, 47), (-44, -94, 34), (-48, -117, 10), (-54, -128, 6)), tips=((-36.5, -138, -1), (-48, -149.5, -1), (-60, -147.5, -2), (-73, -135, -1)), p='chest'),
    'leg.L': dict(j=((54, 97.5, 42.5), (82, 81, 30.5), (91, 107, 23.5), (96, 101, 9), (98, 91, 6)), tips=((84, 80, -1), (94, 72.5, 2), (105, 78.5, -1), (116.5, 91, -2)), p='hips'),
    'leg.R': dict(j=((22, 80, 42), (-3, 60, 34), (-14, 80, 23), (-19, 66, 9), (-22, 57, 6)), tips=((-9, 46, -1), (-18, 38, -1), (-29, 44, -1), (-41, 54, -2)), p='hips')}
LEG_BONES = {'arm': ('upper_arm', 'forearm', 'hand'), 'leg': ('thigh', 'shin', 'ankle', 'foot')}

JOINTS = {'root': ((0, 0, 0), (0, 0, 30), None)}
for b, i, j, p in CHAIN:
    JOINTS[b] = (tuple(C[i]), tuple(C[j]), p)
JOINTS['tail_7'] = (tuple(C[31]), tuple(TIP), 'tail_6')
JOINTS['head'] = (tuple(C[1]), (HX, -196, 170), 'neck_4')
JOINTS['jaw'] = ((HX, -146, 174), (HX, -190, 157), 'head')
JOINTS['tongue_1'] = ((HX, -152, 169.5), (HX, -172, 164.5), 'jaw')
JOINTS['tongue_2'] = ((HX, -172, 164.5), (HX, -186, 160.5), 'tongue_1')
JOINTS['breath'] = (*JOINTS['chest'][:2], 'chest')     # swells the ribs. It has no children, so scaling it moves nothing else
for n, d in LEGS.items():
    k, s = n.split('.')
    prev = d['p']
    for q, b in enumerate(LEG_BONES[k]):
        JOINTS[f'{b}.{s}'] = (d['j'][q], d['j'][q + 1], prev)
        prev = f'{b}.{s}'
    e = np.array(d['j'][-1], float)
    for t, tip in enumerate(d['tips']):
        JOINTS[f'{"finger" if k == "arm" else "toe"}_{t + 1}.{s}'] = (tuple(e + (np.array(tip) - e) * .25), tip, prev)


def ring_w(i):
    w = chain_w(i)
    if 'chest' in w:
        w['breath'] = w['chest'] * .65
        w['chest'] *= .35
    return w


def chain_w(i):
    """Weights of body ring i: whole in the middle of a bone, shared half and half where two bones meet."""
    if i < 1:
        return {'head': 1.0}
    if i == 1:
        return {'head': .5, 'neck_4': .5}
    own = [b for b, a, c, _ in CHAIN if min(a, c) <= i <= max(a, c)]
    if len(own) == 1 and 1 < i < 33:        # a little of both neighbours, so tight curves stay round
        near = [b for j in (i - 1, i + 1) for b, a, c, _ in CHAIN if min(a, c) <= j <= max(a, c) and b != own[0]]
        return {own[0]: .8, **{b: .2 / len(near) for b in near}}
    return {b: 1 / len(own) for b in own}


def skin_w(s):
    """Weights at a place between two rings, so a spike's root moves exactly with the skin under it."""
    i = min(int(s), len(BODY) - 2)
    out = {}
    for j, k in ((i, 1 - s + i), (i + 1, s - i)):
        for b, x in ring_w(j).items():
            out[b] = out.get(b, 0) + x * k
    return {b: x for b, x in out.items() if x > 1e-4}


SECTION = [(0, 1), (.74, .60), (.97, -.12), (.62, -.80), (0, -1), (-.62, -.80), (-.97, -.12), (-.74, .60)]    # across, up


def frame(i):
    """Up, sideways and half height of the body at ring i."""
    up = unit(B[i] - L[i])
    t = unit(C[max(i - 1, 0)] - C[min(i + 1, len(C) - 1)])      # towards the head
    side = unit(np.cross(up, -t))
    return up, side if side[0] > 0 else -side, np.linalg.norm(B[i] - L[i]) / 2


def body():
    """Overlapping plates: each ring is doubled, the plate's raised back edge first and the next plate's sunken front edge just behind it."""
    rows, w, seam = [], [], []
    for i, b in enumerate(BODY):
        up, side, h = frame(i)
        t = np.cross(side, up)
        t = t if np.dot(t, C[max(i - 1, 0)] - C[min(i + 1, len(C) - 1)]) < 0 else -t        # towards the tail
        size = min(1, h / 18)
        def row(lift, back):
            # belly plates point towards the tail in the middle, like the V lines of the front view
            return [C[i] + side * a * (h * b[3] + lift * (1 if k in (3, 5) else .6)) + up * c * (h + lift * (1 if 3 <= k <= 5 else .4)) + t * (back + h * (.16 if k == 4 else 0))
                    for k, (a, c) in enumerate(SECTION)]
        if 0 < i < len(BODY) - 1:
            for lift, back in ((.55, -.45), (-.75, .45)):
                rows.append(row(lift * size, back * size)); w.append(ring_w(i)); seam.append(lift > 0)
        else:
            rows.append(row(0, 0)); w.append(ring_w(i)); seam.append(False)

    def tag(i, k):
        if seam[i]:
            return 'seam'
        if k in (3, 4):
            return 'belly'
        if k in (2, 5):
            return 'belly' if i < 18 else 'under'
        return 'back' if k in (0, 7) else 'side'
    return [loft('body', rows, tag, w, tip=TIP, tip_w={'tail_7': 1.0})]


FINS = [        # front of the root, back of the root, tip: (y, z) in the side view
    ((-109, 201), (-93, 192), (-81, 196)), ((-89, 189), (-79, 174), (-68, 171)), ((-77, 167), (-75, 150), (-66, 143)), ((-76, 141), (-79, 125), (-74, 118)),
    ((-84, 117), (-90, 107), (-85.5, 99)), ((-97, 97), (-98, 88), (-90.5, 85)), ((-95, 80), (-90, 74), (-82, 77)), ((-79, 69), (-68, 70), (-67, 78)),
    ((-60, 72), (-48, 78), (-48, 87)), ((-40, 83), (-26, 90), (-25, 102)), ((-16, 96), (0, 101), (3, 111)), ((11, 103), (28, 103), (35, 112)),
    ((40, 101), (55, 95), (62, 100)), ((65, 89), (77, 80), (84, 85)), ((86, 73), (95, 64), (103, 68)), ((105, 58), (115, 52), (122, 56)),
    ((125, 48), (139, 46), (142, 51)), ((147, 46), (160, 48), (161, 54)), ((168, 50), (179, 55), (179, 61)), ((187, 58), (199, 63), (200, 69)),
    ((206, 65), (220, 70), (221, 75)), ((230, 70), (240, 70), (243, 76)), ((250, 70), (260, 67), (263, 70)), ((265, 64), (275, 60), (279, 62)),
    ((281, 55), (290, 51), (294, 53)), ((294, 48), (303, 44), (307, 46)), ((309, 43), (318, 41), (322, 43)), ((328, 41.5), (334, 42), (336, 43))]


def on_back(p):
    """Nearest point of the back line to (y, z): its x, and the ring number with a fraction."""
    best = None
    for i in range(len(B) - 1):
        a, b = B[i, 1:], B[i + 1, 1:]
        t = np.clip(np.dot(np.array(p) - a, b - a) / np.dot(b - a, b - a), 0, 1)
        d = np.linalg.norm(a + (b - a) * t - p)
        if best is None or d < best[0]:
            best = (d, B[i, 0] * (1 - t) + B[i + 1, 0] * t, i + t)
    return best[1:]


def fins():
    out = []
    for n, (a, b, tip) in enumerate(FINS):
        (xa, ia), (xb, ib) = on_back(a), on_back(b)
        s = (ia + ib) / 2
        up, side, h = frame(int(round(s)))
        P, Q = V(xa, *a), V(xb, *b)
        d = Q - P
        T = V(xb + (xb - xa) * .35, *tip) + unit(V(0, *tip) - V(0, *(P * .4 + Q * .6)[1:])) * 1.5
        w = 3.6 * min(1, h / 16) + .5
        P = P + up * .8
        m = P + d * .62
        out.append(hull(f'fin_{n:02d}', [P - up * 1.0, m + side * w - up * 2, m - side * w - up * 2, Q - up * 2, T, P + d * .45 + (T - P - d * .45) * .45 + up * 3, m - up * 5],
                        'fin', skin_w(s)))
        F = out[-1]
        t = np.clip((F.v - P) @ d / (d @ d), 0, 1)
        F.w = [skin_w(ia + (ib - ia) * k) for k in t]
    return out


SKULL = [       # y, then half of a cross-section: top middle, ridge, brow, under the eye, cheekbone, lip, roof of the mouth: (x, z)
    (-198.8, (0, 173), (1.4, 172.4), (2.4, 170.6), (2.8, 168), (2.8, 164.8), (1.8, 161.6), (0, 161.2)),
    (-196, (0, 176), (4, 175.2), (6, 172.4), (6.8, 169), (7, 165.4), (5, 160.8), (0, 160.8)),
    (-188, (0, 179), (6.3, 177.6), (8.6, 174), (8.4, 170.4), (10, 167), (9, 161.4), (0, 161)),
    (-179, (0, 190), (5.2, 187.8), (9.6, 180.6), (10.2, 174.4), (12.6, 170.4), (11.6, 164.4), (0, 163)),
    (-172, (0, 193.6), (4.4, 192.4), (13.4, 187.6), (11.6, 179.4), (15.6, 176), (14.4, 169.8), (0, 168)),
    (-165, (0, 196.8), (5.2, 195.4), (18.4, 189.8), (14.6, 180.2), (18.4, 177.6), (16.4, 169.8), (0, 168.6)),
    (-157, (0, 200.4), (7.6, 199), (21, 191.6), (18, 182), (20.8, 179.4), (18.8, 175), (0, 172)),
    (-147, (0, 203), (10, 201.6), (21, 191.6), (20.6, 184), (22.4, 180), (20.4, 178.6), (0, 174)),
    (-132, (0, 205.5), (10, 203.4), (18, 193), (18.5, 185), (18.4, 178), (15, 170), (0, 168)),
    (-115, (0, 203), (8, 201), (15, 192), (16, 184), (15, 176), (11, 168), (0, 166))]
JAW = [         # y, then inside middle, top of the lip, bottom of the dark mouth line, lower edge, underside middle
    (-195.6, (0, 161.2), (4, 161.2), (4.6, 160.2), (3.6, 158.6), (0, 158)), (-190, (0, 161), (7, 161.4), (7.6, 160.2), (5, 155), (0, 154)),
    (-185, (0, 159.4), (9.4, 162.4), (10, 161), (5, 153), (0, 151)), (-182, (0, 160), (10.4, 163.4), (11, 162), (7.4, 156), (0, 154.8)),
    (-172, (0, 163.6), (13.4, 170), (14, 168.4), (10, 160), (0, 158.9)), (-165, (0, 165), (15.4, 170), (16.2, 168.2), (12, 160.4), (0, 159.6)),
    (-157, (0, 168), (17.6, 175.2), (18.6, 173.4), (13.6, 161), (0, 160)), (-146, (0, 170.5), (19, 178.8), (20.4, 176.8), (16.4, 163), (0, 161.2)),
    (-128, (0, 175), (15.4, 178), (16.4, 176), (13, 167), (0, 165))]


def rings(rows):
    return [[V(x, y, z) for x, z in half] + [V(-x, y, z) for x, z in half[-2:0:-1]] for y, *half in rows]


def head():
    H = {'head': 1.0}
    top = {0: 'pale', 1: 'crown', 2: 'side', 3: 'pale', 4: 'side', 5: 'mouth'}
    def tag(i, k):
        k = min(k, 11 - k)
        return 'pale' if k == 0 or (i == 0 and k in (1, 5)) else ('side' if i == 0 else top[k])
    out = [loft('skull', rings(SKULL), tag, [H] * len(SKULL))]
    # the strip between the lips is dark, so the mouth reads as the drawn line
    out.append(loft('jaw', rings(JAW), lambda i, k: ('mouth', 'lipline', 'side', 'under')[min(k, 7 - k)], [{'jaw': 1.0}] * (len(JAW) - 1) + [{'jaw': .5, 'head': .5}]))
    J = {'jaw': 1.0}
    for x, y, z, ln, rad in ((4.8, -191.4, 162.4, 6, 1.7), (8, -185, 163.6, 4, 1.2), (10.4, -178.5, 165.6, 3, 1), (12.4, -172.5, 170, 3.2, 1.1), (14.2, -166, 170.6, 3, 1), (15.6, -160, 173.4, 2.6, 1)):
        for sx in (1, -1):      # upper teeth close inside the lower jaw
            out.append(tube(f'tooth_up_{y}_{sx}', [(V(sx * x, y, z), rad, rad * 1.3, H)], (1, 0, 0), 'claw', n=3, tip=(sx * x * .97, y + 1.2, z - ln)))
    for x, y, z, ln, rad in ((5.9, -187.6, 160, 5, 1.5), (8.4, -181.5, 162, 3.2, 1.1), (10.6, -175, 167, 2.6, .9), (12.8, -169, 169, 2.4, .9), (13.8, -162.5, 170.6, 2.4, .9)):
        for sx in (1, -1):
            out.append(tube(f'tooth_low_{y}_{sx}', [(V(sx * x, y, z), rad, rad * 1.3, J)], (1, 0, 0), 'claw', n=3, tip=(sx * x * .97, y + .8, z + ln)))
    t1, t2 = {'tongue_1': 1.0}, {'tongue_2': 1.0}
    out.append(tube('tongue', [(V(0, -150, 170.2), 5, 1.4, J), (V(0, -162, 167.4), 5.2, 1.4, t1), (V(0, -172, 164), 4, 1.2, {'tongue_1': .5, 'tongue_2': .5}), (V(0, -180, 161.4), 2.7, .9, t2)], (1, 0, 0), 'tongue', n=4, spin=0, tip=(0, -181.5, 160.3), tip_w=t2))
    for sx in (1, -1):
        out.append(tube(f'tongue_fork_{sx}', [(V(sx * .8, -179.4, 160.8), .9, .5, t2)], (1, 0, 0), 'tongue', n=3, tip=(sx * 2.6, -186.5, 160.2), tip_w=t2))
    # crest on the forehead: hollow flanks rising to a thin point
    out.append(hull('crest', [(0, -173, 192.8), (8, -152, 199), (-8, -152, 199), (0, -163, 202.4), (0, -154, 205.5), (0, -146, 202)], 'crown', H))
    out.append(hull('crest_tip', [(0, -166, 199.5), (3.4, -156, 201), (-3.4, -156, 201), (0, -153, 202), (0, -153.5, 212.5)], 'fin', H))
    half = []
    horn = [((9, -155, 190), 6.5, 8, H), ((14.8, -146, 199.5), 6.6, 7.2, H), ((22, -134, 209.5), 5.4, 5.8, H), ((25, -123, 214), 4.8, 4.8, H), ((23, -111, 218.6), 4.2, 4.3, H), ((22.2, -104.5, 227), 3.1, 3.0, H)]
    half.append(tube('horn.L', horn, (1, 0, 0), 'horn', n=6, tip=(28, -96, 239)))
    root = lambda i, k: 'side' if i == 0 else 'fin'
    blade = lambda name, pts, tip, nrm=(1, .25, -.2), w=H: tube(name, [(p, a, b, w) for p, a, b in pts], np.cross(unit(V(*tip) - V(*pts[0][0])), nrm), root, n=6, tip=tip, spin=0)
    # the big cheek blades sweep back out of the cheekbone and curl up at the end
    half.append(blade('ear.L', [((13, -160, 184), 5, 3.4), ((20, -146, 187), 7, 3.6), ((27.5, -131, 190), 6, 3), ((33.5, -118, 196), 3.6, 2)], (37.5, -108, 205)))
    half.append(blade('cheek_1.L', [((14, -158, 177), 4, 3), ((21, -146, 177), 5.4, 3.2), ((28, -131, 177), 3.8, 2.4)], (35.5, -114, 178.5)))
    half.append(blade('cheek_2.L', [((12, -156, 170), 4, 3), ((20, -146, 169.5), 4.6, 2.8)], (30, -131, 167.5)))
    half.append(blade('cheek_3.L', [((10, -156, 164.8), 2.8, 2.6), ((15, -148, 164.8), 3, 2.4)], (20.5, -134.5, 161.5), w={'jaw': 1.0}))
    half.append(blade('cheek_4.L', [((8, -166, 162.6), 2, 2.2), ((11.4, -156, 162.4), 2.2, 2)], (14, -146, 158.6), w={'jaw': 1.0}))
    # two plates behind the crest, the rounded lumps between the horns
    half.append(blade('nape.L', [((5, -148, 200), 5, 3.4), ((7.5, -130, 203), 5.4, 3.4), ((8.5, -116, 205), 3.6, 2.4)], (8, -102, 209), nrm=(.2, .3, 1)))
    # a thin brow plate that starts beside the nose bridge and hangs over the eye
    half.append(hull('brow.L', [(7.4, -181, 182.4), (13.6, -173.5, 187.6), (19, -166, 190.8), (22.4, -157, 192.6), (23.4, -146, 191.6), (13, -166, 193.4), (15, -152, 197), (12.6, -174, 184), (18.4, -166, 185.7), (21.4, -156, 187.4)], 'crown', H))
    half.append(hull('nostril.L', [(6.9, -195.6, 168.4), (8.2, -190.4, 173.6), (8.9, -190.2, 172.2), (7.6, -194.8, 167.4), (8.5, -192.4, 170.6), (4, -192, 170)], 'socket', H))
    # the eye: a dark almond on the slanted plane under the brow, a pale iris and a slit pupil
    q = [V(13.4, -172, 187.6), V(18.4, -165, 189.8), V(14.6, -165, 180.2), V(11.6, -172, 179.4)]
    nrm = unit(np.cross(q[3] - q[0], q[1] - q[0]))
    nrm = nrm if nrm[0] > 0 else -nrm
    ax = unit(V(0, 1, .28) - nrm * np.dot(V(0, 1, .28), nrm))       # along the lid, rising to the back
    uy = np.cross(nrm, ax)
    uy = uy if uy[2] > 0 else -uy
    c = sum(q) / 4 + ax * .6 - uy * .9
    half.append(hull('socket.L', [c + ax * a + uy * b + nrm * h for h in (.7, -2) for a, b in ((-8, -3.4), (-3.4, 2), (1.2, 2.8), (5.8, 1.6), (4.4, -1.4), (.6, -3.2), (-4, -3.8))], 'socket', H))
    ring = [(math.cos(t) * 2.9, math.sin(t) * 2.9) for t in np.arange(8) * math.pi / 4 + math.pi / 8]
    half.append(hull('eye.L', [c + ax * a + uy * b + nrm * h for a, b, h in [(x, y, .8) for x, y in ring] + [(x * .5, y * .5, 1.7) for x, y in ring] + [(0, 0, -1)]], 'eye', H))
    half.append(hull('pupil.L', [c + ax * a + uy * b + nrm * h for a, b, h in ((0, 2.5, 1.8), (1.05, 0, 2.05), (-1.05, 0, 2.05), (0, -2.5, 1.8), (0, 0, .5))], 'socket', H))
    for p in half:
        out += [p, mirror(p)]
    for p in out:
        p.v[:, 0] += HX
    return out


def limb(name, pts, tag, n=8):
    """A limb loft. `pts` are (centre, half width in the plane of the bend, half width across it, weights). Joints keep their full width."""
    C_ = [np.array(p[0], float) for p in pts]
    u, v = unit(C_[1] - C_[0]), unit(C_[-1] - C_[-2])
    across = np.cross(u, v)
    rings = []
    for i, (c, a, b, w) in enumerate(pts):
        k = 1
        if 0 < i < len(pts) - 1:        # a mitred ring is seen at an angle, so widen it by the same amount
            k = 1 / max(.62, np.sqrt((1 + np.dot(unit(C_[i] - C_[i - 1]), unit(C_[i + 1] - C_[i]))) / 2))
        rings.append((c, b, a * k, w))
    return tube(name, rings, unit(across), tag, n=n, spin=.5)


def foot(n, k, s, ankle, end, tips, bone):
    """One flared foot from the ankle to the knuckles, then four toes, each a raised knuckle and a hooked claw."""
    out, hand = [], {bone: 1.0}
    tips = [np.array(t, float) for t in tips]
    root = [end + (t - end) * V(.27, .27, 0) for t in tips]
    fwd = unit((end - ankle) * V(1, 1, 0))
    out_ = np.cross(fwd, V(0, 0, 1))
    pts = [ankle + V(0, 0, 1.2) + fwd * 5.4 * math.cos(t) + out_ * 5.4 * math.sin(t) for t in np.arange(8) * math.pi / 4]
    pts += [ankle * V(1, 1, 0) - fwd * f + out_ * o + V(0, 0, z) for f, o, z in ((4.2, 3.4, .9), (4.2, -3.4, .9), (5.8, 0, 1.4), (6.4, 0, 4.2), (5.2, 3, 4.8), (5.2, -3, 4.8), (0, 6.2, .8), (0, -6.2, .8))]
    for p, t in zip(root, tips):
        d = unit((t - p) * V(1, 1, 0))
        pts += [p * V(1, 1, 0) + d * 1.5 + V(0, 0, 9.6), p * V(1, 1, 0) + d * 2.5 + V(0, 0, 1)]
    out.append(hull('paw_' + n, pts, 'side', hand))
    for t, (p, tip) in enumerate(zip(root, tips)):
        b = {f'{"finger" if k == "arm" else "toe"}_{t + 1}.{s}': 1.0}
        flat = (tip - p) * V(1, 1, 0)
        dr = unit(flat)
        sd = np.cross(dr, V(0, 0, 1))
        at = lambda f, z: p * V(1, 1, 0) + flat * f + V(0, 0, z)
        g = (.88, 1.04, 1.06, .92)[t]       # the two middle toes are the strongest
        out.append(tube(f'toe_{t}_{n}', [(at(-.12, 5.6), 3.7 * g, 4.1 * g, hand), (at(.14, 6.6), 3.2 * g, 3.5 * g, b), (at(.36, 7.9), 3.7 * g, 3.9 * g, b), (at(.55, 7.2), 3.2 * g, 3.6 * g, b)], sd, 'side', n=6))
        out.append(tube(f'claw_{t}_{n}', [(at(.45, 7.5), 2.2 * g, 2.5 * g, b), (at(.70, 6.6 + tip[2] * .3), 2.3 * g, 2.8 * g, b), (at(.90, 3.8 + tip[2] * .6), 1.6 * g, 1.8 * g, b)], sd, 'claw', n=5, tip=tip, tip_w=b, spin=.25))
    # the pad under the palm
    m = np.mean(root, 0) * V(.5, .5, 0) + ankle * V(.5, .5, 0)
    out.append(hull('pad_' + n, [m + fwd * a + out_ * b + V(0, 0, z) for a, b, z in ((6, 4, 1.6), (6, -4, 1.6), (-6, 4, 1.6), (-6, -4, 1.6), (4, 2.6, .3), (4, -2.6, .3), (-4.4, 2.4, .3), (-4.4, -2.4, .3))], 'pad', hand))
    return out


def legs():
    out = []
    for n, d in LEGS.items():
        k, s = n.split('.')
        bones = [f'{b}.{s}' for b in LEG_BONES[k]]
        j = [np.array(p, float) for p in d['j']]
        mix = lambda a, b, t: a + (b - a) * t
        root = {d['p']: .5, bones[0]: .5}
        up, lo = {bones[0]: 1.0}, {bones[1]: 1.0}
        if k == 'arm':
            a, e, h = j[0], j[1], j[2]
            # a round shoulder that tapers to a sharp elbow, then a forearm that widens again below it
            out.append(limb(n, [(mix(a, e, -.34), 5.5, 5, root), (mix(a, e, -.16), 9.6, 9, root), (mix(a, e, .10), 11, 10.6, up), (mix(a, e, .42), 9, 8.8, up), (mix(a, e, .78), 7, 6.6, up),
                                (e, 5.9, 6.2, {bones[0]: .5, bones[1]: .5}), (mix(e, h, .28), 7.5, 7, lo), (mix(e, h, .66), 6.3, 6, lo), (h + V(0, 0, 2.5), 5.5, 5.3, {bones[1]: .5, bones[2]: .5}), (h - V(0, 0, 4), 5, 5, {bones[2]: 1.0})], 'side'))
        else:
            a, e, h, f = j[0], j[1], j[2], j[3]
            # an egg-shaped thigh, narrow end at the knee, lying over the shin
            ax = unit(e - a)
            sd = unit(np.cross(ax, V(0, 0, 1)))
            out.append(tube('thigh_' + n, [(mix(a, e, q), w, h_, root if q < 0 else up) for q, w, h_ in ((-.34, 7, 6), (-.15, 12.6, 11), (.14, 14.6, 12.6), (.46, 13, 11.2), (.76, 9.4, 8.4), (.98, 5.6, 5.2))], sd, 'side', n=8, tip=mix(a, e, 1.1), tip_w=up))
            knee = mix(e, h, .08) + unit((a - e) * V(1, 1, 0)) * 4 - V(0, 0, 2.6)
            low = lambda q: mix(knee, h, q)
            out.append(limb(n, [(knee, 4.6, 5, lo), (low(.32), 7, 6.8, lo), (low(.70), 5.9, 5.7, lo), (h, 5.1, 5.4, {bones[1]: .5, bones[2]: .5}),
                                (mix(h, f, .42), 5.9, 5.8, {bones[2]: 1.0}), (f + V(0, 0, 2.5), 5.5, 5.3, {bones[2]: .5, bones[3]: .5}), (f - V(0, 0, 3.5), 5, 5, {bones[3]: 1.0})], 'side'))
        out += foot(n, k, s, j[-2], j[-1], d['tips'], bones[-1])
    return out


def build():
    return body() + fins() + head() + legs()
