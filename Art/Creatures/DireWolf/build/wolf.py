"""Humanoid dire wolf: every number is read off the reference sheet (front, side and back views), in u. See kit.py for units."""
import json
import os

import numpy as np
from kit import Part, V, fur, hull, loft, mirror, poly, tube, unit

SCALE = 2.0 / 460.0     # the mane peak is 460 u above the ground and the wolf stands 2.0 m tall

JOINTS = {
    'root': ((0, 60, 0), (0, 60, 40), None),
    'hips': ((0, 92, 255), (0, 62, 292), 'root'),
    'spine': ((0, 62, 292), (0, 0, 335), 'hips'),
    'chest': ((0, 0, 335), (0, -100, 365), 'spine'),
    'neck': ((0, -100, 365), (0, -190, 360), 'chest'),
    'head': ((0, -190, 360), (0, -300, 310), 'neck'),
    'jaw': ((0, -212, 305), (0, -290, 275), 'head'),
    'ear.L': ((48, -200, 390), (73, -188, 441), 'head'),
    'shoulder.L': ((35, -60, 370), (108, -65, 350), 'chest'),
    'upper_arm.L': ((108, -65, 350), (168, -66, 256), 'shoulder.L'),
    'forearm.L': ((168, -66, 256), (205, -142, 140), 'upper_arm.L'),
    'hand.L': ((205, -142, 140), (222, -181, 92), 'forearm.L'),
    'tail_1': ((0, 135, 262), (0, 178, 230), 'hips'),
    'tail_2': ((0, 178, 230), (0, 210, 193), 'tail_1'),
    'tail_3': ((0, 210, 193), (0, 250, 162), 'tail_2'),
    'tail_4': ((0, 250, 162), (0, 333, 152), 'tail_3'),
    'skirt_front': ((0, 35, 225), (0, 42, 100), 'hips'),
    'skirt_back': ((0, 145, 260), (0, 168, 140), 'hips'),
    'skirt.L': ((72, 85, 240), (108, 108, 185), 'hips'),
    'skirt.R': ((-72, 60, 240), (-108, 15, 185), 'hips'),
}
FINGERS = {     # base, first joint, second joint, claw tip, radius
    # Read from the front and the side view; where the two disagree on a height, the middle of both
    'index': ((201, -205, 98), (201, -227, 68), (187, -232, 41), (168, -231, 20), 9.8),
    'middle': ((213, -191, 94), (223, -207, 57), (214, -207, 27), (197, -197, 3), 9.8),
    'ring': ((225, -173, 91), (235, -181, 54), (231, -174, 28), (223, -160, 11), 9.3),
    'pinky': ((234, -157, 91), (246, -154, 62), (243, -142, 37), (235, -125, 21), 8.7),
    'thumb': ((175, -153, 126), (156, -164, 105), (151, -170, 87), (156, -164, 67), 10),
}
for f, (a, b, c, d, r) in FINGERS.items():
    JOINTS[f + '_1.L'] = (a, b, 'hand.L')
    JOINTS[f + '_2.L'] = (b, d, f + '_1.L')
LEG = {         # hip, knee, hock, ankle, toe; the left leg is back and the right leg is forward, as in the side view
    'L': ((62, 100, 235), (98, 98, 130), (80, 186, 95), (96, 176, 24), (118, 135, 10)),
    'R': ((-62, 62, 235), (-98, 2, 134), (-80, 58, 78), (-96, 24, 22), (-118, -18, 10)),
}
for s, (a, b, c, d, e) in LEG.items():
    JOINTS['thigh.' + s] = (a, b, 'hips')
    JOINTS['shin.' + s] = (b, c, 'thigh.' + s)
    JOINTS['foot.' + s] = (c, d, 'shin.' + s)
    JOINTS['toes.' + s] = (d, e, 'foot.' + s)
for b, (h, t, p) in list(JOINTS.items()):
    if b.endswith('.L') and b[:-2] + '.R' not in JOINTS:
        q = lambda v: (-v[0], v[1], v[2])
        JOINTS[b[:-2] + '.R'] = (q(h), q(t), p[:-2] + '.R' if p.endswith('.L') else p)


def torso():
    def tag(i, k):
        # column 0..11 runs from the wolf's left over the back to the right, then along the belly
        return 'grey' if k < 6 else ('grey' if k in (6, 11) else 'pale')
    rings = [   # centre, half width, half depth, weights, axis along the body
        ((0, 98, 240), 62, 52, 'hips', (0, -.35, .94)),
        ((0, 73, 269), 63, 54, {'hips': .7, 'spine': .3}, (0, -.48, .87)),
        ((0, 38, 296), 80, 62, 'spine', (0, -.66, .75)),
        ((0, -4, 322), 102, 75, {'spine': .5, 'chest': .5}, (0, -.78, .62)),
        ((0, -40, 343), 104, 82, 'chest', (0, -.88, .47)),
        ((0, -80, 350), 92, 77, 'chest', (0, -.95, .3)),
        ((0, -122, 348), 66, 66, {'chest': .5, 'neck': .5}, (0, -1, .1)),
        ((0, -168, 350), 50, 58, 'neck', (0, -1, -.1)),
        ((0, -195, 350), 40, 48, 'head', (0, -1, -.1)),
    ]
    return tube('body', rings, (1, 0, 0), lambda i, k: ('mane' if i >= 5 else tag(i, k)), n=12, jitter=.03, seed=4, stagger=.2)


