"""Close-ups of the sheet beside the model from the same angle. Usage: closeup.py <out.png> [raw]"""
import sys
sys.path.insert(0, 'build')
from look import *
from PIL import Image, ImageDraw
V = json.load(open('ref/views.json')); sheet = Image.open('ref/sheet.jpg').convert('RGB')
# name: view, centre (across, up) in u, half size in u
C = dict(face_f=('front', 0, 152, 55), face_s=('side', -180, 152, 48), arm_f=('front', 130, 75, 85), arm_s=('side', -140, 72, 85), legs_s=('side', 55, 52, 92))
if __name__ == '__main__':
    scene(build()); workbench(); N = 480
    names = sys.argv[2:] or list(C); W = Image.new('RGB', (N * len(names), 2 * N))
    for i, n in enumerate(names):
        v, a, z, h = C[n]; ax, g = V[v]['axis'], V[v]['ground']
        W.paste(sheet.crop([round(ax + a - h), round(g - z - h), round(ax + a + h), round(g - z + h)]).resize((N, N), Image.LANCZOS), (i * N, 0))
        cam(n, 0 if v == 'front' else 90, 0, (a * SCALE, 0, z * SCALE) if v == 'front' else (0, a * SCALE, z * SCALE), 2 * h * SCALE, (N, N)); shot(f'/tmp/c_{n}.png'); W.paste(Image.open(f'/tmp/c_{n}.png').convert('RGB'), (i * N, N))
    W.save(sys.argv[1])
