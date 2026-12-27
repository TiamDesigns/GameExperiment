"""Bramble Strider: every number is read off the sheet. Points are written in drawing coordinates, P(front x, row, side x), in u (see masks.py).

Two arms, four legs (TiamDesigns's choice on 2026-12-27). The front and side views each draw one pair of legs; the front pair takes the
forward leg of the side view and the rear pair takes the backward one, so both views still hold.
"""
import json
import os

import numpy as np
from kit import Part, V, as_w, hull, mirror, poly, tube, unit

AX, AY, GROUND = 534, 640, 1775
SCALE = 3.0 / 1705.0        # horn tips are 1705 u above the ground line and the creature stands 3.0 m tall


def P(xf, row, xs):
    return V(xf - AX, xs - AY, GROUND - row)


J = {
    'root': ((534, 1775, 640), (534, 1735, 640), None),
    'hips': ((534, 800, 670), (534, 715, 655), 'root'),
    'spine': ((534, 715, 655), (534, 610, 605), 'hips'),
    'chest': ((534, 610, 605), (534, 430, 460), 'spine'),
    'neck': ((534, 430, 420), (534, 340, 300), 'chest'),
    'head': ((534, 290, 245), (534, 150, 200), 'neck'),
    'shoulder.L': ((600, 430, 430), (695, 440, 436), 'chest'),
    'upper_arm.L': ((695, 440, 436), (792, 760, 418), 'shoulder.L'),
    'forearm.L': ((792, 760, 418), (876, 1040, 234), 'upper_arm.L'),
    'hand.L': ((876, 1040, 234), (893, 1115, 205), 'forearm.L'),
    'upper_arm.R': ((373, 440, 445), (276, 760, 474), 'shoulder.R'),
    'forearm.R': ((276, 760, 474), (192, 1040, 347), 'upper_arm.R'),
    'hand.R': ((192, 1040, 347), (175, 1115, 322), 'forearm.R'),
}
FINGERS = dict(     # base, knuckle, second knuckle, claw tip as (front x, row), then the four side x of the near and the far hand
    index=(((880, 1095), (892, 1200), (873, 1285), (812, 1345)), (185, 122, 124, 140), (300, 287, 297, 325), 16),
    middle=(((900, 1105), (941, 1195), (929, 1283), (870, 1385)), (208, 174, 178, 238), (328, 334, 351, 385), 17),
    ring=(((908, 1095), (916, 1195), (922, 1255), (900, 1322)), (230, 216, 227, 283), (352, 366, 384, 408), 16),
    thumb=(((862, 1055), (826, 1103), (806, 1155), (810, 1215)), (215, 182, 150, 126), (335, 308, 292, 282), 15))
for f, (pts, near, far, r) in FINGERS.items():
    for s, ys in (('.L', near), ('.R', far)):
        q = [((x if s == '.L' else 2 * AX - x), z, y) for (x, z), y in zip(pts, ys)]
        J[f + '_1' + s] = (q[0], q[1], 'hand' + s)
        J[f + '_2' + s] = (q[1], q[3], f + '_1' + s)
LEGY = dict(front=dict(hip=630, knee=446, ankle=434, foot=340, toe=258), rear=dict(hip=690, knee=735, ankle=992, foot=1000, toe=986))
LEGZ = dict(front=(1630, 1755), rear=(1565, 1735))
for n, y in LEGY.items():
    a, f = LEGZ[n]
    J[n + '_thigh.L'] = ((625, 800, y['hip']), (686, 1150, y['knee']), 'hips')
    J[n + '_shin.L'] = ((686, 1150, y['knee']), (710, a, y['ankle']), n + '_thigh.L')
    J[n + '_foot.L'] = ((710, a, y['ankle']), (765, f, y['foot']), n + '_shin.L')
    J[n + '_toes.L'] = ((765, f, y['foot']), (815, 1778, y['toe']), n + '_foot.L')
    J[n + '_spur.L'] = ((703, a + 10, y['ankle'] + 12), (684, a + (112 if n == 'front' else 90), 473 if n == 'front' else 1084), n + '_foot.L')