def chest():
    """Breast muscles: hidden under the head in the stand, in full view when the wolf rears up."""
    out = []
    for s in (1, -1):
        L = '.L' if s > 0 else '.R'
        m = lambda q: [(s * a, b, c) for a, b, c in q]
        out.append(hull('pec' + L, m([(3, -118, 286), (3, -58, 264), (54, -112, 299), (76, -72, 292), (62, -34, 276), (30, -34, 262), (32, -82, 263), (54, -70, 274), (30, -70, 300)]), 'pale', 'chest'))
    return out


def mane():
    # Dark V down the back: a cloak of fur lying just above the skin, wide at the shoulders and ending in a point.
    spine = [((-190, 392), 34, 'neck'), ((-160, 412), 40, 'neck'), ((-104, 436), 46, 'chest'), ((-40, 442), 49, 'chest'), ((20, 420), 48, 'chest'),
             ((62, 382), 42, 'spine'), ((88, 349), 24, 'spine'), ((104, 326), 17, 'spine'), ((126, 296), 1, 'spine')]
    vs, fs, ws = [], [], []
    for i, ((y, z), w, b) in enumerate(spine):
        k = 4 if i % 2 else -4
        for x, dy, dz in ((-w, k, -24), (-w * .5, -k, -8), (0, 0, 0), (w * .5, -k, -8), (w, k, -24), (0, -10, -34)):
            vs.append((x, y + dy, z + dz * min(1, w / 30)))
            ws.append({b: 1.0})
    for i in range(len(spine) - 1):
        for k in range(6):
            a, b, c, d = 6 * i + k, 6 * i + (k + 1) % 6, 6 * i + 6 + (k + 1) % 6, 6 * i + 6 + k
            fs += [(a, b, c), (a, c, d)] if k in (0, 2, 4) else [(a, b, d), (b, c, d)]
    for r, o in ((0, 1), (len(spine) - 1, -1)):
        fs += [(6 * r + 5, 6 * r + k + 1, 6 * r + k)[::o] for k in range(4)]
    out = [Part('mane_back', vs, fs, ['mane'] * len(fs), ws)]
    # Ridge down the spine. Each tuft runs from the notch before it to its own tip (side view outline).
    ridge = [((-190, 392), (-151, 431), 24), ((-168, 410), (-105, 454), 28), ((-125, 428), (-39, 460), 31),
             ((-62, 440), (30, 435), 32), ((-12, 424), (75, 391), 32), ((40, 396), (93, 353), 22), ((66, 368), (121, 302), 14)]
    for i, (a, b, w) in enumerate(ridge):
        out.append(fur(f'mane_{i}', (0, *a), (0, *b), w, (0, .25, 1), 'mane', 'neck' if i < 2 else ('chest' if i < 5 else 'spine'),
                       up=2, under=34, drop=9 if i > 1 else 15, at=.42))
    # Second row either side of the ridge: the two lower points in the front and back views.
    for s in (1, -1):
        for i, (r, t, w, b) in enumerate([
                ((26, -128, 412), (41, -62, 446), 14, 'chest'), ((36, -80, 418), (52, -8, 412), 22, 'chest'),
                ((30, -10, 408), (36, 52, 372), 18, 'chest'), ((36, -178, 388), (62, -104, 408), 24, 'neck'),
                ((40, -180, 364), (74, -98, 374), 26, 'neck'), ((42, -180, 336), (72, -106, 332), 26, 'neck'),
                ((34, -182, 312), (56, -112, 292), 24, 'neck')]):
            out.append(fur(f'mane_side_{i}{s}', (s * r[0], *r[1:]), (s * t[0], *t[1:]), w, (s * .8, 0, .6 if i < 4 else 0), 'mane', b,
                           up=9, under=20, drop=2))
        # Chest ruff under the neck.
        for i, (r, t, w) in enumerate([((6, -196, 300), (7, -148, 264), 9), ((10, -172, 294), (11, -121, 260), 11),
                                       ((14, -150, 290), (16, -99, 261), 13)]):
            out.append(fur(f'ruff_{i}{s}', (s * r[0], *r[1:]), (s * t[0], *t[1:]), w, (0, -.5, -.85), lambda c, n_: 'grey' if n_[1] < -.45 else 'mane', 'neck', up=6, under=22, drop=0))
    return out


