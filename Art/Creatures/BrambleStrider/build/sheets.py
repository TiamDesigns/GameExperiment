"""Put the drawing, the model and the outline difference next to each other for the report."""
import json
from PIL import Image, ImageDraw, ImageFont
F = lambda s: ImageFont.load_default(s)
pc = lambda d: f"{100 * d['iou']:.0f}%"
r = json.load(open('rev/pass10.json')); u = json.load(open('rev/final_above.json'))['posed']


def compare(rows, out, h):
    """rows: (title, drawing, render, overlay)"""
    ims = [[Image.open(p).convert('RGB') if isinstance(p, str) else p for p in x[1:]] for x in rows]
    ws = [round(a[0].width * h / a[0].height) for a in ims]
    W = Image.new('RGB', (3 * max(ws) + 48, len(rows) * (h + 50)), 'white'); d = ImageDraw.Draw(W)
    for i, (row, a, w) in enumerate(zip(rows, ims, ws)):
        for k, (im, t) in enumerate(zip(a, (row[0], 'Model, rendered in Blender', 'Red is missing from the model, blue is extra'))):
            x, y = 12 + k * (max(ws) + 12), i * (h + 50)
            d.text((x, y + 10), t, fill=(30, 24, 34), font=F(20)); W.paste(im.resize((w, h)), (x, y + 44))
    W.save(out, quality=88)


o = Image.open('rev/pass10_outline.png')
compare([(f"Sheet: front. Overlap {pc(r['front'])}", 'ref/front.png', 'out/renders/front.png', o.crop((0, 40, 1080, 1880))),
         (f"Sheet: side. Overlap {pc(r['side'])}", 'ref/side.png', 'out/renders/side.png', o.crop((1080, 40, 2240, 1880)))], 'out/pictures/compare-standing.jpg', 860)
t = Image.open('rev/final_above_posed.png')
compare([(f'Sheet: top. Overlap {pc(u)}, model re-posed', 'ref/top.png', Image.open('out/renders/top.png').convert('RGB').rotate(180), t.crop((0, 40, 1680, 1720)))], 'out/pictures/compare-above.jpg', 700)
W = Image.new('RGB', (4 * 512 + 12, 1160), 'white'); d = ImageDraw.Draw(W)
for i, n in enumerate((1, 6, 8, 10)):
    L = Image.open(f'rev/pass{n}_look.png'); j = json.load(open(f'rev/pass{n}.json')); x = 12 + i * 512
    d.text((x, 12), f"Pass {n}: front {pc(j['front'])}, side {pc(j['side'])}", fill=(30, 24, 34), font=F(22))
    W.paste(L.crop((1800, 0, 2700, 900)).resize((500, 500)), (x, 50)); W.paste(L.crop((900, 900, 1800, 1800)).resize((500, 500)), (x, 560))
W.save('out/pictures/passes.jpg', quality=88)
for n in ('hero', 'hero_back', 'head', 'stalk', 'swipe'):
    Image.open(f'out/renders/{n}.png').convert('RGB').save(f"out/pictures/{n.replace('_', '-')}.jpg", quality=90)
Image.open('out/renders/game.png').convert('RGB').save('out/pictures/game-camera.jpg', quality=90)
W = Image.new('RGB', (2010, 1000), 'white')
for i, n in enumerate('ab'): W.paste(Image.open(f'/root/gd/p/{n}.png').convert('RGB'), (1010 * i, 0))
W.save('out/pictures/godot-check.jpg', quality=88)

# Anatomy: before (pass 8) and after (pass 10) from the same cameras
A, B = Image.open('rev/an8.png'), Image.open('rev/an10.png')
W = Image.new('RGB', (6 * 406 + 12, 2 * 846), 'white'); d = ImageDraw.Draw(W)
for i, k in enumerate((0, 1, 3, 4, 5, 7, 8, 9, 10, 11)[:6] + (9, 11)):
    if i >= 6: continue
    box = (606 * (k % 4), 606 * (k // 4) + 36, 606 * (k % 4) + 600, 606 * (k // 4) + 600)
    for j, (im, t) in enumerate(((A, 'Before'), (B, 'After'))):
        W.paste(im.crop(box).resize((400, 376)), (12 + 406 * i, 36 + j * 412)); d.text((14 + 406 * i, 8 + j * 412), t + ': ' + ('hand, front', 'hand, outside', 'hand, above', 'front foot', 'front foot, above', 'knee')[i], fill=(30, 24, 34), font=F(20))
for i, k in enumerate((9, 11)):
    box = (606 * (k % 4), 606 * (k // 4) + 36, 606 * (k % 4) + 600, 606 * (k // 4) + 600)
    for j, (im, t) in enumerate(((A, 'Before'), (B, 'After'))):
        x = 12 + 608 * (2 * i + j)
        W.paste(im.crop(box).resize((600, 564)), (x, 36 + 2 * 412)); d.text((x, 8 + 2 * 412), t + ': ' + ('shoulder from behind', 'hips from behind')[i], fill=(30, 24, 34), font=F(20))
W.crop((0, 0, W.width, 36 + 824 + 570)).save('out/pictures/anatomy-before-after.jpg', quality=88)
