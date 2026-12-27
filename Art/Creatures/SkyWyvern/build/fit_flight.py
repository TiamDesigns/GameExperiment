"""Find the flight pose: open the folded wings with the skeleton until the outline matches the sheet's top view.
The sheet draws the wings of the top view smaller, so one factor for wing size is fitted as well. It is used for the comparison only."""
import json
import random
import sys

import numpy as np

sys.path.insert(0, 'build')
from kit import unit
from pose import JOINTS, apply, solve
from score import VIEWS, Z, compare, fill, picture, ref
from wyvern import build

WING = ['upper_arm', 'forearm', 'hand', 'claw_1', 'claw_2', 'digit1_1', 'digit1_2', 'digit1_3', 'digit2_1', 'digit2_2', 'digit3_1', 'digit3_2']
# azimuth (0 = straight out to the side, + = backwards) and elevation in degrees, measured on the drawing and then fitted
START = dict(upper_arm=(5, 16), forearm=(-48, 12), hand=(-58, 5), claw_1=(-95, -10), claw_2=(-40, -10), digit1_1=(16, 6), digit1_2=(48, -14), digit1_3=(52, -30), digit2_1=(42, 0), digit2_2=(65, -14),
             digit3_1=(79, -2), digit3_2=(94, -10), thigh=(55, -58), shin=(98, 15), foot=(95, -68), toes=(85, -18))
LIMIT = dict(thigh=30, shin=25, foot=20, toes=15, claw_1=25, claw_2=25, hand=20)      # how far the fit may leave the angles measured on the drawing; 8 for the rest
HI = np.array([1, 0, 0]), np.array([0, 1, 0])
P0 = np.array(JOINTS['digit1_1.L'][0], float)
REST_UP = unit(np.cross(np.array(JOINTS['digit1_2.L'][1]) - P0, np.array(JOINTS['digit3_2.L'][1]) - P0))
MID = {'neck_1': (0, -.95, .30), 'neck_2': (0, -1, .16), 'head': (0, -1, -.04), 'tail_1': (0, 1, -.10), 'tail_2': (0, 1, -.06), 'tail_3': (0, 1, 0), 'tail_4': (0, 1, .02), 'tail_5': (0, 1, .02), 'tail_6': (0, 1, .02),
       'hips': (0, -1, .12), 'spine': (0, -1, .2), 'chest': (0, -1, .25)}


def way(az, el):
    a, e = np.radians(az), np.radians(el)
    return np.array([np.cos(a) * np.cos(e), np.sin(a) * np.cos(e), np.sin(e)])


def pose(ang, k=1.0):
    aim, up = {b: list(d) for b, d in MID.items()}, {}
    for b, (az, el) in ang.items():
        d = way(az, el)
        aim[b + '.L'] = d.tolist()
        aim[b + '.R'] = (d * [-1, 1, 1]).tolist()
        if b.startswith(('digit', 'forearm', 'upper_arm')):
            n = unit(np.array([-.25, 0, 1.0]))
            r = REST_UP * SIDE if b.startswith('digit') else ARM_UP
            up[b + '.L'] = [r.tolist(), n.tolist()]
            up[b + '.R'] = [(r * [-1, 1, 1]).tolist(), (n * [-1, 1, 1]).tolist()]
    return dict(aim=aim, roll={'tail_5': 90}, up=up, size={'upper_arm.L': k, 'upper_arm.R': k})


# The side of the folded membrane, and of the bent arm, that becomes the upper side when the wing opens
along = lambda b: np.array(JOINTS[b][1], float) - np.array(JOINTS[b][0], float)
opened = lambda a, b: np.sign(np.cross(way(*START[a]), way(*START[b]))[2])
SIDE = opened('digit1_1', 'digit3_1') * np.sign(np.cross(along('digit1_1.L'), along('digit3_1.L')) @ REST_UP)
ARM_UP = unit(np.cross(along('upper_arm.L'), along('forearm.L'))) * opened('upper_arm', 'forearm')


def to_px(v, s, oy):
    b = VIEWS['top']['box']
    return np.stack([(VIEWS['top']['axis'] - b[0] - v[:, 0] * s) * Z, (v[:, 1] * s + oy) * Z], 1)


def draw_top(parts, x):
    P = apply(parts, *solve(**pose(x['ang'], x['k'])))
    return P, fill([(to_px(p.v, x['s'], x['oy']), p.f) for p in P], REF.shape[::-1])


REF = ref('top')
if __name__ == '__main__':
    parts = build()
    ys = np.nonzero(REF.any(1))[0] / Z
    x = dict(s=.64, oy=0, k=.68, ang={k: list(v) for k, v in START.items()})

    def settle(x):      # nose and tail tip fix the scale and the position
        P = apply(parts, *solve(**pose(x['ang'], x['k'])))
        body = np.concatenate([p.v for p in P if p.name in ('head', 'fin_up', 'body')])
        a, b = body[:, 1].min(), body[:, 1].max()
        x['s'] = (ys[-1] - ys[0]) / (b - a)
        x['oy'] = ys[0] - a * x['s']
    if 'keep' in sys.argv:       # carry on from the last fit instead of starting over
        x = json.load(open('build/pose_flight.json'))['fit']
    settle(x)
    f = lambda x: (lambda m: (m & REF).sum() / (m | REF).sum())(draw_top(parts, x)[1])
    best = f(x)
    print('start', round(best, 4), 'scale', round(x['s'], 3))
    rnd = random.Random(1)
    keys = ['k', 'k'] + list(START)
    for it in range(int(sys.argv[1]) if len(sys.argv) > 1 else 700):
        y = json.loads(json.dumps(x))
        amp = 1 if it < 350 else .35
        for q in rnd.sample(keys, 2):
            if q == 'k':
                y['k'] *= 1 + rnd.gauss(0, .03) * amp
            else:
                for i in (0, 1):
                    lim = LIMIT.get(q, 8)
                    y['ang'][q][i] = float(np.clip(y['ang'][q][i] + rnd.gauss(0, 5) * amp, START[q][i] - lim, START[q][i] + lim))
        g = f(y)
        if g > best:
            best, x = g, y
    print('fitted', round(best, 4), 'wing size', round(x['k'], 3), {k: round(v[0]) for k, v in x['ang'].items()})
    json.dump(dict(fit=x, pose={k: v for k, v in pose(x['ang']).items() if k != 'size'}, wing_size=x['k']), open('build/pose_flight.json', 'w'), indent=1)
    res = {}
    for n, k in (('drawn_wing_size', x['k']), ('true_wing_size', 1.0)):
        P, m = draw_top(parts, dict(x, k=k))
        res[n] = compare(REF, m)
        picture(REF, m, 'top').save(f'rev/top_{n}.png')
    json.dump(res, open('rev/top.json', 'w'), indent=1)
    print(res)