def head():
    P = dict(       # wolf's left half; x and z from the front view, y and z from the side view
        top=(0, -210, 411), topS=(26, -210, 405), fore=(0, -246, 383), foreS=(25, -245, 375),
        brow0=(0, -272, 357), brow1=(8, -271, 359), glab0=(0, -274, 346), glab1=(9, -267.5, 347), browO=(47, -228, 363), earF=(44, -212, 386),
        eyeI=(14, -263, 337), eyeU=(33, -243.5, 338), brg0=(0, -273, 340), brg1=(10, -270, 339), brgS=(19, -262, 331),
        cheek=(39, -240, 327), temple=(56, -209, 345), tip0=(0, -304, 317), tip1=(9, -303, 315), tipS=(15, -301, 307),
        lipF0=(0, -302, 284), lipF=(13, -299, 284), lipS=(22, -281, 284), lipM=(28, -256, 301), corner=(34, -232, 303),
        jowl=(47, -205, 312), under=(38, -190, 296), under0=(0, -190, 294), side=(58, -188, 338), sideU=(56, -186, 372),
        backU=(40, -182, 402), back0=(0, -180, 408), roof0=(0, -262, 303))
    names = list(P)
    half = [
        ('top topS foreS fore', 'grey'), ('fore foreS brow1 brow0', 'grey'), ('foreS browO glab1 brow1', 'light'), ('foreS earF browO', 'grey'), ('topS earF foreS', 'grey'),
        ('brow0 brow1 glab1 glab0', 'dark'), ('glab0 glab1 brg1 brg0', 'dark'),
        ('glab1 browO eyeU eyeI', 'socket'), ('glab1 eyeI brg1', 'socket'),
        ('brg0 brg1 tip1 tip0', 'grey'), ('brg1 brgS tipS tip1', 'grey'), ('brg1 eyeI brgS', 'grey'),
        ('eyeI eyeU cheek brgS', 'grey'), ('eyeU browO temple cheek', 'light'),
        ('brgS cheek lipM', 'cream'), ('tipS brgS lipM lipS', 'cream'), ('tipS lipS lipF', 'cream'), ('tip0 tip1 tipS lipF lipF0', 'cream'),
        ('cheek corner lipM', 'light'), ('cheek temple jowl corner', 'light'), ('temple side jowl', 'cream'), ('browO sideU temple', 'grey'), ('temple sideU side', 'grey'),
        ('earF sideU browO', 'grey'), ('topS backU sideU earF', 'grey'), ('top back0 backU topS', 'grey'),
        ('jowl side under', 'cream'), ('corner jowl under', 'light'),
        ('lipF0 lipF lipS roof0', 'mouth'), ('roof0 lipS lipM', 'mouth'), ('roof0 lipM corner', 'mouth'), ('roof0 corner under under0', 'mouth'),
        ('back0 under0 under side sideU backU', 'mane')]
    vs, idx = [], {}
    for n in names:
        idx[n] = (len(vs), len(vs)) if P[n][0] == 0 else (len(vs), len(vs) + 1)
        vs.append(P[n])
        if P[n][0]:
            vs.append((-P[n][0], *P[n][1:]))
    fs, ts = [], []
    for f, t in half:
        a = f.split()
        fs.append([idx[n][0] for n in a][::-1])
        fs.append([idx[n][1] for n in a])
        ts += [t, t]
    out = [poly('head', vs, fs, ts, 'head')]
    # Nose
    out.append(hull('nose', [(s * a, b, c) for s in (1, -1) for a, b, c in
                             [(4, -322, 306), (7, -306, 316), (14.5, -302, 306), (12, -309, 300), (3, -311, 288), (5, -301, 289)]], lambda c, n_: 'nose_top' if n_[2] > .35 else 'nose', 'head'))
    # Lower jaw, closed; hinge at the jaw bone
    J = [(0, -298, 284.5), (12, -295, 284), (21, -279, 284.5), (27, -256, 299), (33, -231, 302), (38, -196, 297),
         (9, -290, 270), (14, -268, 271), (24, -228, 288), (28, -194, 285), (0, -292, 269), (0, -264, 271), (0, -228, 286), (0, -194, 283), (0, -196, 297), (0, -258, 292)]
    q = lambda i, s: i if J[i][0] == 0 else (i if s > 0 else len(J) + i)
    jf = [((0, 1, 6, 10), 'cream'), ((1, 2, 7, 6), 'cream'), ((2, 3, 7), 'light'), ((3, 4, 8, 7), 'light'), ((4, 5, 9, 8), 'light'),
          ((10, 6, 7, 11), 'cream'), ((11, 7, 8, 12), 'light'), ((12, 8, 9, 13), 'light'), ((13, 9, 5, 14), 'light'),
          ((0, 15, 2, 1), 'mouth'), ((15, 14, 5, 4, 3), 'mouth'), ((15, 3, 2), 'socket')]
    jv = J + [(-a, b, c) for a, b, c in J]
    out.append(poly('jaw', jv, [[q(i, 1) for i in f] for f, _ in jf] + [[q(i, -1) for i in f][::-1] for f, _ in jf], [t for _, t in jf] * 2, 'jaw'))
    out.append(hull('chin_tuft', [(9, -291, 273), (-9, -291, 273), (12, -266, 274), (-12, -266, 274), (0, -279, 257), (6, -268, 263), (-6, -268, 263), (0, -292, 268)], 'cream', 'jaw'))
    for s in (1, -1):
        L = '.L' if s > 0 else '.R'
        m = lambda pts: [(s * a, b, c) for a, b, c in pts]
        # The eye lies 1.5 u in front of the two flat faces of its socket
        sock = [np.array(P[k], float) for k in ('glab1', 'browO', 'eyeU', 'eyeI')]
        eye = []
        for x, z in ((36, 353), (24, 351), (17, 340.5), (29, 340)):
            ys = []
            for t in ((0, 1, 2), (0, 2, 3)):
                nrm = np.cross(sock[t[1]] - sock[t[0]], sock[t[2]] - sock[t[0]])
                ys.append(sock[t[0]][1] - (nrm[0] * (x - sock[t[0]][0]) + nrm[2] * (z - sock[t[0]][2])) / nrm[1])
            eye.append((x, min(ys) - 1.5, z))
        out.append(poly('eye' + L, m(eye), [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], 'eye', 'head'))
        # Dark line of the mouth, and the lower eyelid line, as inked in the drawing
        for nm, pts, th, bn in (('lip', [(0, -303.5, 284.5), (8, -302.5, 283.5), (15, -299, 283.3), (22.6, -281, 284), (28.6, -256, 301), (35, -231, 305)], 1.7, 'head'),):
            out.append(tube(nm + L, [((s * x, y, z), th, th, bn) for x, y, z in pts], (0, 0, 1), 'socket', n=4, jitter=0, seed=1, tip=(s * 41, -214, 313), tip_bone=bn))
        out.append(hull('fang' + L, m([(10, -291, 287), (14, -286, 287), (9, -286, 287), (11.5, -289, 274)]), 'fang', 'head'))
        # Heavy brow over the eye
        out.append(hull('brow' + L, m([(9, -272, 352), (13, -268, 347.5), (17, -266, 361), (30, -254, 356.5), (32, -247, 367), (51, -223, 368), (47, -228, 361), (28, -240, 368)]), 'light', 'head'))
        # Ears: a thick shell with a sunk inner face
        E = [(26, -216, 402), (44, -224, 386), (63, -182, 366), (73, -173, 394), (73, -188, 441), (38, -178, 398)]
        In = [(48, -219, 388), (62, -188, 374), (69, -180, 395), (70, -189, 432)]
        bot = [(53, -200, 386), (62, -186, 383), (65, -184, 396), (67, -188, 422)]
        ef = [((0, 1, 4), 'grey'), ((0, 4, 5), 'grey'), ((5, 4, 3), 'dark'), ((5, 3, 2), 'dark'), ((0, 5, 2, 1), 'grey'),
              ((1, 2, 7, 6), 'grey'), ((2, 3, 8, 7), 'grey'), ((3, 4, 9, 8), 'light'), ((4, 1, 6, 9), 'light'),
              ((6, 7, 11, 10), 'ear'), ((7, 8, 12, 11), 'ear'), ((8, 9, 13, 12), 'ear'), ((9, 6, 10, 13), 'ear'), ((10, 11, 12, 13), 'ear')]
        out.append(poly('ear' + L, m(E + In + bot), [f if s > 0 else f[::-1] for f, _ in ef], [t for _, t in ef], 'ear' + L))
        # Cheek ruff: one closed plate with a saw-tooth edge, tips and notches read from the front and side views
        I = [(44, -212, 372), (51, -211, 350), (45, -217, 329), (35, -217, 309), (23, -212, 295)]
        N = [(60, -182, 370), (69, -171, 349), (72, -170, 337), (63, -175, 317), (50, -184, 303), (34, -200, 291)]
        T = [(71, -160, 357), (81, -165, 341), (78, -157, 325), (64, -167, 305), (46, -191, 286)]
        B = [(40, -186, z) for z in (366, 348, 328, 309, 294)]
        cv, cf, ct = I + N + T + B, [], []
        col = ['grey', 'light', 'cream', 'cream', 'light']
        for i in range(5):
            i0, n0, n1, t, b0 = i, 5 + i, 6 + i, 11 + i, 16 + i
            fr = [(i0, n0, t), (i0, t, n1)] + ([(i0, n1, i0 + 1)] if i < 4 else [])
            bk = [(b0, t, n0), (b0, n1, t)] + ([(b0, b0 + 1, n1)] if i < 4 else [])
            cf += fr + bk
            ct += [col[i]] * len(fr) + ['dark'] * len(bk)
        cf += [(0, 16, 5), (4, 10, 20)] + [f for i in range(4) for f in ((i, i + 1, 17 + i), (i, 17 + i, 16 + i))]
        ct += ['grey'] * 10
        out.append(poly('cheek' + L, m(cv), [f if s > 0 else f[::-1] for f in cf], ct, 'head'))
    return out


