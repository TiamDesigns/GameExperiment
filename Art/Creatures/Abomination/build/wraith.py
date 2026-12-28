"""Ghostly abomination: every number is read off the reference sheet, in u. See kit.py for units.
Built in the side view's gliding pose, body low and cloak streaming back. pose.py moves it into the poses of the other views."""
import json
import os

import numpy as np
from kit import Part, V, decal, hull, mirror, poly, ribbon, slab, strand, tube, unit

SCALE = 2.0 / 460.0     # same scale as the dire wolf: both sheets use the same frame

JOINTS = {
    'root': ((0, -40, 20), (0, -40, 60), None),
    'hips': ((0, -10, 260), (0, -60, 280), 'root'),
    'chest': ((0, -60, 285), (0, -160, 295), 'hips'),
    'neck': ((0, -165, 295), (0, -215, 295), 'chest'),
    'head': ((0, -215, 295), (0, -310, 300), 'neck'),
    'jaw': ((0, -262, 275), (0, -280, 212), 'head'),
    'shoulder.L': ((50, -115, 300), (98, -117, 292), 'chest'),
    'upper_arm.L': ((98, -117, 292), (168, -72, 190), 'shoulder.L'),
    'forearm.L': ((168, -72, 190), (200, -152, 111), 'upper_arm.L'),
    'hand.L': ((200, -152, 111), (212, -183, 84), 'forearm.L'),
    'tail_1': ((0, 0, 230), (0, 45, 175), 'hips'),
    'tail_2': ((0, 45, 175), (0, 90, 135), 'tail_1'),
    'tail_3': ((0, 90, 135), (0, 160, 132), 'tail_2'),
    'long_1': ((0, 160, 132), (0, 215, 143), 'tail_3'),
    'long_2': ((0, 215, 143), (0, 270, 143), 'long_1'),
    'long_3': ((0, 270, 143), (0, 335, 136), 'long_2'),
    'plume_1': ((0, -70, 372), (0, -20, 413), 'chest'),
    'plume_2': ((0, -20, 413), (0, 80, 431), 'plume_1'),
    'back_1': ((0, -30, 345), (0, 15, 355), 'chest'),
    'back_2': ((0, 15, 355), (0, 83, 372), 'back_1'),
    'under_1': ((0, 5, 105), (0, 24, 58), 'tail_1'),
    'under_2': ((0, 24, 58), (0, 72, 31), 'under_1'),
}
_L = {      # strands that exist on both sides: root, middle, tip, parent
    'horn': ((72, -150, 378), (76, -126, 406), (77, -106, 423), 'chest'),
    'side': ((68, -105, 300), (90, -72, 303), (90, -24, 312), 'chest'),
    'mid': ((52, 25, 250), (62, 80, 258), (66, 118, 238), 'tail_1'),
    'low': ((60, 90, 100), (68, 140, 86), (72, 188, 47), 'tail_2'),
    'rag': ((45, 60, 88), (54, 108, 50), (50, 141, 36), 'tail_2'),
    'fin': ((56, 20, 170), (80, 52, 158), (92, 92, 140), 'tail_1'),
    'spike_a': ((186, -52, 180), (196, -32, 187), (194, -12, 213), 'forearm.L'),
    'spike_b': ((204, -88, 141), (214, -66, 137), (218, -46, 149), 'forearm.L'),
    'rag_arm': ((114, -96, 240), (113, -90, 222), (117, -82, 188), 'upper_arm.L'),
    'front_rag': ((74, -152, 220), (82, -138, 197), (84, -118, 188), 'chest'),
}
for n, (a, b, c, p) in _L.items():
    JOINTS[n + '_1.L'] = (a, b, p)
    JOINTS[n + '_2.L'] = (b, c, n + '_1.L')
FINGERS = {     # knuckle, first joint, second joint (where the claw starts), claw tip, radius
    'index': ((199, -196, 78), (202, -217, 56), (194, -227, 35), (174, -227, 9), 7.2),
    'middle': ((210, -185, 71), (216, -201, 43), (212, -202, 20), (194, -192, -7), 7.2),
    'ring': ((221, -173, 66), (229, -179, 39), (227, -170, 18), (213, -156, 0), 7),
    'pinky': ((229, -160, 65), (239, -156, 38), (237, -146, 25), (226, -127, 18), 6.4),
    'thumb': ((178, -157, 106), (162, -161, 91), (155, -163, 73), (160, -166, 45), 7),
}
for f, (a, b, c, d, r) in FINGERS.items():
    JOINTS[f + '_1.L'] = (a, b, 'hand.L')
    JOINTS[f + '_2.L'] = (b, d, f + '_1.L')
for b, (h, t, p) in list(JOINTS.items()):
    if b.endswith('.L'):
        q = lambda v: (-v[0], v[1], v[2])
        JOINTS[b[:-2] + '.R'] = (q(h), q(t), p[:-2] + '.R' if p.endswith('.L') else p)

fade = lambda *t: (lambda i, k: t[min(i, len(t) - 1)])       # one colour per ring


def noise(*a):
    h = np.sin(np.dot(a, (12.9898, 78.233, 37.719)[:len(a)])) * 43758.5453
    return h - np.floor(h)


