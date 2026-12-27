"""Put the drawing, the model and the outline difference next to each other for the report."""
import json

from PIL import Image, ImageDraw, ImageFont

F = lambda s: ImageFont.load_default(s)
OUT = 'out/pictures/'
r = json.load(open('rev/snapfinal.json'))
pc = lambda d, n: f"{100 * d[n]['iou']:.0f}%"


def lab(d, x, y, t, s=22):
    d.text((x, y), t, fill=(30, 24, 34), font=F(s))


def panels(path):
    """Cut score.py's picture back into one difference image per view."""
    im = Image.open(path).convert('RGB')
    size = {n: tuple(v + 48 for v in Image.open(f'ref/{n}.png').size) for n in ('front', 'side', 'back', 'top', 'bottom')}
    out, x, y = {}, 0, 30
    for n, (w, h) in size.items():
        if n == 'top':
            x, y = 0, 60 + size['front'][1]
        out[n] = im.crop((x + 24, y + 24, x + w - 24, y + h - 24))
        x += w
    return out


def compare(names, out, H):
    P = panels('rev/snapfinal_outline.png')
    cells = []
    for n in names:
        a = Image.open(f'ref/{n}.png').convert('RGB')
        w = round(a.width * H / a.height)
        cells.append((n, w, [i.resize((w, H)) for i in (a, Image.open(f'out/renders/{n}.png').convert('RGB'), P[n])]))
    im = Image.new('RGB', (sum(c[1] for c in cells) + 12 * (len(cells) + 1), 3 * H + 130), 'white')
    d = ImageDraw.Draw(im)
    x = 12
    for n, w, rows in cells:
        lab(d, x, 8, f'Sheet: {n} view. Body overlap {pc(r, n)}')
        for i, c in enumerate(rows):
            im.paste(c, (x, 40 + i * (H + 40)))
        x += w + 12
    lab(d, 12, 48 + H, 'Model, rendered in Blender')
    lab(d, 12, 88 + 2 * H, 'Difference of the solid body: red is missing from the model, blue is extra')
    im.save(OUT + out, quality=86)


compare(['front', 'side', 'back'], 'compare-standing.jpg', 470)
compare(['top', 'bottom'], 'compare-above.jpg', 480)
im = Image.new('RGB', (4 * 560 + 60, 1180), 'white')
d = ImageDraw.Draw(im)
for i, (t, f) in enumerate([('Pass 1', 'pass1'), ('Pass 5', 'snap5'), ('Pass 8', 'v8'), ('Pass 13', 'snapfinal')]):
    L = Image.open(f'rev/{f}_look.png').convert('RGB')
    j = json.load(open(f'rev/{f}.json'))
    x = 12 + i * 572
    im.paste(L.crop((0, 0, 900, 900)).resize((560, 560)), (x, 50))
    im.paste(L.crop((900, 0, 1800, 900)).resize((560, 560)), (x, 615))
    lab(d, x, 12, f"{t}: front {pc(j, 'front')}, side {pc(j, 'side')}, back {pc(j, 'back')}")
im.save(OUT + 'passes.jpg', quality=86)
for n in ('hero', 'hero_back', 'hover', 'head', 'lunge', 'hand'):
    Image.open(f'out/renders/{n}.png').convert('RGB').save(f'{OUT}{n.replace("_", "-")}.jpg', quality=90)
Image.open('out/renders/game.png').convert('RGB').save(OUT + 'game-camera.jpg', quality=90)