def arm():
    """The wolf's left arm."""
    trap = hull('trap.L', [(34, -118, 408), (72, -92, 417), (97, -78, 398), (98, -48, 396), (74, -28, 404), (40, -10, 412), (60, -60, 340), (34, -60, 428)],
                'grey', {'chest': .6, 'shoulder.L': .4})
    a = tube('arm.L', [
        ((44, -60, 372), 40, 46, {'chest': .6, 'shoulder.L': .4}, (.9, 0, -.3)),
        ((94, -64, 350), 38, 44, 'shoulder.L', (.8, 0, -.55)),
        ((114, -66, 334), 36, 43, {'shoulder.L': .3, 'upper_arm.L': .7}, (.6, 0, -.8)),
        ((137, -62, 298), 30, 40, 'upper_arm.L'),
        ((159, -66, 262), 31, 38, {'upper_arm.L': .6, 'forearm.L': .4}, (.4, -.1, -.9)),
        ((179, -74, 218), 36, 43, 'forearm.L'),
        ((186, -92, 196), 30, 39, 'forearm.L'),
        ((194, -111, 171), 23, 30, 'forearm.L'),
        ((205, -142, 141), 19, 20, {'forearm.L': .5, 'hand.L': .5})], (1, 0, .4), lambda i, k: 'light' if k in (1, 2) and i in (3, 4, 5) else 'grey', n=7, jitter=.03, seed=9, stagger=.2)
    cuff = tube('cuff.L', [((194, -113, 171), 28, 35, 'forearm.L'), ((197, -121, 163), 27, 33, 'forearm.L'), ((198, -124, 160), 25, 31, 'forearm.L'), ((202, -136, 147), 25, 29, 'forearm.L'),
                 ((203, -139, 144), 26.5, 30, 'forearm.L'), ((206, -148, 135), 26.5, 29, 'forearm.L')],
                (1, 0, .4), lambda i, k: ('leather', 'strap')[i % 2], n=8, jitter=.02, seed=2)
    # Shoulder cap: a shield of muscle whose lower point overlaps the biceps, as the heavy line in the side view shows
    delt = hull('delt.L', [(100, -70, 397), (112, -106, 371), (106, -117, 338), (124, -103, 308), (165, -70, 291), (150, -34, 324), (124, -15, 362), (110, -44, 392),
                           (139, -72, 376), (153, -88, 338), (155, -54, 344), (80, -60, 345)], 'grey', {'shoulder.L': .6, 'upper_arm.L': .4})
    out = [trap, a, delt, cuff]
    for i, (r, t, w, n, b) in enumerate([
            ((80, -78, 392), (139, -64, 384), 34, (.3, 0, 1), 'shoulder.L'), ((104, -76, 374), (154, -62, 361), 36, (.7, 0, .7), 'shoulder.L'),
            ((178, -62, 214), (197, -58, 284), 15, (.3, 1, 0), 'forearm.L'), ((198, -74, 197), (215, -68, 259), 15, (.3, 1, 0), 'forearm.L'),
            ((180, -78, 196), (186, -14, 233), 17, (1, 0, .2), 'forearm.L'), ((183, -84, 194), (190, -24, 201), 14, (1, 0, .2), 'forearm.L')]):
        out.append(fur(f'arm_fur_{i}.L', r, t, w, n, 'grey', b, up=10, under=16, drop=0, at=.55))
    return out + muscles() + hand()