for b, (h, t, p) in list(J.items()):
    if b.endswith('.L') and b[:-2] + '.R' not in J:
        q = lambda v: (2 * AX - v[0], v[1], v[2])
        J[b[:-2] + '.R'] = (q(h), q(t), p[:-2] + '.R' if p.endswith('.L') else p)
JOINTS = {b: (P(*h), P(*t), p) for b, (h, t, p) in J.items()}


SEC = {     # cross sections, filling the box from -1 to 1. The uneven one gives limbs a front ridge, like a split branch
    6: [(1, -.15), (.25, -1), (-.62, -.8), (-1, .2), (-.3, 1), (.62, .82)],
    # Two grooves run down this one, at the front and at the outer side, like split wood
    10: [(1, -.2), (.5, -.85), (.3, -.5), (.12, -1), (-.62, -.8), (-1, .2), (-.3, 1), (.5, .9), (.62, .42), (.95, .25)],
    8: [(1, 0), (.68, -.72), (0, -1), (-.68, -.72), (-1, 0), (-.68, .72), (0, 1), (.68, .72)]}


def slabs(name, rows, tag, n=6, twist=.0, cap=(True, True)):
    """A limb or body as level slices: (row, front x0, front x1, side x0, side x1, bone). Its outline is right in both views by design."""
    vs, w, fs, ts = [], [], [], []
    T = tag if callable(tag) else (lambda i, k: tag)
    for i, (z, x0, x1, y0, y1, b) in enumerate(rows):
        sec = SEC[n]
        if n == 10:     # the grooves wander, open in the middle of the limb and close at its ends
            sec, u = [list(q) for q in sec], i / (len(rows) - 1)
            deep, w_ = max(0, np.sin(np.pi * u)) ** .5, .16 * np.sin(i * 2.1 + len(name))
            for q in (1, 2, 3):
                sec[q][0] += w_
            for g in (2, 8):
                sec[g] = list(np.array(sec[g]) * deep + (np.array(sec[g - 1]) + np.array(sec[g + 1])) / 2 * (1 - deep))
        for a, c in sec:
            a, c = a + (twist * c if i % 2 else 0), c
            vs.append(P((x0 + x1) / 2 + np.clip(a, -1, 1) * (x1 - x0) / 2, z, (y0 + y1) / 2 + c * (y1 - y0) / 2))
            w.append(as_w(b))
    for i in range(len(rows) - 1):
        for k in range(n):
            a, b = i * n + k, i * n + (k + 1) % n
            c, d = b + n, a + n
            fs += [(a, b, c), (a, c, d)] if (i + k) % 2 else [(a, b, d), (b, c, d)]
            ts += [T(i, k)] * 2
    for r, on, flip in ((0, cap[0], 1), (len(rows) - 1, cap[1], 0)):
        if on:
            o = r * n
            for k in range(1, n - 1):
                fs.append((o, o + k + 1, o + k) if flip else (o, o + k, o + k + 1))
                ts.append(T(min(r, len(rows) - 2), k))
    return Part(name, vs, fs, ts, w)


def branch(name, pts, tag, bone, n=4, tip=True, side=(1, 0, 0), flat=1.0, seed=3):
    """A thorn, horn, rib or claw: (front x, row, side x, radius) along its length. With `tip`, the last point is sharp."""
    bones = bone if isinstance(bone, list) else [bone] * len(pts)
    body = pts[:-1] if tip else pts
    rings = [(P(*p[:3]), p[3], p[3] * flat, b) for p, b in zip(body, bones)]
    return tube(name, rings, side, tag, n=n, jitter=.0, seed=seed, tip=P(*pts[-1][:3]) if tip else None, tip_bone=bones[-1], spin=0)


def thorn(name, root, tip, r, tag, bone, bend=(0, 0, 0)):
    """A thorn that swells out of the wood and ends sharp: no flat foot. `bend` moves its middle."""
    a, b = np.array(root, float), np.array(tip, float)
    mid = a + (b - a) * .42 + np.array(bend, float)
    return branch(name, [(*a, r * .45), (*mid, r), (*b, 0)], tag, bone)


