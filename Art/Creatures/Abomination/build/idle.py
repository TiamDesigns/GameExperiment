"""The idle: a slow hover that loops without a jump. Every movement is a whole number of waves per loop.
idle(t) gives the pose at t = 0..1, in the same form as poses.json."""
import math

import numpy as np
from kit import unit
from pose import load
from wraith import FINGERS, JOINTS

SECONDS, FPS = 6, 24
RISE = .55      # 0 = the gliding pose of the side view, 1 = the upright pose of the front view
SHEET = load()['hover']
ARM = ('shoulder', 'upper_arm', 'forearm', 'hand', 'index', 'middle', 'ring', 'pinky', 'thumb', 'spike', 'rag_arm')
CHAIN = ('tail_1', 'tail_2', 'tail_3', 'long_1', 'long_2', 'long_3')
CLOTH = ('horn', 'side', 'mid', 'low', 'rag', 'fin', 'front_rag', 'rag_arm', 'spike_a', 'spike_b')
wave = lambda t, n, lag=0.0: math.sin(2 * math.pi * (n * t - lag))


def _curl():
    a, b = (np.array(FINGERS[f][0], float) for f in ('index', 'pinky'))
    ahead = unit(np.array(FINGERS['middle'][0], float) - np.array((200, -149, 113), float))
    s = b - a
    return unit(s - ahead * s.dot(ahead))


CURL = _curl()      # turning about this axis closes the left hand


def idle(t):
    P = {b: [0., 0., 0.] for b in JOINTS}

    def add(b, x=0., y=0., z=0.):
        for i, v in enumerate((x, y, z)):
            P[b][i] += v

    for b, v in SHEET.items():
        if b != 'move':
            k = 1 if b.startswith(ARM) else RISE
            add(b, *(k * c for c in v))
    breath, bob, sway = wave(t, 2), wave(t, 2, .18), wave(t, 1, .05)
    P['move'] = [5 * sway, 0, SHEET['move'][2] * RISE + 36 + 7 * bob]
    add('hips', 1.5 * bob, 0, 2.5 * sway)
    add('chest', -2.6 * breath, 1.5 * sway, 0)
    add('neck', 1.6 * breath, -1.5 * wave(t, 1, .15), 0)
    # The head looks about slowly and twitches once per loop, as if it heard something
    twitch = math.exp(-((t - .64) / .018) ** 2) - .6 * math.exp(-((t - .69) / .02) ** 2)
    add('head', 2.0 * wave(t, 2, .3), 3 * wave(t, 1, .2) + 9 * twitch, 8 * wave(t, 1, .1))
    add('jaw', 3.5 * wave(t, 2, .12) - 6 * twitch)
    for side, m in (('.L', 1), ('.R', -1)):
        lag = 0 if m > 0 else .17       # the arms are never quite in step
        add('shoulder' + side, 2 * breath, m * 1.8 * breath, 0)
        add('upper_arm' + side, 3.5 * wave(t, 1, .1 + lag), m * 2.5 * wave(t, 2, .1 + lag), 0)
        add('forearm' + side, 4 * wave(t, 1, .2 + lag), 0, m * 2 * wave(t, 1, .3))
        add('hand' + side, 5 * wave(t, 1, .32 + lag), 0, 0)
        for i, f in enumerate(('index', 'middle', 'ring', 'pinky', 'thumb')):       # the claws close one after another
            for j, amount in ((1, 7), (2, 11)):
                c = CURL * amount * wave(t, 2, .07 * i + .06 * j + lag) * (.6 if f == 'thumb' else 1)
                add(f'{f}_{j}{side}', c[0], m * c[1], m * c[2])
        for i, n in enumerate(CLOTH):
            for j, amount in ((1, 6), (2, 11)):
                k = .45 if n.startswith('spike') else .8 if n == 'horn' else 1
                q = .13 * i + .16 * j + (.21 if m < 0 else 0)
                add(f'{n}_{j}{side}', k * amount * wave(t, 2, q), 0, m * k * .6 * amount * wave(t, 1, q))
    for i, b in enumerate(CHAIN):       # one wave runs down the tail
        a = 1.6 + 1.7 * i
        add(b, a * wave(t, 2, .11 * i), 0, 1.1 * a * wave(t, 1, .09 * i))
    for i, b in enumerate(('plume_1', 'plume_2', 'back_1', 'back_2', 'under_1', 'under_2')):
        a = 6 if b.endswith('1') else 13
        add(b, a * wave(t, 2, .15 * i), 0, a * wave(t, 1, .2 * i))
    return P