def muscles():
    """The masses that make the arm read as upper arm, elbow and forearm instead of one tube."""
    up, lo = {'upper_arm.L': .85, 'forearm.L': .15}, {'upper_arm.L': .15, 'forearm.L': .85}
    return [
        hull('biceps.L', [(123, -100, 330), (126, -113, 300), (150, -111, 288), (140, -117, 286), (160, -103, 258), (168, -84, 292), (150, -70, 316), (118, -84, 298), (146, -90, 254), (150, -60, 280)], 'light', up),
        hull('triceps.L', [(128, -26, 330), (150, -15, 306), (160, -12, 276), (168, -30, 262), (166, -48, 296), (140, -50, 320), (136, -40, 286)], 'grey', up),
        # Forearm: starts above the elbow on the outside, crosses to the front and narrows into the cuff
        hull('forearm_mass.L', [(172, -82, 282), (152, -108, 246), (178, -122, 232), (204, -108, 232), (160, -122, 214), (186, -137, 188), (207, -126, 180), (212, -96, 208), (176, -116, 178), (196, -80, 262), (178, -70, 210)],
             lambda c, n_: 'light' if n_[1] < -.4 and n_[0] < .5 else 'grey', lo)]


def hand():
    """One skin from wrist to knuckles with a ridge running into each finger; fingers of two boxed bones; a hooked claw on each."""
    N = [FINGERS[f] for f in ('index', 'middle', 'ring', 'pinky')]
    K = [np.array(f[0], float) for f in N]
    across = unit(K[3] - K[0])
    wrist = V(205, -141, 141)
    along = unit((K[1] + K[2]) / 2 - wrist)
    palm = np.cross(across, along)
    palm = unit(palm * np.sign(palm[1]))
    back = -palm
    # Columns: index edge, then ridge and valley in turn over the back of the hand, little finger edge, then four across the palm
    def oval(c, w, h, relief):
        ang = [np.pi - np.pi * k / 8 for k in range(9)] + [-np.pi * k / 5 for k in range(1, 5)]
        return [c + across * w * np.cos(a) + back * (h * np.sin(a) + (relief * (1 if k % 2 else -1) if 0 < k < 8 else 0)) for k, a in enumerate(ang)]
    r = 10.5
    knuck = [K[0] - across * r]
    for i in range(4):
        knuck.append(K[i] + back * r * .78)
        if i < 3:
            knuck.append((K[i] + K[i + 1]) / 2 + back * r * .15 + along * 3)
    knuck += [K[3] + across * r * .9] + [K[i] + palm * r * .85 for i in (3, 2, 1, 0)]
    out = [loft('palm.L', [oval(wrist, 20, 19, 0), oval(wrist * .58 + (K[1] + K[2]) / 2 * .42, 29, 15, 1.6), knuck], [{'forearm.L': .3, 'hand.L': .7}, 'hand.L', 'hand.L'],
                lambda i, k: 'grey' if k < 8 else 'pad' if i else 'dark', tip=(K[1] + K[2]) / 2 + along * 5)]
    for f, (a, b, c, d, r) in FINGERS.items():
        a, b, c, d = (np.array(x, float) for x in (a, b, c, d))
        b1, b2 = f + '_1.L', f + '_2.L'
        u1, u2, u3 = unit(b - a), unit(c - b), unit(d - c)
        side = across if f != 'thumb' else unit(np.cross(u1, u2 + V(0, 0, -.01)))
        out_ = lambda t: unit(-(unit(c - b) - u1) + 1e-6)     # the outside of the bend
        if f == 'thumb':
            side = unit(np.cross(u1, u3))
            rings = [((189, -146, 137), 15, 15, 'hand.L'), (a, 11.5, 13, {'hand.L': .5, b1: .5}), ((a + b) / 2, 9.4, 10.5, b1), (b, 9.6, 10.2, {b1: .5, b2: .5}), (b + u2 * 4, 8, 8.8, b2)]
            claw = [(b + u2 * 1, 7, 8.2, b2), (c - u1 * -1.5, 5.2, 6, b2)]
        else:
            rings = [(a - u1 * 7 + palm * 3, r * .6, r * .5, 'hand.L'), (a + u1 * 1, r * 1.0, r * 1.06, {'hand.L': .5, b1: .5}), (a * .5 + b * .5, r * .84, r * .86, b1),
                     (b, r * .98, r * 1.04, {b1: .5, b2: .5}), (b * .5 + c * .5, r * .78, r * .82, b2), (c, r * .62, r * .66, b2)]
            claw = [(c - u2 * 1.5, r * .64, r * .68, b2), (c * .55 + d * .45 + out_(0) * 3, r * .46, r * .56, b2)]
        # Six sides with a flat top, as the drawn fingers have a lit front plane and a darker side
        out.append(tube(f + '.L', rings, side, 'light', n=6, jitter=0, seed=3, spin=0))
        out.append(tube(f + '_claw.L', claw, side, 'claw_light', n=5, jitter=0, seed=3, tip=d, tip_bone=b2))
    return out