def bark(ends, count):
    """Colours along a limb of `count` slices: planes light and mid, grooves dark where they are open; `ends` are the pinched joints."""
    cols = ('light', 'dark', 'dark', 'light', 'mid', 'dark', 'mid', 'mid', 'dark', 'light')
    return lambda i, k: 'mid' if i in ends else ('light' if k in (1, 2, 7, 8) and (i == 0 or i >= count - 3) else cols[k])


def H(name, pts, tag, bone):
    return hull(name, [P(*p) for p in pts], tag, bone)


def both(parts):
    return parts + [mirror(p) for p in parts]


def head():
    """A pale beaked mask between two bark ridges. Each ridge starts on the brow, passes over the eye and grows out into the horn."""
    def tag(i, k):
        if i >= 5 and k in (4, 5, 6, 7) or i == 4 and k in (5, 6): return 'shadow'      # hollow under the skull
        if k in (1, 2): return 'pale'
        return 'mid' if k in (0, 3) else 'light'
    out = [slabs('skull', [
        (147, 527, 541, 198, 222, 'head'), (170, 499, 569, 172, 244, 'head'), (198, 484, 584, 148, 243, 'head'), (226, 484, 584, 126, 262, 'head'),
        (254, 484, 584, 112, 256, 'head'), (282, 494, 574, 117, 226, 'head'), (312, 505, 563, 122, 196, 'head'), (344, 520, 548, 128, 172, 'head'), (372, 531, 537, 137, 146, 'head')],
        tag, n=8)]
    s = [
        # over the eye and up into the horn
        branch('horn.L', [(556, 226, 134, 4), (578, 212, 160, 13), (591, 196, 200, 20), (605, 164, 230, 16), (621, 138, 256, 12), (621, 108, 282, 12), (643, 67, 318, 0)],
               lambda i, k: 'mid' if i < 3 else 'light', 'head', n=5),
        # under the eye, back to the point behind the jaw
        H('cheek.L', [(556, 276, 122), (577, 262, 142), (596, 246, 178), (600, 250, 206), (592, 266, 190), (582, 288, 160), (588, 221, 274), (590, 238, 250), (560, 240, 240), (568, 292, 152)], 'mid', 'head'),
        H('eye.L', [(588, 226, 164), (591, 214, 184), (591, 216, 206), (591, 230, 219), (591, 246, 200), (588, 248, 174), (560, 230, 190)], 'socket', 'head'),
        # crease from the cheek down to the beak
        branch('jaw.L', [(582, 280, 156, 6), (565, 314, 144, 5), (547, 346, 142, 4), (535, 370, 141, 0)], 'dark', 'head'),
        branch('tine.L', [(592, 196, 232, 9), (612, 182, 262, 11), (634, 169, 286, 8), (656, 151, 312, 0)], 'mid', 'head'),
        branch('spike.L', [(596, 182, 204, 7), (611, 150, 212, 9), (618, 124, 221, 6), (622, 94, 232, 0)], 'mid', 'head')]
    return out + both(s)


