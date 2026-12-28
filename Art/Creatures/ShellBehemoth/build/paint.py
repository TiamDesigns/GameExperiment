"""Flat colours sampled from the sheet, with small steps per facet so the planes read the way they do in the drawing."""
import math

COLORS = dict(shell=(170, 152, 128), shell_top=(182, 165, 140), rim=(176, 159, 134), rim_edge=(120, 105, 87), groove=(118, 102, 83), under=(84, 73, 62), skin=(140, 124, 104), skin_dark=(108, 94, 79),
              plate=(170, 154, 131), plate_light=(188, 172, 148), plate_dark=(152, 136, 114), belly=(160, 142, 114), belly_edge=(178, 161, 134), horn=(188, 172, 147), socket=(62, 54, 50), mouth=(50, 41, 37),
              eye=(96, 138, 172), pupil=(24, 28, 38))


def shade(tag, c, n):
    h = math.sin(c[0] * 12.9898 + c[1] * 78.233 + c[2] * 37.719) * 43758.5453
    k = 1 + ((h - math.floor(h)) - .5) * .13        # a stable small step per facet
    if tag not in ('eye', 'pupil', 'socket', 'mouth'):
        k *= 1 + .10 * n[2]                          # light from above, painted in softly
        k *= .88 + .16 * min(1, max(0, c[2] / 230))  # darkest at the ground
    else:
        k = 1
    return tuple(min(255, x * k) for x in COLORS[tag])
