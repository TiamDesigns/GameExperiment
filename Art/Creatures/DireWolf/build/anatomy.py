"""Before and after of the anatomy passes: hand and foot beside the sheet, arm and leg, and the reared-up torso."""
from PIL import Image, ImageDraw, ImageFont
S = 1.344; im = Image.open('ref/sheet.jpg').convert('RGB'); f = ImageFont.load_default(26)
OLD, NEW = 'rev/v2/out/renders', 'out/renders'
def fit(a, w, h):
    k = max(w / a.width, h / a.height); a = a.resize((round(a.width * k), round(a.height * k)), Image.LANCZOS)
    x, y = (a.width - w) // 2, (a.height - h) // 2; return a.crop((x, y, x + w, y + h))
c = lambda b: im.crop([round(v * S) for v in b])
r = lambda d, n, b=None: (lambda a: a.crop(b) if b else a)(Image.open(f'{d}/{n}.png').convert('RGB'))
def front(d):       # same crop of the front render: two pixels per sheet unit, box starts at (70, 165)
    return r(d, 'front', [round(2 * v) for v in (480 - 70, 480 - 165, 605 - 70, 655 - 165)])
rows = [('Hand, front', c((480, 480, 605, 655)), front(OLD), front(NEW)), ('Back of the hand', None, r(OLD, 'hand', (220, 300, 820, 850)), r(NEW, 'hand', (220, 300, 820, 850))),
        ('Foot', c((230, 555, 330, 650)), r(OLD, 'foot', (230, 220, 900, 800)), r(NEW, 'foot', (230, 220, 900, 800))),
        ('Arm', c((455, 235, 600, 500)), r(OLD, 'arm', (100, 100, 750, 850)), r(NEW, 'arm', (100, 100, 750, 850))),
        ('Reared up', None, r(OLD, 'swipe', (250, 50, 1050, 850)), r(NEW, 'swipe', (250, 50, 1050, 850)))]
W, H = 560, 520
out = Image.new('RGB', (3 * W + 40, len(rows) * (H + 44) + 6), 'white'); d = ImageDraw.Draw(out)
for j, (t, *cells) in enumerate(rows):
    for i, (h, a) in enumerate(zip(('sheet', 'before', 'after'), cells)):
        x, y = 10 + i * (W + 10), j * (H + 44)
        d.text((x, y + 6), f'{t}, {h}' if a else f'{t}: not drawn on the sheet', fill='black', font=f)
        if a: out.paste(fit(a, W, H), (x, y + 40))
out.save('out/pictures/anatomy-before-after.jpg', quality=86)