def leg(side):
    s = 1 if side == 'L' else -1
    B = lambda n: f'{n}.{side}'
    if side == 'L':
        R = [((44, 98, 214), 34, 38), ((73, 107, 184), 36, 42), ((87, 104, 161), 36, 40), ((97, 99, 137), 36, 37), ((92, 122, 113), 32, 31), ((86, 152, 108), 27, 26),
             ((79, 183, 95), 22, 26), ((85, 182, 60), 21, 21), ((96, 178, 28), 25, 25)]
        dy, hz = 0, 0
        ax = {3: (0, .35, -.9), 4: (0, .95, -.35), 6: (0, .7, -.7), 8: (.1, -.1, -1)}
    else:
        R = [((44, 76, 206), 32, 30), ((71, 42, 188), 34, 30), ((87, 13, 164), 36, 37), ((97, 4, 141), 36, 37), ((92, 18, 117), 32, 27), ((86, 38, 100), 25, 22),
             ((79, 58, 76), 22, 24), ((85, 42, 48), 21, 20), ((96, 25, 24), 25, 24)]
        dy, hz = -154, 0
        ax = {3: (0, .2, -.95), 4: (0, .7, -.7), 6: (0, .1, -1), 8: (.1, -.3, -.95)}
    bones = ['hips', B('thigh'), B('thigh'), {B('thigh'): .5, B('shin'): .5}, B('shin'), B('shin'), {B('shin'): .5, B('foot'): .5}, B('foot'), {B('foot'): .6, B('toes'): .4}]
    rings = []
    for i, ((c, a, b), bn) in enumerate(zip(R, bones)):
        r = [(s * c[0], c[1], c[2]), a, b * 1.07, bn]     # an eight-sided ring is 8% narrower than its radius says
        if i in ax:
            r.append((s * ax[i][0], *ax[i][1:]))
        rings.append(tuple(r))
    kx, kz = (0, 0) if side == 'L' else (-97, 4)
    hx, hz = (0, 0) if side == 'L' else (-125, -18)
    KNEE = (5, 6) if side == 'L' else (5, 6)     # the two columns that face forward: the kneecap is a lit plane, as drawn
    out = [tube(B('leg'), rings, (1, 0, 0), lambda i, k: 'light' if i in (2, 3) and k in KNEE else 'grey', n=8, jitter=.03, seed=12, stagger=.16)]
    at = lambda x, y, z: (s * x, y + dy, z)
    out.append(hull(B('hock'), [(s * x, y + hx, z + hz) for x, y, z in [(68, 190, 108), (89, 190, 108), (78, 201, 111), (79, 208, 100), (69, 198, 78), (89, 198, 78), (78, 176, 94)]],
                    'grey', {B('shin'): .4, B('foot'): .6}))
    # Paw: one wedge from the heel over the instep to the toe joints, and three toes that grow out of its front edge
    TOES = [((101, 125, 14), (107, 104, 0)), ((123, 143, 13), (137, 119, 0)), ((139, 165, 13), (159, 149, 0))]
    paw = [(78, 199, 4), (76, 199, 28), (110, 201, 4), (113, 197, 28), (80, 158, 44), (117, 172, 44)]
    toes, up = [], V(0, 0, 1)
    for c, t in TOES:
        c, t = np.array(c, float), np.array(t, float)
        d = unit((t - c) * [1, 1, 0])
        n = V(-d[1], d[0], 0)
        toes.append((c, t, d, n))
        paw += [c - d * 13 + n * q * 8 + up * h for q in (1, -1) for h in (13, -10)]
    out.append(hull(B('foot'), [at(*p) for p in paw], 'grey', {B('foot'): .45, B('toes'): .55}))
    out.append(hull(B('pad_0'), [at(103 + 15 * np.cos(q) * k, 170 + 15 * np.sin(q) * k, z) for q in np.arange(6) * np.pi / 3 for k, z in ((1, 6), (.85, 1.5))], 'pad', {B('foot'): .4, B('toes'): .6}))
    for i, (c, t, d, n) in enumerate(toes):
        F = lambda q: at(*q)
        side_ = (s * n[0], n[1], 0)
        # Toe: rises to a joint, then drops to the claw; flat top, straight sides
        out.append(tube(B(f'toe_{i}'), [(F(c - d * 24 + up * 3), 7.5, 9, B('toes')), (F(c - d * 9 + up * 4), 10.8, 14.5, B('toes')), (F(c + d * 2 + up * 0), 10, 11.5, B('toes')),
                                        (F(c + d * 8 - up * 3), 7, 7, B('toes'))], side_, 'light', n=6, jitter=0, seed=1, spin=0))
        out.append(hull(B(f'pad_{i + 1}'), [at(*(c - d * 4 + d * 6.5 * np.cos(q) * k + n * 6.5 * np.sin(q) * k + up * (z - c[2]))) for q in np.arange(6) * np.pi / 3 for k, z in ((1, 5), (.8, 1))], 'pad', B('toes')))
        out.append(tube(B(f'claw_{i}'), [(F(c + d * 4 + up * 4), 6, 7, B('toes')), (F(c * .5 + t * .5 + d * 2 + up * 5), 4.2, 5.2, B('toes'))],
                        side_, 'claw', n=5, jitter=0, seed=1, tip=F(t), tip_bone=B('toes')))
    return out


