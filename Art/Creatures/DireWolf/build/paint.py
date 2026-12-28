"""Flat colours sampled from the sheet, with small steps per facet so the planes read the way they do in the drawing."""
import math
import numpy as np

COLORS = dict(grey=(141, 133, 128), light=(166, 157, 149), pale=(190, 180, 168), cream=(203, 193, 177), dark=(100, 94, 91), mane=(97, 90, 85),
              socket=(52, 46, 46), nose=(44, 41, 43), nose_top=(88, 83, 82), mouth=(66, 34, 34), fang=(232, 226, 210), eye=(250, 205, 48), ear=(118, 97, 86),
              pad=(74, 66, 64), claw=(66, 58, 56), claw_light=(172, 155, 142), leather=(112, 80, 57), strap=(78, 54, 40), cloth=(118, 82, 56), cloth_light=(138, 98, 66), cloth_dark=(72, 50, 38), rope=(152, 112, 78))


def shade(tag, c, n):
    r, g, b = COLORS[tag]
    # a stable small step per facet
    h = math.sin(c[0] * 12.9898 + c[1] * 78.233 + c[2] * 37.719) * 43758.5453
    k = 1 + ((h - math.floor(h)) - .5) * .2
    if tag not in ('eye', 'fang', 'socket', 'nose', 'nose_top', 'mouth'):
        k *= 1 + .10 * n[2]                    # light from above, painted in softly
        k *= .90 + .16 * min(1, max(0, c[2] / 330))   # darkest at the ground
    return tuple(min(255, x * k) for x in (r, g, b))
