"""Close looks at the joints and appendages from angles the sheet does not draw. Usage: anatomy.py <out.png>"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, 'build')
from look import cam, scene, shot, workbench
from strider import AX, AY, GROUND, SCALE, build
VIEWS = [   # name, azimuth, elevation, centre as (front x, row, side x), width in u
    ('hand, front', 10, 5, (870, 1190, 190), 430), ('hand, outside', 80, 10, (870, 1190, 190), 430), ('hand, palm', 200, 5, (870, 1190, 190), 430), ('hand, above', 40, 55, (870, 1190, 190), 430),
    ('front foot', 40, 20, (760, 1700, 370), 420), ('front foot, above', 20, 65, (760, 1700, 370), 420), ('rear foot', 130, 15, (740, 1660, 1010), 420), ('knee', 60, 5, (690, 1150, 450), 360),
    ('shoulder, front', 30, 15, (660, 480, 440), 460), ('shoulder, back', 150, 25, (640, 480, 500), 460), ('hips, front', 30, 0, (560, 800, 630), 460), ('hips, back', 150, 15, (560, 800, 680), 460)]


def main(out):
    obs = scene(build()); workbench()
    W = Image.new('RGB', (4 * 606, 3 * 606), 'white'); d = ImageDraw.Draw(W)
    for i, (n, az, el, (x, r, y), w) in enumerate(VIEWS):
        for o in obs:       # leave out limbs that would stand in the way
            k = o.name.split('.')[0]; hand = k in ('palm', 'web', 'palm_skin', 'index', 'middle', 'ring', 'thumb', 'forearm') and '.L' in o.name
            o.hide_render = ('hand' in n and not hand) or ('foot' in n and not (k.startswith(n.split(',')[0].split()[0]) and '.L' in o.name)) or (n == 'knee' and not (k.startswith('front') and '.L' in o.name)) or ('hips' in n and k in ('upper_arm', 'forearm', 'palm', 'thorn_a', 'thorn_b', 'thorn_c', 'thorn_d', 'thorn_e'))
        cam(n, az, el, tuple(np.array([x - AX, y - AY, GROUND - r]) * SCALE), w * SCALE, (600, 600)); shot('/tmp/an.png')
        W.paste(Image.open('/tmp/an.png').convert('RGB'), (606 * (i % 4), 606 * (i // 4)))
        d.text((606 * (i % 4) + 10, 606 * (i // 4) + 8), n, fill=(30, 24, 34), font=ImageFont.load_default(24))
    W.save(out)


if __name__ == '__main__':
    main(sys.argv[1])