def tail():
    def tag(i, k):
        return 'grey' if i < 2 else 'dark'
    out = [tube('tail', [((0, 128, 268), 13, 14, 'hips'), ((0, 173, 245), 17, 23, 'tail_1'), ((0, 210, 194), 25, 26, {'tail_2': .5, 'tail_3': .5}),
                         ((0, 246, 163), 29, 29, {'tail_3': .5, 'tail_4': .5}), ((0, 292, 146), 20, 18, 'tail_4')], (1, 0, 0), tag, n=8, jitter=.03, seed=6, tip=(0, 333, 152))]
    for i, (r, t, w, n) in enumerate([((0, 225, 200), (0, 281, 179), 16, (0, .5, 1)), ((0, 192, 185), (0, 213, 142), 12, (0, -1, -.4)), ((0, 235, 145), (0, 277, 120), 14, (0, -.4, -1))]):
        out.append(fur(f'tail_fur_{i}', r, t, w, n, 'dark', 'tail_3' if i < 2 else 'tail_4', up=3, under=10, drop=1))
    for s in (1, -1):
        for i, (r, t, b) in enumerate([((12, 190, 212), (31, 226, 168), 'tail_3'), ((16, 236, 172), (35, 270, 150), 'tail_4'), ((10, 275, 155), (22, 312, 146), 'tail_4')]):
            out.append(fur(f'tail_side_{i}{s}', (s * r[0], *r[1:]), (s * t[0], *t[1:]), 11, (s, 0, .2), 'dark', b, up=3, under=8, drop=1))
    return out


