"""Close looks at the left hand from six sides. Usage: look_hand.py <out.png>"""
import sys
sys.path.insert(0, 'build')
from PIL import Image
from look import cam, scene, shot, workbench
from pose import apply, load, solve
from score import is_smoke
from wraith import SCALE, build
import numpy as np
P, base = load(), build()
ims = []
for n, az, el, ps, side in [('front', 0, 0, 'hover', 'L'), ('near', 90, 0, 'glide', 'L'), ('far', 90, 0, 'glide', 'R'), ('top', 0, 89.9, 'above', 'L'), ('under', 0, -89.9, 'above', 'L'), ('q', 40, 25, 'glide', 'L')]:
    q = [p for p in apply(base, P[ps]) if not is_smoke(p) and (n != 'far' or not p.name.endswith('.L')) and (n != 'under' or p.name.endswith('.L'))]
    c = np.mean([p.v.mean(0) for p in q if p.name.startswith(('palm', 'middle', 'claw_middle')) and p.name.endswith(side)], 0) * SCALE
    scene(q); workbench(); cam(n, az, el, tuple(c), .8, (640, 640)); shot(f'/tmp/h_{n}.png'); ims.append(Image.open(f'/tmp/h_{n}.png').convert('RGB'))
W = Image.new('RGB', (1920, 1280))
for i, m in enumerate(ims):
    W.paste(m, (640 * (i % 3), 640 * (i // 3)))
W.save(sys.argv[1])
