"""Close-ups at the drawing's own angle and scale: the drawing, an older version of the build folder, and the current one.
Usage: closeups.py <build folder> <snap.json> <output folder>   renders one version; closeups.py join <old> <new> puts them together."""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

BOX = dict(      # view, then left, top, right, bottom in sheet pixels
    arm_side=('side', 1924, 1169, 1997, 1273), leg_side=('side', 1980, 1306, 2076, 1402), arm_front=('front', 1480, 1165, 1570, 1265), hand_front=('front', 1450, 1322, 1520, 1402),
    leg_front=('front', 1512, 1247, 1585, 1400), head_side=('side', 1810, 1015, 1969, 1155), head_front=('front', 1550, 1012, 1640, 1145))
H = 520
size = lambda b: (round(H * (b[3] - b[1]) / (b[4] - b[2])), H)
if sys.argv[1] == 'join':
    f = lambda z: ImageFont.load_default(z)
    for name, keys in (('limbs', ['arm_side', 'arm_front', 'hand_front', 'leg_side', 'leg_front']), ('face', ['head_side', 'head_front'])):
        w = [size(BOX[k])[0] for k in keys]
        im = Image.new('RGB', (sum(w) + 14 * (len(w) + 1), 3 * (H + 44) + 10), 'white')
        d = ImageDraw.Draw(im)
        sheet = Image.open('ref/sheet.jpg').convert('RGB')
        for r, t in enumerate(('Drawing', 'Before (pass 10)', 'Now (pass 12)')):
            d.text((14, 8 + r * (H + 44)), t, fill=(30, 24, 34), font=f(26))
            x = 14
            for k, cw in zip(keys, w):
                p = sheet.crop(BOX[k][1:]).resize((cw, H), Image.LANCZOS) if r == 0 else Image.open(f'{sys.argv[1 + r]}/{k}.png').convert('RGB')
                im.paste(p, (x, 44 + r * (H + 44)))
                x += cw + 14
        im.save(f'out/pictures/closeup-{name}.jpg', quality=88)
else:
    sys.path.insert(0, sys.argv[1])
    import look
    from wyvern import SCALE, build
    V = json.load(open('ref/views.json'))
    os.makedirs(sys.argv[3], exist_ok=True)
    look.scene(build(sys.argv[2]))
    look.workbench()
    for k, (v, x0, y0, x1, y1) in BOX.items():
        c, z = ((x0 + x1) / 2 - V[v]['axis']) * SCALE, (V[v]['ground'] - (y0 + y1) / 2) * SCALE
        look.cam(k, 0 if v == 'front' else 90, 0, (c, 0, z) if v == 'front' else (0, c, z), max(x1 - x0, y1 - y0) * SCALE, size(BOX[k]))
        look.shot(os.path.abspath(f'{sys.argv[3]}/{k}.png'))
