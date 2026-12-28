"""Put the drawing, the model and the outline difference next to each other for the report."""
import json
from PIL import Image, ImageDraw, ImageFont
F = lambda s: ImageFont.load_default(s)
S = 1.344; V = json.load(open('ref/views.json')); BG = (216, 208, 193)
def lab(d, x, y, t, s=22): d.text((x, y), t, fill=(30, 24, 34), font=F(s))
def compare(names, shots, overlays, out, titles):
    H = 480; rows = []
    cells = []
    for n, sh, ov in zip(names, shots, overlays):
        a = Image.open(f'ref/{n}.png').convert('RGB'); w = round(a.width * H / a.height)
        b = Image.open(f'out/renders/{sh}.png').convert('RGB'); cells.append((a.resize((w, H)), b.resize((w, round(b.height * w / b.width))), ov.resize((w, H)), w))
    W = sum(c[3] for c in cells) + 12 * (len(cells) + 1)
    im = Image.new('RGB', (W, 3 * H + 150), 'white'); d = ImageDraw.Draw(im); x = 12
    for (a, b, o, w), t in zip(cells, titles):
        lab(d, x, 10, t); im.paste(a, (x, 44)); im.paste(b, (x, 44 + H + 40 + max(0, (H - b.height) // 2))); im.paste(o, (x, 44 + 2 * H + 80)); x += w + 12
    lab(d, 12, 44 + H + 8, 'Model, rendered in Blender'); lab(d, 12, 44 + 2 * H + 48, 'Difference: red is missing from the model, blue is extra')
    im.save(out, quality=88)
def panels(path, names):
    im = Image.open(path); x = 0; out = []
    for n in names:
        w, h = Image.open(f'ref/{n}.png').size; out.append(im.crop((x, 30, x + w, 30 + h))); x += w
    return out
def pc(d, n): return f"{100 * d[n]['iou']:.0f}%"
r = json.load(open('rev/snapfinal.json')); u = json.load(open('rev/final_above.json'))['posed']
compare(['front', 'side', 'back'], ['front', 'side', 'back'], panels('rev/snapfinal_outline.png', ['front', 'side', 'back']), 'out/pictures/compare-standing.jpg', [f'Sheet: {n} view. Overlap {pc(r, n)}' for n in ('front', 'side', 'back')])
compare(['top', 'bottom'], ['top', 'bottom'], panels('rev/final_above_posed.png', ['top', 'bottom']), 'out/pictures/compare-above.jpg', [f'Sheet: {n} view. Overlap {pc(u, n)}, model re-posed' for n in ('top', 'bottom')])
P = [('Pass 1', 'pass1'), ('Pass 3', 'snap3'), ('Pass 5', 'snap5'), ('Final', 'snapfinal')]
im = Image.new('RGB', (4 * 560 + 60, 1180), 'white'); d = ImageDraw.Draw(im)
for i, (t, f) in enumerate(P):
    L = Image.open(f'rev/{f}_look.png'); j = json.load(open(f'rev/{f}.json')); x = 12 + i * 572
    im.paste(L.crop((0, 0, 900, 900)).resize((560, 560)), (x, 50)); im.paste(L.crop((0, 900, 900, 1800)).resize((560, 560)), (x, 615))
    lab(d, x, 12, f"{t}: front {pc(j, 'front')}, side {pc(j, 'side')}, back {pc(j, 'back')}")
im.save('out/pictures/passes.jpg', quality=88)
for n in ('hero', 'hero_back', 'head', 'swipe'): Image.open(f'out/renders/{n}.png').convert('RGB').save(f'out/pictures/{n.replace("_", "-")}.jpg', quality=90)
Image.open('out/renders/game.png').convert('RGB').save('out/pictures/game-camera.jpg', quality=90)
a, b = [Image.open(f'/root/gd/p/{n}.png').convert('RGB') for n in 'ab']; im = Image.new('RGB', (2200, 900)); im.paste(a, (0, 0)); im.paste(b, (1100, 0)); im.save('out/pictures/godot-check.jpg', quality=88)
