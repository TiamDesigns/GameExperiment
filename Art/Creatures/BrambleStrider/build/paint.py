"""Flat wood colours sampled from the sheet, with small steps per facet so the planes read the way they do in the drawing."""
import math
COLORS = dict(pale=(180, 157, 124), light=(151, 128, 99), mid=(124, 103, 79), dark=(92, 74, 57), shadow=(60, 47, 39), socket=(34, 26, 24), claw=(116, 96, 74))


def shade(tag, c, n):
    h = math.sin(c[0] * 12.9898 + c[1] * 78.233 + c[2] * 37.719) * 43758.5453
    k = 1 + ((h - math.floor(h)) - .5) * .18        # a stable small step per facet
    if tag != 'socket':
        k *= 1 + .10 * n[2]                          # light from above, painted in softly
        k *= .92 + .14 * min(1, max(0, c[2] / 1300))  # darkest at the ground
    return tuple(min(255, x * k) for x in COLORS[tag])