def torso():
    out = [slabs('neck', [
        (250, 505, 563, 222, 262, 'head'), (290, 493, 577, 214, 278, {'head': .6, 'neck': .4}), (318, 492, 577, 200, 296, 'neck'), (350, 494, 576, 231, 356, 'neck'),
        (376, 477, 594, 252, 395, 'neck'), (405, 454, 616, 298, 430, {'neck': .5, 'chest': .5}), (437, 440, 630, 343, 460, 'chest'), (470, 455, 615, 354, 480, 'chest')],
        lambda i, k: ('mid', 'dark')[k % 2], n=8)]
    out.append(slabs('ribcage', [
        (364, 512, 556, 452, 508, 'chest'), (386, 486, 582, 420, 538, 'chest'), (412, 454, 614, 394, 566, 'chest'), (442, 440, 628, 380, 588, 'chest'),
        (478, 426, 642, 368, 604, 'chest'), (522, 424, 644, 374, 616, 'chest'), (566, 424, 644, 392, 624, 'chest'), (602, 428, 640, 408, 618, 'chest'), (640, 470, 598, 470, 575, 'chest')],
        lambda i, k: 'shadow' if i > 2 and k in (0, 1, 2, 3) else 'dark', n=8))
    out.append(slabs('waist', [
        (590, 474, 594, 535, 660, 'chest'), (630, 478, 592, 552, 667, {'chest': .5, 'spine': .5}), (662, 481, 587, 576, 676, 'spine'), (692, 486, 582, 589, 684, 'spine'),
        (722, 478, 590, 592, 702, {'spine': .5, 'hips': .5}), (835, 482, 586, 600, 700, 'hips')], lambda i, k: ('mid', 'shadow')[k % 2], n=8))
    # The spine: a slim cord carrying separate vertebrae, each with a spur that points down the back
    path = [np.array(q, float) for q in [(534, 352, 440), (534, 347, 482), (534, 364, 530), (534, 392, 568), (534, 425, 596), (534, 465, 620), (534, 507, 638), (534, 550, 650), (534, 594, 656), (534, 636, 664), (534, 676, 680), (534, 712, 700)]]
    for i, c in enumerate(path):
        t = path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]
        t /= np.linalg.norm(t)
        o = np.array([0, -t[2], t[1]])          # out of the back
        up = o if o[1] < 0 or o[2] > 0 else -o
        x = np.array([1., 0, 0])
        b = 'chest' if i < 8 else ('spine' if i < 11 else 'hips')
        out.append(H(f'vertebra_{i}', [c + x * 19 + up * 1, c - x * 19 + up * 1, c - t * 18 + up * 5, c + t * 15 + up * 3, c + up * 15 + t * 14, c - up * 12 - t * 8, c - up * 12 + t * 8], 'pale', b))
    out.append(H('sternum', [(505, 474, 352), (563, 474, 352), (534, 468, 345), (534, 500, 332), (515, 530, 344), (553, 530, 344), (520, 582, 368), (548, 582, 368), (534, 592, 374), (534, 530, 372)], 'pale', 'chest'))
    s = [
        branch('collar.L', [(544, 474, 345, 11), (600, 444, 348, 14), (664, 415, 378, 15), (690, 420, 425, 12)], 'light', ['chest', 'chest', 'chest', 'shoulder.L'], n=5, tip=False),
        # Shoulder blade: a triangle lying on the shell, with a raised spine that reaches out over the top of the arm
        H('blade.L', [(578, 392, 520), (640, 418, 452), (672, 440, 446), (676, 474, 478), (650, 500, 560), (622, 516, 612), (586, 446, 604), (610, 460, 500)], 'light', 'chest'),
        branch('blade_spine.L', [(572, 420, 582, 6), (618, 408, 536, 10), (662, 418, 482, 11), (696, 424, 452, 9)], 'pale', ['chest', 'chest', {'chest': .6, 'shoulder.L': .4}, 'shoulder.L'], n=5, tip=False),
        # Sinew from the breast and the blade to the arm, so the shoulder is not hollow
        branch('sinew_a.L', [(604, 474, 372, 9), (646, 470, 400, 14), (684, 486, 424, 13), (692, 540, 428, 7)], 'dark', ['chest', {'chest': .6, 'upper_arm.L': .4}, 'upper_arm.L', 'upper_arm.L'], n=5, tip=False),
        branch('sinew_b.L', [(634, 506, 548, 9), (660, 486, 506, 14), (686, 498, 466, 13), (694, 552, 450, 7)], 'dark', ['chest', {'chest': .6, 'upper_arm.L': .4}, 'upper_arm.L', 'upper_arm.L'], n=5, tip=False),
        # The back shell: four overlapping pairs of plates that sweep back from the ridge, like the chevrons in the overhead view
        H('shell_0.L', [(534, 363, 444), (534, 395, 551), (598, 394, 418), (638, 430, 450), (636, 436, 540), (580, 405, 562), (560, 420, 470)], 'light', 'chest'),
        H('shell_1.L', [(534, 390, 530), (534, 445, 595), (632, 424, 486), (655, 470, 520), (644, 486, 588), (570, 451, 597), (560, 440, 520)], 'mid', 'chest'),
        H('shell_2.L', [(534, 438, 579), (534, 506, 622), (640, 474, 548), (656, 528, 566), (640, 542, 616), (566, 516, 623), (560, 490, 560)], 'light', 'chest'),
        H('shell_3.L', [(534, 499, 610), (534, 590, 648), (640, 532, 580), (648, 578, 590), (610, 606, 640), (560, 580, 600)], 'mid', 'chest'),
        branch('strut.L', [(545, 586, 388, 9), (598, 616, 410, 13), (622, 632, 430, 13), (616, 668, 440, 0)], 'pale', 'chest')]
    # Ribs run from the breastbone round the side and up to the spine, so the back reads as chevrons from above
    for i, (a, b, c, d) in enumerate([(506, 484, 474, 432), (538, 532, 530, 492), (566, 578, 584, 556)]):
        x, back, fy = (658, 659, 654)[i], (604, 636, 654)[i], (360, 372, 392)[i]
        s.append(branch(f'rib_{i}.L', [(546, a, fy, 7), (612, (a + b) / 2, fy + 14, 10), (x - 8, b, fy + 74, 10), (x - 8, (b + c) / 2, 520, 11), (x - 30, c, back - 40, 7)], 'light', 'chest', tip=False))
    # Brambles down the back, in splayed pairs
    for i, (pts) in enumerate([
            [(552, 350, 460, 13), (556, 298, 463, 11), (566, 245, 488, 0)],
            [(556, 368, 502, 17), (566, 308, 534, 12), (572, 290, 583, 10), (584, 238, 622, 0)],
            [(556, 408, 578, 15), (562, 372, 618, 10), (572, 362, 687, 0)],
            [(618, 480, 592, 16), (672, 446, 650, 10), (728, 440, 712, 0)],
            [(622, 526, 612, 15), (668, 516, 672, 9), (712, 533, 713, 0)]]):
        s.append(branch(f'bramble_{i}.L', pts, 'mid', 'chest'))
    s += [branch('bramble_5.L', [(610, 412, 500, 13), (655, 380, 520, 13), (686, 350, 530, 9), (692, 328, 545, 8), (718, 295, 572, 0)], 'light', 'chest'),
          branch('bramble_6.L', [(624, 400, 398, 11), (636, 365, 397, 8), (638, 324, 401, 0)], 'mid', 'chest'),
          branch('bramble_7.L', [(698, 436, 440, 13), (722, 410, 452, 9), (763, 390, 468, 0)], 'mid', 'shoulder.L')]
    return out + both(s)


