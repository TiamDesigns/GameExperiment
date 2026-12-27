"""Before and after of the face, hand and foot next to the same crop of the sheet."""
from PIL import Image, ImageDraw, ImageFont
S = 1.344; im = Image.open('ref/sheet.jpg').convert('RGB')
c = lambda b, s: im.crop([round(v * S) for v in b]).resize(s, Image.LANCZOS)
u = 230     # sheet units per metre
cy, z = 1020 - 1.05 * u, 641 - 1.52 * u
E_ = {'Sheet': [c((337.5 - 86.25, z - 87.25, 337.5 + 86.25, z + 85.25), (600, 600)), c((cy - 97.75, z - 83.1, cy + 97.75, z + 83.1), (706, 600))]}
for t, d in (('Before', 'rev/v1/out/renders'), ('After', 'out/renders')):
    E_[t] = [Image.open(f'{d}/face.png').convert('RGB').resize((600, 600)), Image.open(f'{d}/faceside.png').convert('RGB').resize((706, 600))]
W = Image.new('RGB', (1330, 1930), 'white'); d = ImageDraw.Draw(W); f = ImageFont.load_default(24)
for i, (t, (a, b)) in enumerate(E_.items()):
    W.paste(a, (8, 38 + i * 640)); W.paste(b, (616, 38 + i * 640)); d.text((10, 6 + i * 640), t, fill='black', font=f)
W.save('out/pictures/face-before-after.jpg', quality=88)
W = Image.new('RGB', (1500, 1080), 'white'); d = ImageDraw.Draw(W)
for i, (t, p) in enumerate((('Before', 'rev/v1/out/renders'), ('After', 'out/renders'))):
    d.text((10 + 750 * i, 6), t, fill='black', font=f)
    W.paste(Image.open(f'{p}/hand.png').convert('RGB').crop((150, 200, 850, 900)).resize((736, 520)) if 0 else Image.open(f'{p}/hand.png').convert('RGB').crop((150, 300, 850, 800)).resize((736, 526)), (8 + 750 * i, 38))
    W.paste(Image.open(f'{p}/foot.png').convert('RGB').crop((130, 150, 1000, 750)).resize((736, 507)), (8 + 750 * i, 570))
W.save('out/pictures/limbs-before-after.jpg', quality=88)
