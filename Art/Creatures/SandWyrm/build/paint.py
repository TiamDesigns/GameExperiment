"""Clay colours sampled from the sheet, with small steps per plate so the planes read the way they do in the drawing."""
import math

COLORS = dict(back=(168, 154, 132), side=(192, 178, 155), under=(178, 164, 141), belly=(231, 217, 188), pale=(206, 193, 169), crown=(189, 174, 150),
              fin=(156, 140, 117), horn=(172, 155, 129), claw=(214, 200, 173), socket=(62, 54, 49), eye=(186, 196, 190), mouth=(96, 62, 54), lipline=(52, 40, 35), tongue=(196, 98, 92), pad=(122, 104, 84), seam=(138, 121, 98))


def shade(tag, c, n):
    h = math.sin(c[0] * 12.9898 + c[1] * 78.233 + c[2] * 37.719) * 43758.5453
    k = 1 + ((h - math.floor(h)) - .5) * .13        # a stable small step per plate
    if tag not in ('eye', 'socket', 'mouth', 'lipline'):
        k *= 1 + .10 * n[2]                         # light from above, painted in softly
        k *= .92 + .10 * min(1, max(0, c[2] / 200))
    return tuple(min(255, x * k) for x in COLORS[tag])
