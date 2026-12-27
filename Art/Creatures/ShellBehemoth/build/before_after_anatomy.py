"""Appendage close-ups for the anatomy passes: pass 8 above, the model now below. Uses the pictures anatomy.py made."""
from PIL import Image, ImageDraw, ImageFont
a, b = Image.open('rev/an8.png').convert('RGB'), Image.open('rev/an12.png').convert('RGB'); N = 520
for name, cells in (('claws', (1, 0, 3)), ('legs-neck-tail', (5, 6, 7))):
    im = Image.new('RGB', (3 * (N + 10) + 10, 2 * (N + 36)), 'white'); d = ImageDraw.Draw(im)
    for r, (t, src) in enumerate((('Before (pass 8)', a), ('Now (pass 10)', b))):
        d.text((10, r * (N + 36) + 4), t, fill='black', font=ImageFont.load_default(22))
        for i, c in enumerate(cells): im.paste(src.crop((c % 4 * N, c // 4 * N, c % 4 * N + N, c // 4 * N + N)), (10 + i * (N + 10), r * (N + 36) + 34))
    im.save(f'out/pictures/before-after-{name}.jpg', quality=88)
