"""Close-ups for the limb and face passes: the sheet, pass 6, and the model now. Uses the pictures closeup.py made."""
from PIL import Image, ImageDraw, ImageFont
a, b = Image.open('rev/c6.png').convert('RGB'), Image.open('rev/c10.png').convert('RGB'); N = 480
for name, cols in (('face', (0, 1)), ('limbs', (2, 3, 4))):
    im = Image.new('RGB', (len(cols) * (N + 10) + 10, 3 * (N + 36)), 'white'); d = ImageDraw.Draw(im)
    for r, (t, src, y) in enumerate((('Sheet', a, 0), ('Before (pass 6)', a, N), ('Now', b, N))):
        d.text((10, r * (N + 36) + 4), t, fill='black', font=ImageFont.load_default(22))
        for i, c in enumerate(cols): im.paste(src.crop((c * N, y, c * N + N, y + N)), (10 + i * (N + 10), r * (N + 36) + 34))
    im.save(f'out/pictures/before-after-{name}.jpg', quality=88)
