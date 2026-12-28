"""Flat colours sampled from the sheet, with small steps per facet so the planes read the way they do in the drawing."""
import math

COLORS = dict(body=(174, 159, 140), light=(192, 177, 157), dark=(150, 137, 120), belly=(232, 219, 198), belly_2=(220, 206, 184), belly_low=(184, 169, 149), belly_dark=(200, 184, 162),
              crest=(184, 169, 150), horn=(140, 126, 110), claw=(134, 119, 104), beak=(176, 160, 141), bone=(132, 118, 104), skin=(219, 203, 180), skin_dark=(158, 142, 125),
              socket=(104, 91, 81), eye=(166, 146, 112), pupil=(44, 37, 35), glint=(240, 232, 214), mouth=(90, 68, 60))


def shade(tag, c, n):
    r, g, b = COLORS[tag]
    # a stable small step per facet
    h = math.sin(round(c[0], 2) * 12.9898 + round(c[1], 2) * 78.233 + round(c[2], 2) * 37.719) * 43758.5453
    k = 1 + ((h - math.floor(h)) - .5) * (.07 if tag.startswith('skin') else .16)
    if tag not in ('eye', 'pupil', 'glint', 'socket', 'mouth'):
        k *= 1 + .10 * n[2]                           # light from above, painted in softly
        k *= .88 + .16 * min(1, max(0, c[2] / 240))   # darkest at the ground
    return tuple(min(255, x * k) for x in (r, g, b))