def pelvis():
    out = [H('sacrum', [(504, 700, 640), (564, 700, 640), (516, 716, 700), (552, 716, 700), (520, 668, 700), (548, 668, 700), (534, 664, 716), (534, 758, 743), (524, 792, 716), (544, 792, 716), (534, 826, 690), (504, 790, 660), (564, 790, 660)], 'mid', 'hips'),
           H('pubis', [(508, 792, 582), (560, 792, 582), (482, 868, 594), (586, 868, 594), (534, 882, 600), (520, 820, 572), (548, 820, 572), (500, 800, 660), (568, 800, 660)], 'pale', 'hips')]
    s = [branch('crest.L', [(540, 838, 584, 15), (588, 788, 574, 18), (622, 742, 600, 19), (634, 712, 640, 0)], 'pale', 'hips', n=5),
         # The hip blade at the back: a fan from the tail bone out to the crest
         H('ilium.L', [(564, 732, 690), (586, 720, 700), (618, 728, 690), (634, 738, 660), (628, 786, 690), (596, 800, 712), (560, 776, 712), (600, 760, 650)], 'light', 'hips'),
         H('wing.L', [(560, 806, 592), (606, 772, 580), (630, 738, 616), (636, 746, 700), (632, 714, 645), (608, 712, 700), (622, 785, 728), (590, 862, 640), (560, 850, 690)], 'dark', 'hips'),
         branch('crest_thorn.L', [(598, 748, 640, 10), (611, 704, 650, 0)], 'mid', 'hips')]
    return out + both(s)