def skirt():
    # Hem corners, once around from the front flap over the wolf's left to the back and home over the right: (x, y, z, bone)
    F, L, K, R = 'skirt_front', 'skirt.L', 'skirt_back', 'skirt.R'
    hem = [(-3, 40, 84, F), (10, 41, 104, F), (20, 42, 127, F), (33, 46, 106, F), (40, 50, 166, F), (52, 50, 153, L), (58, 54, 184, L), (76, 57, 177, L),
           (78, 66, 205, L), (116, 107, 185, L), (103, 130, 209, L), (96, 149, 172, L), (82, 156, 184, K), (77, 168, 146, K), (62, 172, 158, K), (47, 173, 127, K), (32, 173, 142, K),
           (0, 174, 122, K), (-32, 173, 142, K), (-47, 173, 127, K), (-62, 170, 158, K), (-77, 160, 146, K), (-82, 140, 184, K), (-96, 112, 172, R), (-103, 60, 205, R), (-116, -3, 193, R),
           (-78, -12, 204, R), (-76, -20, 179, R), (-58, -14, 185, R), (-52, 2, 154, R), (-40, 16, 164, F), (-30, 45, 107, F), (-18, 42, 127, F)]
    n = len(hem)
    top, belt, mid = [], [], []
    for i, (x, y, z, b) in enumerate(hem):
        # The belt is a tilted oval: low at the front (y 26), high at the back (y 138)
        ang = np.arctan2(x / 95, (y - 92) / 75)
        bx, by = 72 * np.sin(ang), 82 + 56 * np.cos(ang)
        lift = (by - 26) / 112
        top.append((bx * 1.0, by - 2, 240 + 62 * lift + (3 if i % 2 else -3)))
        belt.append((bx * 1.03, by + 2, 226 + 60 * lift))
        m = .5
        mid.append((bx * 1.03 * (1 - m) + x * m + 2 * np.sign(x) * min(1, abs(x) / 40), (by * .7 + y * .3) if b == R and y < 30 else (by * (1 - m) + y * m - 85) * (1.16 if b == K else 1.08) + 85, (226 + 60 * lift) * (1 - m) + max(z, 180) * m + 4))
    cen = V(0, 85, 0)
    rows = [top, belt, mid, [h[:3] for h in hem]]
    verts, w = [], []
    for shell in (1.0, .93):        # outer and inner face of the cloth
        for j, row in enumerate(rows):
            for i, p in enumerate(row):
                p = np.array(p, float)
                q = cen + (p - cen) * V(shell, shell, 1)
                verts.append(q)
                b = hem[i][3]
                w.append({'hips': 1.0} if j < 2 else ({'hips': .5, b: .5} if j == 2 else {b: 1.0}))
    faces, tags = [], []
    id_ = lambda sh, j, i: sh * 4 * n + j * n + i % n
    for sh in (0, 1):
        for j in range(3):
            for i in range(n):
                a, b, c, d = id_(sh, j, i), id_(sh, j, i + 1), id_(sh, j + 1, i + 1), id_(sh, j + 1, i)
                t = [(a, b, c), (a, c, d)] if (i + j) % 2 else [(a, b, d), (b, c, d)]
                faces += [f[::-1] for f in t] if sh == 0 else t
                tags += ['cloth_dark' if sh or j == 0 else ('cloth' if i % 3 else 'cloth_light')] * 2
    for i in range(n):
        a, b, c, d = id_(0, 3, i), id_(0, 3, i + 1), id_(1, 3, i + 1), id_(1, 3, i)
        faces += [(a, c, b), (a, d, c)]
        a, b, c, d = id_(0, 0, i), id_(0, 0, i + 1), id_(1, 0, i + 1), id_(1, 0, i)
        faces += [(a, b, c), (a, c, d)]
        tags += ['cloth_dark'] * 4
    out = [Part('skirt', verts, faces, tags, w)]
    # Rope belt
    bv, bf, m = [], [], 16
    for i in range(m):
        t = 2 * np.pi * i / m
        bx, by = 75 * np.sin(t), 84 + 60 * np.cos(t)
        z = 232 + 60 * (by - 26) / 116
        o = V(np.sin(t), np.cos(t), 0)
        for r, h in ((3, 6), (3, -6), (-5, -6), (-5, 6)):
            bv.append(V(bx, by, z + h) + o * r)
    for i in range(m):
        for k in range(4):
            a, b, c, d = 4 * i + k, 4 * i + (k + 1) % 4, 4 * ((i + 1) % m) + (k + 1) % 4, 4 * ((i + 1) % m) + k
            bf += [(a, b, c), (a, c, d)]
    out.append(Part('belt', bv, bf, ['rope'] * len(bf), [{'hips': 1.0}] * len(bv)))
    out.append(hull('knot', [(30 + 10 * np.cos(a) * np.cos(b), 24 + 8 * np.sin(b), 218 + 10 * np.sin(a) * np.cos(b)) for a in np.arange(6) * np.pi / 3 for b in (-.8, 0, .8)], 'rope', 'hips'))
    for i, (x0, x1, z1) in enumerate([(28, 24, 149), (33, 40, 161)]):
        out.append(hull(f'cord_{i}', [(x0 + dx, y, 214) for dx in (-4, 4) for y in (22, 27)] + [(x1 + dx, y, z1 + dz) for dx, dz in ((-5, 2), (5, -2)) for y in (35, 40)], 'rope', {'hips': .4, 'skirt_front': .6}))
    return out


def build(snap='build/snap.json'):
    left = arm()
    parts = [torso()] + chest() + mane() + head() + left + [mirror(p) for p in left] + leg('L') + leg('R') + tail() + skirt()
    if snap and os.path.exists(snap):       # small corrections found by snap_outline.py
        S = json.load(open(snap))
        for p in parts:
            if p.name in S and len(S[p.name]) == len(p.v):
                p.v = p.v + np.array(S[p.name])
    for p in parts:
        p.v[:, 2] = np.maximum(p.v[:, 2], 0)        # the outline corrections must not push a foot into the floor
    return parts