def patch(i, k, tags, run=2):
    """Pick a colour in long, broken streaks: neighbours along the cloth usually match, neighbours across it rarely do."""
    return tags[int(noise(k * 1.7, (i + k % run) // run) * len(tags))]


def body():
    """The core: dark and hollow looking under the ribs, torn cloth from the waist back."""
    rings = [   # centre, half width, half height, bones, axis
        ((0, -196, 292), 46, 60, 'neck', (0, 1, 0)),
        ((0, -165, 292), 66, 78, 'chest', (0, 1, 0)),
        ((0, -125, 292), 74, 84, 'chest', (0, 1, 0)),
        ((0, -80, 290), 64, 83, 'chest', (0, 1, -.05)),
        ((0, -40, 280), 55, 78, {'chest': .5, 'hips': .5}, (0, 1, -.2)),
        ((0, -4, 250), 54, 72, {'hips': .6, 'tail_1': .4}, (0, .8, -.6)),
        ((0, 26, 200), 60, 66, 'tail_1', (0, .7, -.7)),
        ((0, 62, 150), 64, 60, {'tail_1': .5, 'tail_2': .5}, (0, .7, -.68)),
        ((0, 104, 116), 40, 38, 'tail_2', (0, .85, -.45)),
        ((0, 135, 112), 24, 16, 'tail_3', (0, 1, 0))]

    def tag(i, k):      # column 0..13 starts at the left side, goes under the belly first
        a = 360 * (k + 1) / 14
        low = 180 < a < 360
        if i < 3:
            return 'void' if low else 'dark'
        if i < 5:
            return 'void' if low or a < 25 or a > 155 else 'dark'
        return patch(i, k + 80, ('mid', 'cloth', 'dark', 'cloth', 'mid', 'light'), 5)
    return [tube('body', rings, (1, 0, 0), tag, n=14, jitter=.05, seed=4, stagger=.3)]


def ribs():
    out = []
    for s, L in ((1, '.L'), (-1, '.R')):
        for i, y in enumerate((-58, -36, -14, 6, -80, -102)):
            pts = []
            for a, back, w in ((24, 4, 4), (0, 1, 5.5), (-28, -7, 6), (-55, -19, 5.5), (-78, -34, 4.5)):
                t = np.radians(a)
                yy = y + back
                cz, hz, hx = np.interp(yy, (-80, -40, -4, 20), (290, 280, 262, 240)), np.interp(yy, (-120, -80, -40, 10), (85, 84, 79, 66)), np.interp(yy, (-120, -80, -40, 10), (75, 68, 61, 58))
                pts.append((s * hx * np.cos(t), yy, cz + hz * np.sin(t), w))
            pts = pts[1 if i == 3 else 2 if i > 3 else 0:]
            pts.append((0, pts[-1][1] - 5, pts[-1][2] - 1, 0))
            out.append(tube(f'rib_{i}{L}', [(p[:3], p[3], p[3] * .9, {'chest': .6, 'hips': .4}) for p in pts[:-1]], (0, 1, 0), 'bone', n=4, jitter=.03, seed=i, tip=pts[-1][:3]))
    out.append(hull('sternum', [(x, y, z) for x, y, z in ((9, -140, 207), (-9, -140, 207), (8, -70, 203), (-8, -70, 203), (0, -152, 206), (0, -40, 203), (0, -100, 200), (0, -90, 214))], 'bone', 'chest'))
    return out


def cloak():
    """Layered cloth: neck folds, a mantle over the shoulders with a torn edge, and a back piece that ends in a point."""
    out = []
    # Folds between hood and shoulders
    out.append(tube('fold', [((0, -214, 292), 47, 58, 'neck', (0, 1, 0)), ((0, -200, 292), 57, 66, 'neck', (0, 1, 0)), ((0, -186, 294), 62, 77, {'neck': .5, 'chest': .5}, (0, 1, 0)), ((0, -168, 293), 60, 74, 'chest', (0, 1, 0))],
                    (1, 0, 0), lambda i, k: patch(i, k, ('mid', 'cloth', 'dark', 'cloth'), 3), n=12, jitter=.09, seed=8, stagger=.3))
    # Mantle. One column every 20 degrees from the belly up over the back, mirrored. The last row is the torn edge.
    ang = np.radians([-90, -66, -42, -18, 6, 28, 50, 70, 90])
    ang = np.r_[ang, np.pi - ang[-2:0:-1]]
    edge = [-164, -176, -150, -152, -108, -128, -84, -106, -46]
    edge = edge + edge[-2:0:-1]
    rows = []
    for y, hx, hz, cz in ((-196, 58, 72, 292), (-180, 80, 83, 292), (-162, 90, 88, 293), (-140, 92, 93, 294), (None, 88, 93, 294)):
        r = []
        for a, e in zip(ang, edge):
            yy = min(e, e if y is None else max(y + 26 * max(0, np.sin(a)) ** 2, -200))      # folds sweep back over the spine
            q = 1 + .09 * (noise(len(r), len(rows)) - .5)
            if y is not None:
                yy = min(e - 6, yy + 16 * (noise(len(rows), len(r), 3) - .5))
            hx_, hz_ = hx * q, hz * q
            r.append((hx_ * np.cos(a), yy, cz + (hz_ if np.sin(a) > 0 else min(hz_, 82)) * np.sin(a) - (3 if y is None else 0)))
        rows.append(r + [r[0]])
    out.append(slab('mantle', rows, 7, lambda p: (0, p[1], 292), lambda i, k: patch(i, k, ('mid', 'light', 'cloth', 'cloth', 'dark', 'mid') if 2 < k < 13 else ('dark', 'mid', 'cloth', 'dark', 'mid')), 'chest'))
    # Back piece: from the mantle to the waist, torn lower edge over the ribs
    ang = np.radians([12, 30, 48, 68, 90, 112, 132, 150, 168])
    rows = []
    for j, (y, hx, hz, cz) in enumerate(((-120, 76, 88, 290), (-84, 71, 87, 290), (-44, 62, 88, 284), (-8, 58, 82, 262), (16, 50, 66, 248))):
        rows.append([(hx * np.cos(a), y + (10 if j == 4 and k % 2 else 0), cz + hz * np.sin(a) + (9 if k in (0, 8) and j % 2 else 0)) for k, a in enumerate(ang)])
    out.append(slab('back', rows, 7, lambda p: (0, p[1], 270), lambda i, k: patch(i, k + 40, ('mid', 'cloth', 'dark', 'light', 'cloth', 'mid'), 4),
                    lambda i, k: ('chest', 'chest', {'chest': .5, 'hips': .5}, 'hips', {'hips': .5, 'tail_1': .5})[i]))
    return out


def drapery():
    """Folds that follow the body: pleats round the neck, a pointed shawl on the chest and a chevron on every vertebra."""
    o = []
    def on(a, y, lift=0):       # a point on the mantle at angle a (90 = spine), y along the body
        a = np.radians(a)
        hx, hz = np.interp(y, (-196, -180, -162, -140, -110), (58, 80, 90, 92, 86)), np.interp(y, (-196, -180, -162, -140, -110), (72, 83, 88, 93, 92))
        return (hx + lift) * np.cos(a), y, 293 + ((hz if a > 0 else min(hz, 82)) + lift) * np.sin(a)
    for i, (path, c) in enumerate([
            ([(74, -196, 5), (48, -190, 8), (16, -184, 9), (-16, -182, 7), (-44, -188, 0)], ('light', 'cloth', 'mid', 'cloth')),
            ([(62, -178, 6), (40, -168, 10), (12, -162, 11), (-14, -160, 8), (-40, -166, 0)], ('green', 'light', 'cloth', 'mid')),
            ([(80, -168, 5), (60, -152, 9), (40, -138, 10), (24, -124, 6), (14, -112, 0)], ('cloth', 'light', 'light', 'cloth')),
            ([(-6, -152, 5), (-24, -146, 9), (-44, -152, 8), (-62, -164, 0)], ('mid', 'cloth', 'mid'))]):
        o.append(strand(f'pleat_{i}.L', [(*on(a, y, 1), w) for a, y, w in path], c, 'chest' if i else 'neck', flat=.9, n=4, seed=i))
        o[-1].tag = [c[min(q // 8, len(c) - 1)] for q in range(len(o[-1].tag))]
    shawl = [[(80, -182, 270, 7), (63, -190, 247, 9), (41, -196, 232, 9), (19, -198, 222, 8), (0, -196, 213, 0)],
             [(88, -160, 258, 7), (70, -166, 234, 9), (46, -172, 219, 9), (22, -174, 209, 8), (0, -172, 200, 0)]]
    for i, p in enumerate(shawl):
        o.append(strand(f'shawl_{i}.L', p, fade('cloth', 'light', 'cloth', 'mid') if i == 0 else fade('mid', 'cloth', 'light', 'cloth'), 'neck' if i == 0 else 'chest', flat=.8, n=4, seed=i + 3))
    o += [mirror(p) for p in o]
    for i, y in enumerate((-166, -138, -110, -82, -54)):
        z = np.interp(y, (-166, -140, -110, -84, -44), (381, 387, 382, 377, 372))
        o.append(hull(f'vertebra_{i}', [(0, y - 16, z), (0, y + 16, z + 1), (0, y - 2, z + 7), (30, y - 22, z - 13), (-30, y - 22, z - 13), (24, y - 4, z - 9), (-24, y - 4, z - 9), (0, y, z - 14)], lambda c, n: 'light' if c[0] > 0 else 'cloth', 'chest'))
    return o


def hood():
    R = [(0, -325, 323), (17, -315, 316), (24, -309, 318), (41, -280, 299), (46, -264, 282), (52, -250, 256), (46, -241, 234), (27, -242, 214), (0, -243, 204)]
    A = [(0, -298, 354), (33, -292, 342), (47, -276, 319), (54, -262, 296), (64, -246, 268), (63, -238, 250), (54, -235, 228), (34, -234, 215), (0, -233, 212)]
    B = [(0, -256, 380), (37, -254, 366), (53, -249, 342), (55, -243, 304), (62, -228, 268), (60, -222, 246), (50, -220, 230), (30, -220, 226), (0, -221, 232)]
    C = [(0, -215, 361), (33, -213, 352), (48, -211, 328), (52, -209, 296), (53, -207, 264), (50, -206, 244), (42, -206, 230), (26, -206, 224), (0, -207, 222)]
    # Inside: the dark hollow behind the skull
    D = [(0, -296, 322), (17, -290, 314), (30, -272, 304), (34, -262, 293), (38, -250, 278), (42, -240, 256), (38, -234, 238), (22, -234, 222), (0, -234, 214)]
    E = [(x * .7, -222, 290 + (z - 290) * .7) for x, _, z in B]
    rows = [E, D, R, A, B, C]
    vs = []
    for r in rows:
        vs += r + [(-x, y, z) for x, y, z in r[1:-1][::-1]]      # closed ring of 16
    n = 16
    f, t = [], []
    for i in range(len(rows) - 1):
        for k in range(n):
            a, b, c, d = i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k
            f += [(a, b, c), (a, c, d)] if (i + k) % 2 == (k >= 8) else [(a, b, d), (b, c, d)]
            t += ['void' if i < 2 else (('light' if min(k, 15 - k) < 6 else 'cloth') if i == 2 else ('light', 'cloth', 'cloth', 'mid', 'cloth', 'cloth', 'mid', 'mid')[min(k, 15 - k)] if i == 3 else ('cloth', 'mid', 'mid', 'cloth', 'mid', 'dark', 'mid', 'dark')[min(k, 15 - k)])] * 2
    m = len(vs)
    vs += [(0, -222, 290), (0, -200, 292)]
    for k in range(n):
        f += [((k + 1) % n, k, m), (5 * n + k, 5 * n + (k + 1) % n, m + 1)]
        t += ['void', 'dark']
    return [Part('hood', vs, f, t, [{'head': 1.0}] * (5 * n) + [{'head': .5, 'neck': .5}] * n + [{'head': 1.0}, {'neck': 1.0}])]


def skull():
    P = dict(top0=(0, -298, 326), topS=(31, -280, 320), fore0=(0, -315, 312), foreS=(20, -308, 313), temple=(39, -272, 304),
             brow0=(0, -318, 295), browI=(7, -318, 288.5), browM=(21, -312, 297), browO=(35, -294, 305),
             eyeI=(8, -309, 282.5), eyeB=(22, -302, 275), eyeO=(37, -284, 289), deep=(21, -284, 288),
             nas0=(0, -309, 286), nose0=(0, -313, 279), noseW=(9, -307, 266), sub0=(0, -307, 262),
             cheek=(45, -275, 279), cheekB=(38, -274, 265), hollow=(19, -292, 266), lipS=(16, -296, 255), lip0=(0, -305, 257), lipB=(17, -280, 262), back0=(0, -262, 268), backS=(33, -258, 270), rear=(34, -254, 306), rear0=(0, -254, 318))
    names, vs, idx = list(P), [], {}
    for n in names:
        idx[n] = (len(vs), len(vs) + (P[n][0] != 0))
        vs.append(P[n])
        if P[n][0]:
            vs.append((-P[n][0], *P[n][1:]))
    half = [('top0 topS foreS fore0', 'bone_dark'), ('fore0 foreS browM browI brow0', 'bone'), ('topS temple browO foreS', 'bone_dark'), ('foreS browO browM', 'bone_light'),
            ('browI browM deep', 'socket'), ('browM browO deep', 'socket'), ('browO eyeO deep', 'socket'), ('eyeO eyeB deep', 'socket'), ('eyeB eyeI deep', 'socket'), ('eyeI browI deep', 'socket'),
            ('brow0 browI eyeI nas0', 'bone_dark'), ('nas0 eyeI noseW nose0', 'bone_light'), ('eyeI eyeB hollow noseW', 'bone'), ('eyeB eyeO cheek', 'bone_light'), ('eyeB cheek cheekB hollow', 'bone'),
            ('browO temple cheek eyeO', 'bone_dark'), ('nose0 noseW sub0', 'bone'), ('sub0 noseW lipS lip0', 'bone'), ('noseW hollow lipS', 'bone_dark'),
            ('hollow cheekB backS lipB', 'socket'), ('lipS hollow lipB', 'bone_dark'), ('lip0 lipS lipB back0', 'maw'), ('lipB backS back0', 'maw'),
            ('cheek temple rear backS cheekB', 'bone_dark'), ('top0 rear0 rear topS', 'bone_dark'), ('topS rear temple', 'bone_dark'), ('rear0 back0 backS rear', 'void')]
    fs, ts = [], []
    for f, t in half:
        a = f.split()
        fs += [[idx[n][1] for n in a], [idx[n][0] for n in a][::-1]]
        ts += [t, t]
    out = [poly('skull', vs, fs, ts, 'head')]
    # Nose hole
    out.append(poly('nose', [(0, -313.6, 278), (6.5, -308.6, 263), (1.2, -310.4, 266), (-6.5, -308.6, 263), (-1.2, -310.4, 266)], [(0, 2, 1), (0, 3, 4)], 'socket', 'head'))
    # Upper teeth: long at the corners
    for i, (x, y, z, l, w) in enumerate([(3.6, -304, 258, 7, 3.4), (-3.6, -304, 258, 9, 3.4), (8.6, -301, 258, 9, 3.6), (-8.6, -301, 258, 8, 3.6), (13.2, -297, 259, 17, 4.4), (-13.2, -297, 259, 17, 4.4),
                                         (15.5, -290, 261, 15, 4), (-15.5, -290, 261, 15, 4), (17, -283.5, 263, 12, 3.6), (-17, -283.5, 263, 12, 3.6)]):
        out.append(hull(f'tooth_{i}', [(x - w, y, z), (x + w, y, z), (x, y - 3, z), (x, y + 4, z), (x * .95, y + 1, z - l)], 'bone_light', 'head'))
    # Lower jaw: one bent bar from hinge to chin to hinge
    H = [((33, -260, 279), 9, 4.5), ((27, -256, 256), 12, 5), ((18.5, -260, 234), 13, 5), ((11, -270, 218), 11, 5.5), ((0, -279, 216), 8, 8)]
    rings = [(*r, 'jaw') for r in H] + [((-c[0], *c[1:]), a, b, 'jaw') for c, a, b in H[-2::-1]]
    out.append(tube('jaw', rings, (0, 1, 0), lambda i, k: ('bone', 'bone_light', 'bone', 'bone_dark')[(min(i, 7 - i) + k) % 4], n=5, jitter=.02, seed=2))
    for i, (x, y, z, l) in enumerate([(3.6, -284, 220, 8), (-3.6, -284, 220, 7), (9.5, -280, 221, 16), (-9.5, -280, 221, 15), (14, -272, 227, 12), (-14, -272, 227, 13)]):
        out.append(hull(f'fang_{i}', [(x - 3.6, y, z), (x + 3.6, y, z), (x, y - 3.4, z), (x, y + 3.4, z), (x * 1.04, y - 4, z + l)], 'bone_light', 'jaw'))
    for s in (1, -1):       # a notched chin
        out.append(hull(f'chin_{s}', [(s * x, y, z) for x, y, z in ((1, -280, 212), (15, -271, 220), (7, -287, 219), (8, -279, 208), (5, -268, 213), (12, -278, 213))], 'bone', 'jaw'))
    # Throat: a dim green hollow between the jaws
    out.append(hull('throat', [(s * x, y, z) for s in (1, -1) for x, y, z in ((25, -258, 268), (18, -272, 262), (19, -254, 238), (11, -262, 226), (16, -244, 250))], 'maw', {'head': .6, 'jaw': .4}))
    out.append(hull('gullet', [(s * x, y, z) for s in (1, -1) for x, y, z in ((22, -250, 268), (17, -262, 250), (13, -259, 224), (8, -248, 208), (20, -236, 240), (12, -234, 214))], 'void', 'head'))
    for s, L in ((1, '.L'), (-1, '.R')):
        m = lambda pts: [(s * a, b, c) for a, b, c in pts]
        o = lambda f: f if s > 0 else f[::-1]
        # Three shapes, one on the other: a dim rim, the glow and a white-hot core, all cut off by the slanted brow
        rim = [(8.5, -306, 284), (20, -304, 292), (33, -294, 300.5), (36, -288.5, 291), (30, -294.5, 279), (19, -301.5, 276.5), (22, -299.5, 287)]
        out.append(poly('glow_rim' + L, m(rim), [o((i, (i + 1) % 6, 6)) for i in range(6)], 'glow_rim', 'head'))
        glow = [(12, -306, 285), (20, -305, 291), (30, -297.5, 297), (32.5, -293.5, 290.5), (27, -298, 281.5), (18.5, -303.5, 279.5), (21.5, -302.5, 287)]
        out.append(poly('glow' + L, m(glow), [o((i, (i + 1) % 6, 6)) for i in range(6)], 'glow', 'head'))
        core = [(16, -306.5, 286), (20.5, -305.5, 290), (26.5, -301, 292.5), (28, -299.5, 288), (24, -302, 283.5), (19, -305, 283)]
        out.append(poly('eye' + L, m(core), [o((0, i, i + 1)) for i in range(1, 5)], 'eye', 'head'))
    return out


def arm():
    """The creature's left arm."""
    a = tube('arm.L', [
        ((48, -116, 298), 34, 42, {'chest': .6, 'shoulder.L': .4}, (1, 0, -.1)),
        ((80, -117, 296), 35, 36, 'shoulder.L', (1, 0, -.2)),
        ((106, -116, 290), 36, 37, {'shoulder.L': .4, 'upper_arm.L': .6}, (.8, .1, -.6)),      # round shoulder
        ((124, -108, 268), 31, 33, 'upper_arm.L', (.5, .3, -.8)),
        ((132, -98, 247), 23, 24, 'upper_arm.L'),                                               # drawn in below it
        ((146, -88, 226), 24, 24, 'upper_arm.L'),
        ((160, -78, 205), 21, 21, 'upper_arm.L'),
        ((170, -73, 189), 25, 24, {'upper_arm.L': .5, 'forearm.L': .5}, (.25, -.1, -1)),        # elbow
        ((178, -86, 168), 28, 26, 'forearm.L'),
        ((188, -110, 145), 22, 21, 'forearm.L'),
        ((196, -134, 125), 16, 15, 'forearm.L'),
        ((201, -150, 112), 14, 12, {'forearm.L': .5, 'hand.L': .5})], (1, 0, .3), lambda i, k: ('light', 'cloth', 'dark', 'mid', 'dark', 'dark', 'mid', 'light', 'cloth')[k] if i > 3 else ('light', 'cloth', 'light', 'mid', 'cloth')[(k + i) % 5],
        n=9, jitter=.05, seed=9, stagger=.2)
    out = [a]
    # Torn cloth over the shoulder, with two horns of smoke and two rags
    out.append(slab('pauldron.L', [[(60, -152, 330), (62, -132, 352), (66, -104, 356), (64, -92, 340)],
                                   [(100, -156, 318), (102, -134, 336), (104, -104, 336), (100, -97, 324)],
                                   [(128, -150, 292), (134, -132, 312), (134, -104, 312), (126, -99, 298)],
                                   [(134, -148, 262), (143, -130, 288), (144, -106, 272), (134, -101, 286)]], 7, lambda p: (70, -116, 270),
                    lambda i, k: ('light', 'cloth', 'mid', 'cloth')[(i + 2 * k) % 4], lambda i, k: {'chest': .5, 'shoulder.L': .5} if i < 2 else {'shoulder.L': .5, 'upper_arm.L': .5}))
    sh = {'shoulder.L': .6, 'upper_arm.L': .4}
    out.append(strand('horn_out.L', [(108, -126, 300, 16), (129, -124, 328, 13), (134, -122, 348, 10), (122, -118, 366, 7), (119, -115, 377, 5), (127, -112, 393, 0)], fade('light', 'green', 'smoke_lit'), sh, flat=.9))
    out.append(strand('horn_mid.L', [(104, -120, 318, 11), (107, -116, 332, 6), (108, -112, 352, 0)], fade('green', 'smoke_lit'), sh, flat=.9))
    out.append(strand('horn_in.L', [(62, -152, 344, 14), (78, -147, 372, 11), (85, -140, 389, 8), (81, -130, 402, 6), (74, -119, 410, 4), (77, -105, 427, 0)], fade('light', 'green', 'green', 'smoke_lit'),
                      ['chest', 'chest', 'horn_1.L', 'horn_1.L', 'horn_2.L'], flat=.9))
    out.append(strand('rag_arm.L', [(118, -104, 262, 12), (114, -96, 240, 8), (112, -90, 224, 6), (122, -86, 208, 5), (117, -82, 188, 0)], fade('dark', 'mid', 'cloth'), ['upper_arm.L', 'rag_arm_1.L', 'rag_arm_1.L', 'rag_arm_2.L']))
    # The two forearm bones show as ridges, and the elbow as a hard point
    out.append(strand('ulna.L', [(176, -64, 176, 9), (186, -84, 150, 7), (195, -112, 129, 6), (201, -138, 112, 5), (204, -150, 106, 0)], fade('light', 'mid', 'cloth', 'mid'), ['forearm.L'] * 4 + ['hand.L'], flat=.8, n=5))
    out.append(strand('radius.L', [(170, -98, 184, 8), (177, -118, 162, 7), (188, -138, 140, 6), (198, -152, 122, 0)], fade('cloth', 'light', 'cloth'), 'forearm.L', flat=.8, n=5))
    out.append(hull('elbow.L', [(168, -52, 186), (178, -58, 196), (158, -58, 196), (180, -62, 176), (160, -62, 174), (170, -78, 204), (170, -70, 168)], 'light', {'upper_arm.L': .4, 'forearm.L': .6}))
    # Muscle of the upper arm: a front and a back bundle that meet at the elbow
    out.append(strand('biceps.L', [(118, -132, 268, 8), (134, -118, 246, 11), (150, -102, 220, 9), (164, -88, 198, 0)], fade('mid', 'light', 'cloth'), 'upper_arm.L', flat=.7, n=5))
    out.append(strand('triceps.L', [(122, -84, 268, 9), (138, -72, 240, 10), (156, -64, 212, 7), (168, -58, 194, 0)], fade('cloth', 'light', 'mid'), 'upper_arm.L', flat=.7, n=5))
    # Elbow spikes and the hook inside the forearm
    out.append(strand('spike_0.L', [(168, -86, 176, 13), (186, -52, 180, 11), (196, -32, 187, 7), (198, -20, 200, 3.5), (194, -10, 217, 0)], fade('cloth', 'light', 'green'), ['forearm.L', 'spike_a_1.L', 'spike_a_2.L'], flat=.8))
    out.append(strand('spike_1.L', [(184, -118, 150, 11), (206, -84, 140, 8), (214, -66, 137, 5), (217, -55, 142, 2.6), (218, -42, 152, 0)], fade('cloth', 'light', 'green'), ['forearm.L', 'spike_b_1.L', 'spike_b_2.L'], flat=.8))
    out.append(strand('spike_2.L', [(170, -92, 156, 9), (161, -86, 146, 6), (159, -82, 134, 3.6), (163, -80, 125, 1.8), (171, -78, 116, 0)], fade('cloth', 'mid', 'green'), 'forearm.L'))
    return out + hand()


def hand():
    """Left hand: a bony back with a ridge to every knuckle, thin fingers with knobby joints, and long curved claws."""
    out = []
    K = {f: np.array(v[0], float) for f, v in FINGERS.items()}
    wrist = np.array((200, -149, 113), float)
    ahead = unit((K['middle'] + K['ring']) / 2 - wrist)
    across = K['pinky'] - K['index']
    across = unit(across - ahead * across.dot(ahead))
    back = np.cross(ahead, across)          # points out of the back of the hand
    order = [K[f] for f in ('index', 'middle', 'ring', 'pinky')]
    # Knuckle line: edge, then ridge and valley in turn, then edge
    line = [order[0] - across * 6]
    for a, b in zip(order, order[1:] + [None]):
        line += [a] + ([(a + b) / 2 - ahead * 5] if b is not None else [])
    line.append(order[-1] + across * 5)
    high = [0, 6.5, 1.5, 6.5, 1.5, 6.5, 1.5, 6, 0]
    rows = []
    for t, half, lift, hollow in ((-.2, 9, .7, 5), (.1, 17, 1.35, 10), (.55, 20, 1.15, 5), (1, None, 1, 6)):
        top = []
        for q, (l, h) in enumerate(zip(line, high)):
            w = wrist + ahead * t * 52 + across * (half or 0) * (q - 4) / 4
            flat = w if half is None or t < .3 else w * .45 + (wrist + (l - wrist) * t) * .55
            base = l + ahead * 5 if half is None else flat
            top.append(base + back * (h * lift + (4 if half and 0 < q < 8 else 0)))
        low = []
        for q in (7, 5, 4, 3, 1):
            b = line[q] if half is None else top[q] - back * (high[q] * lift + (4 if 0 < q < 8 else 0))
            low.append(b - back * (hollow if q in (3, 4, 5) else 6 if half is None else 8))
        rows.append(top + low)
    n = len(rows[0])
    vs = [p for r in rows for p in r]
    f, t = [], []
    for i in range(3):
        for k in range(n):
            a, b, c, d = i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k
            f += [(a, b, c), (a, c, d)] if k % 2 else [(a, b, d), (b, c, d)]
            t += [('mid', 'light', 'dark', 'light', 'dark', 'light', 'dark', 'mid')[k] if k < 8 else 'void' if i > 0 and k in (9, 10, 11) else 'mid'] * 2
    m = len(vs)
    vs += [sum(rows[0]) / n, sum(rows[-1]) / n]
    for k in range(n):
        f += [((k + 1) % n, k, m), (3 * n + k, 3 * n + (k + 1) % n, m + 1)]
        t += ['dark', 'dark']
    W = [{'forearm.L': .5, 'hand.L': .5}] * n + [{'forearm.L': .2, 'hand.L': .8}] * n + [{'hand.L': 1.0}] * (2 * n) + [{'forearm.L': .5, 'hand.L': .5}, {'hand.L': 1.0}]
    out.append(Part('palm.L', vs, f, t, W))
    for name, (a, b, c, d, r) in FINGERS.items():
        a, b, c, d = (np.array(x, float) for x in (a, b, c, d))
        one, two = name + '_1.L', name + '_2.L'
        side = across if name != 'thumb' else np.array((.1, .9, .3))
        skin = lambda i, k: ('light', 'cloth', 'mid', 'dark', 'cloth')[k] if i % 2 == 0 else ('light', 'mid', 'cloth', 'dark', 'mid')[k]
        root = [(a + (wrist - a) * .62, 13, 11, 'hand.L')] if name == 'thumb' else [(a - unit(b - a) * 7, r * .8, r * .7, 'hand.L')]
        rings = root + [(a, r * 1.02, r, {'hand.L': .5, one: .5}), (a + (b - a) * .5, r * .74, r * .74, one), (b, r, r * .98, {one: .5, two: .5}),
                        (b + (c - b) * .55, r * .74, r * .74, two), (c, r * .42, r * .42, two)]
        out.append(tube(name + '.L', rings, side, skin, n=5, jitter=0, spin=.25))
        # Claw: a hooked blade. It leaves the finger in the finger's own direction and curls to a needle point.
        d = d + (d - c) * .32
        L = np.linalg.norm(d - c)
        go = unit(c - b)
        mid = c + go * L * .22 + (d - c) * .30
        far = c + go * L * .15 + (d - c) * .66
        bend = unit(np.cross(d - c, go))
        rows = [(c - go * 3, r * .86, r * .94, two, go), (c + go * L * .10, r * .66, r * .92, two, go), (mid, r * .40, r * .66, two), (far, r * .13, r * .25, two)]
        claw = tube('claw_' + name + '.L', rows, bend, 'claw', n=4, jitter=0, spin=0, tip=d, tip_bone=two)
        # One long facet catches the light, so the claw reads as a blade and not as a dark blob
        core = claw.v[4:8].mean(0)
        k = max(range(4), key=lambda k: unit(claw.v[4 + k] + claw.v[4 + (k + 1) % 4] - 2 * core) @ np.array((.75, -.25, .6)))
        for q in range(8 + 2 * k, 24, 8):
            claw.tag[q] = claw.tag[q + 1] = 'claw_edge'
        claw.tag[24 + 4 + k] = 'claw_edge'
        out.append(claw)
    return out


def slits(skin):
    """Decals for the left forearm, laid on the finished arm."""
    out = []
    # Glowing slits on the outside of the forearm, and two dark tears on the upper arm
    def slit(name, a, b, w, toward, tags=('void', 'glow_dim', 'glow')):
        a, b, d = np.array(a, float), np.array(b, float), np.array(toward, float)
        s = np.cross(b - a, d)
        s = s / np.linalg.norm(s)
        for j, (t, k) in enumerate(zip(tags, (1, .66, .34))):
            c = (a + b) / 2
            h = (b - a) / 2 * (1 - .18 * j)
            out.append(decal(f'{name}{j}.L', [skin], [c - h, c - h * .2 + s * w * k, c + h * .35 + s * w * k * .8, c + h, c + h * .2 - s * w * k, c - h * .35 - s * w * k * .8], d, t, lift=1.2 + j * 1.0))
    slit('slit_a', (180, -112, 164), (174, -72, 190), 8, (-.68, .55, -.48))
    slit('slit_b', (200, -146, 122), (194, -96, 152), 8, (-.82, .42, -.38))
    # Torn skin on the front of the upper arm
    slit('slit_tear_a', (126, -140, 256), (146, -120, 226), 5, (-.1, 1, -.15), ('void',))
    slit('slit_tear_b', (136, -130, 262), (150, -120, 250), 3, (-.1, 1, -.15), ('void',))
    return out


def tatters():
    """Strands of the cloak and the smoke that leaves them."""
    o = []
    o.append(strand('plume', [(0, -96, 352, 20), (0, -62, 398, 22), (0, -38, 414, 13), (0, -10, 407, 10), (0, 14, 404, 11), (0, 33, 418, 11), (0, 54, 434, 5), (0, 80, 431, 0)],
                    fade('cloth', 'light', 'green', 'smoke_lit', 'green', 'smoke_lit'), ['chest', 'plume_1', 'plume_1', 'plume_2'], flat=.85, n=5))
    o.append(strand('back_tail', [(-6, -54, 336, 20), (-10, -12, 341, 13), (-14, 10, 347, 14), (-10, 24, 361, 8), (-6, 46, 356, 4.5), (-8, 62, 362, 5), (-12, 83, 372, 0)],
                    fade('cloth', 'light', 'green', 'smoke_lit'), ['chest', 'back_1', 'back_1', 'back_2'], flat=.9))
    o.append(strand('long', [(4, 80, 142, 34), (2, 130, 134, 24), (-8, 170, 131, 15), (-14, 204, 134, 14), (-6, 226, 147, 14), (6, 250, 151, 11), (6, 270, 142, 11), (-3, 286, 126, 6), (-5, 308, 124, 4.5), (3, 335, 136, 0)],
                    fade('mid', 'cloth', 'light', 'green', 'smoke_lit', 'light'), ['tail_2', 'tail_3', 'tail_3', 'long_1', 'long_1', 'long_2', 'long_2', 'long_3'], flat=.95, n=6))
    o.append(strand('fork', [(-10, 128, 124, 18), (-26, 160, 113, 13), (-34, 186, 110, 9), (-28, 219, 104, 0)], fade('cloth', 'mid'), ['tail_3', 'tail_3', 'long_1'], flat=.9))
    o.append(strand('upper', [(20, 72, 176, 26), (28, 106, 176, 15), (34, 138, 173, 9), (32, 154, 172, 7), (22, 171, 162, 0)], fade('mid', 'cloth', 'light'), ['tail_1', 'tail_2'], flat=.8))
    o.append(strand('under', [(-6, -4, 130, 24), (-10, 8, 98, 14), (-6, 18, 76, 9), (6, 26, 57, 8), (8, 44, 53, 4.5), (4, 57, 51, 4), (10, 72, 31, 0)], fade('cloth', 'light', 'cloth', 'light', 'cloth'), ['tail_1', 'under_1', 'under_1', 'under_2'], flat=.9))
    o.append(strand('front_edge', [(24, -4, 160, 26), (28, -15, 126, 13), (22, -24, 105, 8), (26, -14, 76, 0)], fade('mid', 'cloth', 'light'), 'tail_1', flat=1))
    L = []
    L.append(strand('side.L', [(42, -128, 298, 18), (70, -98, 300, 14), (90, -74, 304, 9), (88, -54, 306, 7), (82, -42, 304, 5), (91, -24, 312, 0)], fade('dark', 'mid', 'cloth'), ['chest', 'side_1.L', 'side_1.L', 'side_2.L'], flat=1))
    L.append(strand('mid.L', [(50, 0, 252, 28), (54, 40, 248, 20), (68, 78, 257, 14), (66, 100, 250, 9), (66, 118, 238, 0)], fade('mid', 'cloth', 'light', 'cloth'), ['hips', 'mid_1.L', 'mid_1.L', 'mid_2.L'], flat=.8))
    L.append(strand('low.L', [(54, 66, 118, 28), (60, 102, 92, 18), (68, 138, 87, 11), (70, 164, 70, 11), (72, 186, 56, 8), (74, 204, 55, 5), (76, 224, 66, 0)], fade('cloth', 'light', 'cloth', 'light'), ['tail_2', 'low_1.L', 'low_1.L', 'low_2.L'], flat=.8))
    L.append(strand('rag.L', [(34, 42, 112, 20), (38, 64, 86, 13), (44, 90, 67, 9), (48, 106, 50, 8), (45, 122, 45, 4), (40, 141, 36, 0)], fade('mid', 'cloth', 'light', 'mid'), ['tail_2', 'rag_1.L', 'rag_1.L', 'rag_2.L'], flat=.9))
    L.append(strand('fin.L', [(44, -20, 196, 24), (56, 20, 170, 18), (70, 38, 162, 13), (82, 54, 156, 9), (84, 72, 148, 6), (93, 92, 140, 0)], fade('cloth', 'cloth', 'light', 'cloth'), ['tail_1', 'fin_1.L', 'fin_1.L', 'fin_2.L'], flat=.9))
    L.append(strand('front_rag.L', [(52, -166, 262, 16), (74, -149, 215, 11), (84, -138, 197, 6), (84, -118, 188, 0)], fade('mid', 'cloth'), ['chest', 'front_rag_1.L', 'front_rag_2.L'], flat=.8))
    # Smaller torn strips that break up the smooth sides
    L.append(strand('strip_a.L', [(30, -34, 334, 14), (35, -2, 325, 10), (36, 22, 319, 6), (38, 44, 316, 0)], fade('mid', 'light', 'green'), 'hips', flat=.8))
    L.append(strand('strip_b.L', [(38, -6, 300, 14), (43, 26, 296, 10), (44, 50, 289, 7), (47, 68, 283, 0)], fade('cloth', 'light', 'green'), 'hips', flat=.8))
    L.append(strand('strip_c.L', [(54, 48, 236, 14), (62, 88, 238, 9), (64, 114, 232, 6), (68, 138, 230, 0)], fade('cloth', 'mid', 'light'), ['tail_1', 'mid_1.L', 'mid_2.L'], flat=.8))
    L.append(strand('strip_d.L', [(56, 60, 176, 14), (64, 96, 160, 10), (66, 124, 146, 6), (62, 150, 142, 0)], fade('mid', 'cloth', 'light'), 'tail_2', flat=.8))
    L.append(strand('strip_e.L', [(50, 0, 214, 13), (62, 6, 180, 10), (64, 14, 150, 6), (60, 10, 122, 0)], fade('cloth', 'light', 'cloth'), 'tail_1', flat=.8))
    return o + L + [mirror(p) for p in L]


def folds(core):
    """Long raised folds that run down the cloak and end as torn points past its hem."""
    v = core.v.reshape(-1, 3)
    o = []
    for n, (k, a, b, w) in enumerate([(1, 5, 9, 9), (2, 4, 8, 10), (4, 4, 9, 10), (5, 5, 9, 9), (8, 5, 8, 9), (10, 6, 9, 9), (12, 5, 9, 10)]):
        P = [v[i * 14 + k] for i in range(a, b)]
        c = [np.array((0, y, z), float) for y, z in ((250, 0),) * 0] or [v[i * 14:(i + 1) * 14].mean(0) for i in range(a, b)]
        P = [p + (q - p) * .17 for p, q in zip(P, c)]
        tip = P[-1] + (P[-1] - P[-2]) * .9
        path = [(*p, w * f) for p, f in zip(P, (.5, 1, 1, .8, .6))] + [(*tip, 0)]
        W = [core.w[i * 14 + k] for i in range(a, b)]
        o.append(strand(f'fold_{n}', path, ('cloth', 'light', 'mid')[n % 3], W, flat=1.1, seed=n))
    return o


def smoke():
    o = []
    o.append(strand('smoke_hood', [(8, -242, 366, 10), (20, -222, 380, 8), (32, -204, 384, 6), (34, -194, 384, 5), (30, -184, 397, 0)], 'smoke', 'head', flat=.9))
    o.append(strand('smoke_back', [(10, 0, 300, 16), (16, 34, 296, 11), (16, 58, 291, 8), (12, 78, 301, 6), (14, 94, 305, 4), (10, 110, 298, 0)], 'smoke', 'hips'))
    L = []
    L.append(strand('smoke_mid.L', [(66, 96, 246, 10), (76, 130, 239, 12), (90, 154, 250, 12), (96, 164, 272, 9), (90, 186, 279, 4), (84, 208, 270, 0)], 'smoke', 'mid_2.L', flat=.9))
    L.append(strand('smoke_low.L', [(68, 146, 72, 12), (74, 180, 52, 10), (80, 212, 57, 11), (84, 230, 72, 7), (80, 256, 72, 5), (76, 284, 56, 0)], 'smoke', 'low_2.L', flat=.9))
    o += L + [mirror(p) for p in L]
    o.append(strand('smoke_fork', [(-28, 196, 104, 7), (-32, 218, 101, 6), (-28, 238, 110, 5), (-30, 260, 102, 0)], 'smoke', 'long_1'))
    # Loose flecks
    for i, (x, y, z, h, b) in enumerate([(0, 3, 439, 9, 'plume_2'), (100, -100, 396, 8, 'chest'), (-100, -100, 404, 8, 'chest'), (200, -40, 240, 12, 'forearm.L'), (-200, -40, 240, 12, 'forearm.R'), (98, 60, 160, 7, 'tail_1'), (-98, 60, 150, 7, 'tail_1')]):
        o.append(hull(f'fleck_{i}', [(x, y - h * .8, z - h * .6), (x, y + h * .9, z + h * .6), (x + 3, y - 1, z + h * .4), (x - 3, y + 1, z - h * .4), (x, y + 2, z + h * .5), (x, y - 2, z - h * .5)], 'smoke', b))
    return o


def glows(on):
    """Dim green swirls on the cloth, and the light between the ribs."""
    o = []
    for s, L in ((1, '.L'), (-1, '.R')):
        for i, y in enumerate((-50, -28, -6)):
            pts = [(s * 50, y - 5, 276), (s * 50, y + 4, 272), (s * 50, y + 1, 250), (s * 50, y - 6, 236), (s * 50, y - 11, 252)]
            o.append(decal(f'rib_light_{i}{L}', on, pts, (-s, 0, 0), 'glow_dim', lift=1.5))
        o.append(ribbon('back_glow' + L, on, [(s * 13, 26, 270, .5), (s * 20, 38, 260, 3.5), (s * 13, 50, 250, 3), (s * 21, 64, 240, 3.5), (s * 12, 80, 230, .5)], (0, -.6, -.8), (1, 0, 0), 'glow_dim'))
        o.append(ribbon('swirl' + L, on, [(s * 40, 18, 224, .5), (s * 40, 32, 224, 3), (s * 40, 44, 214, 3.5), (s * 40, 46, 199, .5)], (-s, 0, 0), (0, .55, .83), 'glow_dim'))
    o.append(ribbon('belly_glow_a', on, [(-37, -30, 200, .5), (-31, -18, 200, 3), (-23, -5, 200, .5)], (0, .25, 1), (1, .4, 0), 'glow_dim'))
    o.append(ribbon('belly_glow_b', on, [(23, -32, 200, .5), (23, -14, 200, 3.5), (12, 2, 200, 4), (-3, 10, 200, 3), (-14, 14, 200, .5)], (0, .25, 1), (.7, .7, 0), 'glow_dim'))
    return o


def build(snap='build/snap.json'):
    left = arm()
    core = body()
    parts = core + ribs() + cloak() + drapery() + hood() + skull() + left + [mirror(p) for p in left] + tatters() + folds(core[0]) + smoke()
    if snap and os.path.exists(snap):       # small corrections found by snap_outline.py
        S = json.load(open(snap))
        for p in parts:
            if p.name in S and len(S[p.name]) == len(p.v):
                p.v = p.v + np.array(S[p.name])
    by = {p.name: p for p in parts}
    cuts = slits(by['arm.L'])
    return parts + glows([by['body']]) + cuts + [mirror(p) for p in cuts]