def arm(s):
    """s = 'L' is the near arm of the side view, 'R' the far one (built on the left and then mirrored)."""
    U, F, D = 'upper_arm.L', 'forearm.L', 'hand.L'
    X = [(411, 686, 698, 'shoulder.L'), (440, 662, 728, 'shoulder.L'), (468, 660, 744, {'shoulder.L': .4, U: .6}), (510, 664, 738, U), (570, 696, 748, U), (650, 734, 773, U),
         (706, 760, 798, U), (738, 763, 816, U), (762, 770, 812, U), (776, 778, 800, U)]
    G = [(756, 780, 806, {U: .5, F: .5}), (772, 768, 838, F), (800, 772, 852, F), (840, 790, 862, F), (890, 814, 867, F), (952, 837, 880, F), (1006, 845, 892, F), (1030, 847, 907, {F: .6, D: .4}), (1046, 850, 898, D)]
    K = [(1038, 849, 903, D), (1056, 850, 906, D), (1080, 864, 900, D)]
    Y = dict(L=[(430, 442), (398, 474), (387, 486), (391, 486), (398, 468), (401, 447), (402, 442), (388, 452), (385, 454), (398, 440)],
             R=[(434, 448), (404, 484), (402, 498), (412, 500), (432, 506), (453, 512), (458, 500), (446, 504), (442, 504), (456, 492)])[s]
    Z = dict(L=[(400, 446), (380, 458), (362, 452), (330, 422), (300, 385), (268, 325), (226, 284), (203, 266), (212, 256)],
             R=[(452, 496), (438, 502), (424, 492), (404, 472), (382, 438), (363, 407), (330, 383), (316, 376), (324, 370)])[s]
    Q = dict(L=[(206, 261), (200, 256), (196, 240)], R=[(319, 373), (314, 370), (312, 352)])[s]
    flat = lambda i, k: ('mid', 'light', 'dark', 'mid', 'dark', 'light')[k]
    j = lambda X, Y: [(z, a, b, *y, w) for (z, a, b, w), y in zip(X, Y)]
    out = [slabs('upper_arm.L', j(X, Y), bark((8,), len(X)), n=10), slabs('forearm.L', j(G, Z), bark((0, 7), len(G)), n=10), slabs('palm.L', j(K, Q), flat)]
    for f, (pts, near, far, r) in FINGERS.items():
        ys = near if s == 'L' else far
        (a, b, c, d) = [(*p, y) for p, y in zip(pts, ys)]
        # Thin bones with swollen knuckles, and a claw that hooks inward
        ab = np.array(a) * .5 + np.array(b) * .5
        cd = np.array(c) * .5 + np.array(d) * .5 + np.array([5 if f != 'thumb' else -4, 2, -5])
        w = {f + '_1.L': .5, f + '_2.L': .5}
        k = dict(index=.18, middle=.45, ring=.78, thumb=.12)[f]
        wrist = (868 + 18 * (f in ('middle', 'ring')), 1052, Q[1][0] * (1 - k) + Q[1][1] * k)
        base = [(*wrist, r * .62), (*a, r * .98)] if f != 'thumb' else [(*wrist, r * .7), (*a, r)]
        out.append(branch(f + '.L', base + [(*ab, r * .66), (*b, r * .92), (*c, r * .78), (*cd, r * .5), (*d, 0)],
                          lambda i, k: ('light', 'mid')[k % 2] if i < 4 else 'claw', [D, {D: .6, f + '_1.L': .4}, f + '_1.L', w, f + '_2.L', f + '_2.L'], n=5))
    # Skin of wood between the wrist and the thumb
    q = FINGERS['thumb'][1 if s == 'L' else 2]
    out.append(H('web.L', [(850, 1034, Q[0][0] + 20), (872, 1040, Q[0][0] + 5), (872, 1050, Q[0][1] - 10), (836, 1084, q[0] * .5 + q[1] * .5 - 8), (842, 1094, q[0] * .5 + q[1] * .5 + 6), (866, 1106, Q[2][0] + 25), (872, 1100, Q[2][1] - 20)], 'light', D))
    m = lambda f, t: tuple(np.array([*FINGERS[f][0][0], FINGERS[f][1 if s == 'L' else 2][0]]) * t + np.array([876, 1052, (Q[1][0] + Q[1][1]) / 2]) * (1 - t))
    out.append(H('palm_skin.L', [(868, 1048, Q[1][0] + 10), (890, 1048, Q[1][1] - 10), m('index', .96), m('middle', .93), m('ring', .96), tuple(np.array(m('middle', .5)) - [8, 0, 0])], 'dark', D))
    y = dict(L=(430, 432, 400, 388, 425, 425, 420, 466), R=(484, 506, 460, 470, 480, 490, 478, 513))[s]
    out += [thorn('thorn_a.L', (826, 806, y[0] - 20), (841, 682, y[1]), 17, 'light', F, (2, 0, 0)),
            thorn('thorn_b.L', (850, 866, y[2]), (877, 783, y[3]), 12, 'light', F, (-2, 4, 0)),
            thorn('thorn_c.L', (744, 676, y[4]), (708, 619, y[5]), 11, 'light', U),
            thorn('thorn_d.L', (806, 828, y[6] - 5), (812, 794, y[7]), 14, 'light', F)]
    if s == 'R':        # the front view has one more thorn on this arm only
        out.append(thorn('thorn_e.L', (748, 640, 470), (774, 582, 474), 11, 'light', U))
    return out if s == 'L' else [mirror(p) for p in out]


