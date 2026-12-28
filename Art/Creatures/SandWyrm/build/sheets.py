"""Put the drawing, the model and the outline difference next to each other for the report."""
import json
from PIL import Image, ImageDraw, ImageFont
r = json.load(open('rev/final.json'))
order = list(r)
view = lambda n: n.split()[0]
im = Image.open('rev/final_outline.png'); x = 0; over = {}
for n in order:
    w, h = Image.open(f'ref/{view(n)}.png').size
    over[n] = im.crop((x, 30, x + 2 * w, 30 + 2 * h)); x += 2 * w
def lab(d, x, y, t, s=22): d.text((x, y), t, fill=(30, 24, 34), font=ImageFont.load_default(s))
def compare(cells, out, H=520):
    W = 12; got = []
    for n, shot, t in cells:
        a = Image.open(f'ref/{view(n)}.png').convert('RGB'); w = round(a.width * H / a.height)
        got.append([a.resize((w, H), 3), Image.open(f'out/renders/{shot}.png').convert('RGB').resize((w, H), 1), over[n].resize((w, H), 1), t]); W += w + 12
    im = Image.new('RGB', (W, 3 * H + 140), 'white'); d = ImageDraw.Draw(im); x = 12
    for a, b, o, t in got:
        lab(d, x, 10, t); im.paste(a, (x, 42)); im.paste(b, (x, 82 + H)); im.paste(o, (x, 122 + 2 * H)); x += a.width + 12
    lab(d, 12, 50 + H, 'Model, rendered in Blender'); lab(d, 12, 90 + 2 * H, 'Difference: red is missing from the model, blue is extra')
    im.save(out, quality=86)
pc = lambda n: f"{100 * r[n]['iou']:.0f}%"
compare([('side', 'side', f'Sheet: side view. Overlap {pc("side")}')], 'out/pictures/compare-side.jpg', 560)
compare([('front re-posed', 'front', f'Sheet: front. Overlap {pc("front re-posed")}, re-posed'), ('top re-posed', 'top', f'Sheet: top. Overlap {pc("top re-posed")}, model re-posed')], 'out/pictures/compare-front-top.jpg')
P = [('Pass 1', 'pass1'), ('Pass 2', 'pass2'), ('Pass 3', 'pass3'), ('Pass 4', 'pass4'), ('Pass 7', 'pass7'), ('Pass 9', 'final')]
im = Image.new('RGB', (6 * 420 + 12, 880), 'white'); d = ImageDraw.Draw(im)
for i, (t, f) in enumerate(P):
    L = Image.open(f'rev/{f}_look.png'); j = json.load(open(f'rev/{f}.json')); x = 12 + i * 420
    im.paste(L.crop((1800, 0, 2700, 900)).resize((410, 410)), (x, 45)); im.paste(L.crop((0, 900, 900, 1800)).resize((410, 410)), (x, 460)); lab(d, x, 12, f"{t}: side {100 * j['side']['iou']:.0f}%")
im.save('out/pictures/passes.jpg', quality=86)
for n in ('hero', 'hero_back', 'head', 'strike', 'game', 'straight'): Image.open(f'out/renders/{n}.png').convert('RGB').save(f'out/pictures/{n.replace("_", "-")}.jpg', quality=88)
