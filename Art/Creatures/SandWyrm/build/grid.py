"""Zoomed crops with a grid in model units, for reading measurements off the sheet. grid.py view h0 h1 v0 v1 zoom step out"""
import json, sys
import numpy as np
from PIL import Image, ImageDraw
S = 2688 / 2000
n, h0, h1, v0, v1, z, st, out = sys.argv[1], *map(float, sys.argv[2:8]), sys.argv[8]
V = json.load(open('ref/views.json'))[n]
ax, g = (V['axis'], V['ground']) if V['axis'] else (780, 400)
im = Image.open('ref/sheet.jpg').convert('RGB').crop([round(v * S) for v in (ax + h0, g - v1, ax + h1, g - v0)])
im = im.resize((int((h1 - h0) * z), int((v1 - v0) * z)), 3)
d = ImageDraw.Draw(im)
for v in np.arange(np.ceil(h0 / st) * st, h1, st):
    x = (v - h0) * z; d.line((x, 0, x, im.height), fill=(220, 60, 60) if v % (5 * st) == 0 else (90, 150, 230)); d.text((x + 2, 1), f'{v:g}', fill=(200, 0, 0))
for v in np.arange(np.ceil(v0 / st) * st, v1, st):
    y = (v1 - v) * z; d.line((0, y, im.width, y), fill=(220, 60, 60) if v % (5 * st) == 0 else (90, 150, 230)); d.text((1, y + 1), f'{v:g}', fill=(200, 0, 0))
im.save(out)
