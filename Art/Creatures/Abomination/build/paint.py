"""Colours sampled from the sheet, with small steps per facet so the planes read the way they do in the drawing."""
import math

COLORS = dict(cloth=(79, 89, 90), light=(108, 122, 116), mid=(62, 71, 74), dark=(42, 50, 54), void=(18, 24, 27), green=(118, 150, 128), smoke_lit=(134, 166, 144), claw=(44, 50, 56), claw_edge=(136, 154, 142),
              bone=(116, 144, 122), bone_light=(146, 178, 148), bone_dark=(76, 98, 86), socket=(14, 26, 22), maw=(30, 58, 46), glow_dim=(70, 176, 96), glow=(74, 214, 116), glow_rim=(34, 104, 62), eye=(214, 255, 222), smoke=(134, 164, 146))
GLOW = dict(glow_dim=.55, glow=1.0, glow_rim=.45, eye=1.0, maw=.25, smoke_lit=.12, smoke=.25)
SMOKE_ALPHA = .5


def shade(tag, c, n):
    r, g, b = COLORS[tag]
    if tag in ('eye', 'glow', 'glow_rim', 'glow_dim', 'socket', 'maw'):
        return r, g, b
    h = math.sin(c[0] * 12.9898 + c[1] * 78.233 + c[2] * 37.719) * 43758.5453
    k = 1 + ((h - math.floor(h)) - .5) * .2
    k *= 1.02 + .16 * n[2]                                  # light from above, painted in softly
    k *= .86 + .2 * min(1, max(0, c[2] / 330))             # darkest near the ground
    return tuple(min(255, x * k) for x in (r, g, b))
