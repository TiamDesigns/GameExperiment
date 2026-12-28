"""Put the drawing, the model and the outline difference next to each other for the report."""
import json
from PIL import Image, ImageDraw, ImageFont
F = ImageFont.load_default
r = json.load(open('rev/snapfinal.json')); r['top'] = json.load(open('rev/final_above.json'))['posed']['top']
o = Image.open('rev/snapfinal_outline.png'); t = Image.open('rev/final_above_posed.png'); H = 400
cells = []; x = 0
for n in ('front', 'side', 'top'):
    a = Image.open(f'ref/{n}.png'); w, h = a.size; W = round(w * H / h)
    d = o.crop((x, 60, x + 2 * w, 60 + 2 * h)) if n != 'top' else t.crop((0, 60, 2 * w, 60 + 2 * h)); x += 2 * w
    cells.append((n, [i.convert('RGB').resize((W, H), Image.LANCZOS) for i in (a, Image.open(f'out/renders/{n}.png'), d)], W))
im = Image.new('RGB', (sum(c[2] for c in cells) + 48, 3 * H + 120), 'white'); d = ImageDraw.Draw(im); x = 12
for n, i, w in cells:
    d.text((x, 8), f"Sheet, {n} view" + (' (model re-posed)' if n == 'top' else ''), fill='black', font=F(20)); d.text((x, 48 + H), f"Model: {r[n]['iou']:.1%} overlap", fill='black', font=F(20)); d.text((x, 88 + 2 * H), 'Red = missing, blue = extra', fill='black', font=F(20))
    for k, p in enumerate(i): im.paste(p, (x, 36 + k * (H + 40)))
    x += w + 12
im.save('out/pictures/compare.jpg', quality=90)
P = [('Pass 1', 'pass1'), ('Pass 2', 'snap2'), ('Pass 3', 'snap3'), ('Final', 'snapfinal')]
im = Image.new('RGB', (4 * 500 + 60, 1050), 'white'); d = ImageDraw.Draw(im)
for i, (t, f) in enumerate(P):
    L = Image.open(f'rev/{f}_look.png'); j = json.load(open(f'rev/{f}.json')); x = 12 + i * 512
    im.paste(L.crop((0, 100, 700, 600)).resize((500, 357)), (x, 44)); im.paste(L.crop((1400, 700, 2100, 1400)).resize((500, 500)), (x, 410))
    d.text((x, 8), f"{t}: front {j['front']['iou']:.0%}, side {j['side']['iou']:.0%}", fill='black', font=F(22))
im.crop((0, 0, im.width, 920)).save('out/pictures/passes.jpg', quality=88)
for n in ('hero', 'hero_back', 'head', 'threat', 'game'):
    Image.open(f'out/renders/{n}.png').convert('RGB').save(f"out/pictures/{dict(game='game-camera').get(n, n.replace('_', '-'))}.jpg", quality=90)
a, b = (Image.open(f'/tmp/gd/proj/{n}.png').convert('RGB') for n in 'ab'); im = Image.new('RGB', (2000, 800)); im.paste(a, (0, 0)); im.paste(b, (1000, 0)); im.save('out/pictures/godot-check.jpg', quality=88)
