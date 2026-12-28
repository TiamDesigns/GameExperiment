"""Before and after pictures. Usage: before_after.py <before folder> <before label> <after label> <out.jpg> <shot>...   The folders hold renders/<shot>.png."""
import sys

from PIL import Image, ImageDraw, ImageFont

old, a, b, out, *shots = sys.argv[1:]
W = Image.new('RGB', (len(shots) * 610 + 10, 1290), 'white')
d = ImageDraw.Draw(W)
for r, (o, t) in enumerate(((old, a), ('out', b))):
    d.text((10, 8 + r * 645), t, fill='black', font=ImageFont.load_default(24))
    for i, n in enumerate(shots):
        im = Image.open(f'{o}/renders/{n}.png').convert('RGB')
        im.thumbnail((600, 600))
        W.paste(im, (10 + i * 610, 42 + r * 645))
W.save(out, quality=88)