def leg(n):
    """n = 'front' or 'rear'; the left one. Front x is shared, side x comes from the forward or the backward leg of the side view."""
    T, S, F, O = n + '_thigh.L', n + '_shin.L', n + '_foot.L', n + '_toes.L'
    f = n == 'front'
    flat = lambda i, k: ('mid', 'light', 'dark', 'mid', 'dark', 'light')[k]
    TX = [(752, 606, 630), (800, 596, 660), (862, 570, 673), (900, 588, 678), (980, 611, 697), (1060, 644, 703), (1096, 650, 714), (1120, 645, 722), (1144, 647, 730), (1160, 660, 706)]
    TY = [(605, 680), (563, 698), (536, 672), (515, 612), (476, 540), (430, 501), (409, 497), (413, 494), (416, 486), (430, 468)] if f else \
         [(650, 725), (642, 732), (644, 727), (651, 729), (665, 736), (686, 743), (692, 750), (694, 764), (696, 772), (706, 762)]
    out = [slabs(T, [(z, a, b, *y, 'hips' if i == 0 else ({'hips': .4, T: .6} if i == 1 else T)) for i, ((z, a, b), y) in enumerate(zip(TX, TY))], bark((9,), len(TX)), n=10)]
    if f:
        SX = [(1146, 660, 716, 418, 474), (1164, 652, 724, 403, 486), (1190, 652, 733, 414, 484), (1225, 662, 727, 422, 474), (1390, 672, 726, 424, 474), (1550, 684, 729, 414, 462), (1606, 674, 742, 400, 472), (1628, 690, 736, 410, 460)]
    else:
        SX = [(1146, 660, 716, 706, 766), (1160, 652, 724, 698, 772), (1190, 652, 733, 707, 780), (1220, 660, 727, 735, 792), (1280, 668, 727, 797, 848), (1310, 670, 727, 822, 888), (1430, 678, 725, 896, 941), (1535, 684, 728, 953, 1010), (1556, 688, 726, 966, 1010)]
    out.append(slabs(S, [(*r, {T: .5, S: .5} if i == 0 else ({S: .7, F: .3} if i == len(SX) - 1 else S)) for i, r in enumerate(SX)], bark((0, len(SX) - 2), len(SX)), n=10))
    if f:
        FX = [(1626, 686, 740, 404, 464), (1660, 686, 750, 384, 458), (1700, 700, 761, 364, 417), (1728, 722, 768, 348, 396), (1752, 734, 780, 334, 384), (1770, 742, 780, 336, 378)]
        toes = [[(744, 1704, 378, 13), (778, 1741, 344, 14), (800, 1755, 314, 10), (815, 1764, 297, 8), (827, 1779, 278, 0)],
                [(734, 1712, 362, 13), (756, 1752, 316, 14), (776, 1768, 280, 10), (789, 1777, 260, 8), (802, 1790, 238, 0)]]
        spur = [(706, 1636, 440, 13), (695, 1680, 464, 13), (690, 1716, 467, 11), (678, 1768, 473, 0)]
    else:
        FX = [(1556, 686, 729, 966, 1014), (1582, 682, 734, 975, 1030), (1625, 685, 742, 985, 1034), (1670, 687, 752, 987, 1021), (1700, 698, 761, 987, 1020), (1735, 726, 780, 985, 1014)]
        toes = [[(738, 1680, 1008, 13), (774, 1732, 1005, 13), (797, 1750, 1002, 10), (814, 1762, 999, 8), (827, 1777, 994, 0)],
                [(728, 1690, 998, 13), (752, 1740, 992, 13), (774, 1760, 987, 10), (787, 1770, 985, 8), (802, 1790, 983, 0)]]
        spur = [(708, 1584, 1008, 13), (700, 1604, 1040, 12), (694, 1624, 1062, 9), (686, 1657, 1086, 0)]
    out.append(slabs(F, [(*r, F) for r in FX], flat))
    out += [branch(f'{n}_toe_{i}.L', p, lambda i, k: ('light', 'mid')[k % 2] if i < 3 else 'claw', [F, {F: .5, O: .5}, O, O], n=5) for i, p in enumerate(toes)]
    out.append(branch(n + '_spur.L', spur, lambda i, k: ('light', 'mid')[k % 2] if i < 2 else 'claw', [F, n + '_spur.L', n + '_spur.L'], n=5))
    # The split-off strand behind the shin, and the thorns
    y = lambda a, b: a if f else b
    out += [branch(n + '_strand.L', [(664, 1160, 474, 12), (661, 1254, 502, 13), (672, 1330, 488, 11), (680, 1410, 464, 8)] if f else [(664, 1158, 758, 12), (663, 1234, 846, 14), (674, 1360, 896, 9)], 'mid', S, tip=False),
            H(n + '_kneecap.L', [(672, 1100, y(413, 700)), (702, 1098, y(414, 702)), (665, 1122, y(411, 696)), (708, 1121, y(412, 698)), (686, 1124, y(405, 690)), (676, 1148, y(414, 696)), (700, 1148, y(415, 698)), (686, 1120, y(440, 725))], 'pale', T),
            thorn(n + '_thorn_a.L', (686, 1000, y(498, 700)), (710, 896, y(560, 700)), 13, 'light', T, (0, 0, 0)),
            thorn(n + '_thorn_b.L', (646, 1030, y(485, 700)), (602, 962, y(515, 690)), 13, 'light', T, (2, -4, 0)),
            thorn(n + '_thorn_c.L', (718, 1350, y(448, 870)), (757, 1257, y(450, 830)), 11, 'light', S, (-2, 0, 0))]
    if f:       # the round head of the thigh bone, which the side view sets in front of the hip
        out.append(H('front_hip_ball.L', [(676, 778, 652), (668, 742, 655), (668, 756, 616), (666, 806, 606), (662, 836, 640), (666, 818, 688), (668, 770, 702), (616, 780, 655), (668, 748, 690)], 'light', T))
        out.append(H('front_hip_thorn.L', [(677, 890, 610), (676, 840, 650), (642, 850, 612), (640, 850, 680), (658, 806, 600), (656, 800, 676), (669, 768, 640)], 'light', T))
        out += [branch('front_tendon.L', [(640, 838, 645, 9), (640, 885, 610, 10), (646, 940, 577, 11), (650, 985, 542, 10), (664, 1040, 500, 7)], 'mid', T, tip=False, flat=1.6),
                thorn('front_thorn_d.L', (646, 952, 570), (652, 906, 629), 12, 'light', T),
                thorn('front_thorn_e.L', (700, 1456, 458), (704, 1397, 497), 10, 'light', S)]
    else:
        out.append(thorn('rear_thorn_d.L', (660, 1000, 684), (650, 911, 633), 13, 'light', T))
    return both(out)


def build(snap='build/snap.json'):
    parts = head() + torso() + pelvis() + arm('L') + arm('R') + leg('front') + leg('rear')
    if snap and os.path.exists(snap):
        d = json.load(open(snap))
        for p in parts:
            if p.name in d and len(d[p.name]) == len(p.v):
                p.v = p.v + np.array(d[p.name])
    return parts
