"""Put the drawing, the model and the outline difference next to each other for the report. Usage: sheets.py [<godot picture> ...]"""
import json
import sys

from PIL import Image, ImageDraw, ImageFont

F = ImageFont.load_default
r, t = json.load(open('rev/snapfinal.json')), json.load(open('rev/top.json'))
pc = lambda d: f"{100 * d['iou']:.0f}%"


def lab(d, x, y, s, z=24):
    d.text((x, y), s, fill=(30, 24, 34), font=F(z))


def table(cols, out, H=560):
    """cols: (title, [three pictures])"""
    w = [round(c[1][0].width * H / c[1][0].height) for c in cols]
    im = Image.new('RGB', (sum(w) + 14 * (len(w) + 1), 3 * H + 150), 'white')
    d = ImageDraw.Draw(im)
    x = 14
    for (title, pics), cw in zip(cols, w):
        lab(d, x, 10, title)
        for i, p in enumerate(pics):
            p = p.resize((cw, H), Image.LANCZOS)
            im.paste(p, (x, 46 + i * (H + 40)))
        x += cw + 14
    lab(d, 14, 46 + H + 6, 'Model, rendered in Blender')
    lab(d, 14, 46 + 2 * H + 46, 'Difference: red is missing from the model, blue is extra')
    im.save(out, quality=88)


ref = lambda n: Image.open(f'ref/{n}.png').convert('RGB')
ren = lambda n: Image.open(f'out/renders/{n}.png').convert('RGB')
o = Image.open('rev/snapfinal_outline.png')
fw, sw, h = ref('front').width, ref('side').width, ref('front').height
table([(f"Sheet, front view. Overlap {pc(r['front'])}", [ref('front'), ren('front'), o.crop((0, 40, fw, 40 + h))]),
       (f"Sheet, side view. Overlap {pc(r['side'])}", [ref('side'), ren('side'), o.crop((fw, 40, fw + sw, 40 + h))])], 'out/pictures/compare-standing.jpg')
a = ref('top')
b = ren('top').resize(a.size)
im = Image.new('RGB', (2 * a.width + 42, 2 * a.height + 110), 'white')
d = ImageDraw.Draw(im)
for i, (s, p) in enumerate([('Sheet, top view', a), ('Model in flight, wings at the size of the standing views', b),
                            (f"Wings shrunk to the size drawn here. Overlap {pc(t['drawn_wing_size'])}", Image.open('rev/top_drawn_wing_size.png')),
                            (f"Wings at true size. Overlap {pc(t['true_wing_size'])}", Image.open('rev/top_true_wing_size.png'))]):
    x, y = 14 + (i % 2) * (a.width + 14), 46 + (i // 2) * (a.height + 50)
    lab(d, x, y - 36, s)
    im.paste(p, (x, y))
im.resize((im.width * 2 // 3, im.height * 2 // 3), Image.LANCZOS).save('out/pictures/compare-flight.jpg', quality=88)
P = [('Pass 1', 'pass1'), ('Pass 3', 'snap3'), ('Pass 7', 'v1'), ('Pass 12', 'snapfinal')]
im = Image.new('RGB', (4 * 560 + 62, 1200), 'white')
d = ImageDraw.Draw(im)
for i, (n, f) in enumerate(P):
    L, j, x = Image.open(f'rev/{f}_look.png'), json.load(open(f'rev/{f}.json')), 12 + i * 572
    im.paste(L.crop((0, 0, 900, 900)).resize((560, 560)), (x, 50))
    im.paste(L.crop((900, 900, 1800, 1800)).resize((560, 560)), (x, 625))
    lab(d, x, 12, f"{n}: front {pc(j['front'])}, side {pc(j['side'])}")
im.save('out/pictures/passes.jpg', quality=88)
for n in ('hero', 'hero_back', 'head', 'strike', 'flight', 'below'):
    ren(n).save(f'out/pictures/{n.replace("_", "-")}.jpg', quality=90)
g1 = ren('game')
w, h = g1.size
g1.crop((w // 4, h // 5, w * 3 // 4, h * 7 // 10)).resize((1440, 810), Image.LANCZOS).save('out/pictures/game-camera.jpg', quality=90)
god = [Image.open(p).convert('RGB') for p in sys.argv[1:] if p.endswith('.png')]
if god:
    im = Image.new('RGB', (sum(g.width for g in god), god[0].height))
    x = 0
    for g in god:
        im.paste(g, (x, 0))
        x += g.width
    im.resize((im.width * 2 // 3, im.height * 2 // 3), Image.LANCZOS).save('out/pictures/godot-check.jpg', quality=88)
