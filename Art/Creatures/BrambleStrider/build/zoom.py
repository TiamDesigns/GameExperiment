"""Drawing and model side by side, close up, at the same scale. Usage: zoom.py <limbs|face> <out.png>"""
import json
import sys
from PIL import Image
sys.path.insert(0, 'build')
from look import SCALE, cam, scene, shot, workbench
from strider import build
from zoom_boxes import CROPS
VIEWS = json.load(open('ref/views.json'))


def main(kind, out):
    scene(build()); workbench()
    full = {}
    for n in ('front', 'side'):
        w, h = Image.open(f'ref/{n}.png').size
        v = VIEWS[n]
        a, z = (w / 2 - v['axis']) * SCALE, (v['ground'] - h / 2) * SCALE
        cam(n, 0 if n == 'front' else 90, 0, (a, 0, z) if n == 'front' else (0, a, z), max(w, h) * SCALE, (w * 2, h * 2))
        shot(f'/tmp/z_{n}.png')
        full[n] = Image.open(f'ref/{n}.png').convert('RGB').resize((w * 2, h * 2)), Image.open(f'/tmp/z_{n}.png').convert('RGB')
    ims = []
    for n, b, H in CROPS[kind]:
        for im in full[n]:
            c = im.crop([2 * x for x in b]); ims.append(c.resize((round(c.width * H / c.height), H), 3))
    if kind == 'face':
        for n, az, el in (('q', 40, 8), ('t', 25, 45)):
            cam(n, az, el, (0, -.78, 2.66), .75, (900, 900)); shot(f'/tmp/z_{n}.png'); ims.append(Image.open(f'/tmp/z_{n}.png').convert('RGB'))
    W = Image.new('RGB', (sum(i.width + 6 for i in ims), max(i.height for i in ims)), 'white'); x = 0
    for i in ims: W.paste(i, (x, 0)); x += i.width + 6
    W.save(out)


main(*sys.argv[1:3])
