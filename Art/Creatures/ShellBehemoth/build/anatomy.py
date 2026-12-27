"""Close-ups of the appendages from angles the sheet doesn't show. Usage: anatomy.py <out.png> [pose]"""
import sys
sys.path.insert(0, 'build')
from look import *
from PIL import Image
# name: azimuth, elevation, centre in u, width in u, name parts to show alone (None shows all)
ARM = ('collar', 'upper_arm', 'forearm', 'palm', 'finger', 'thumb', 'hinge', 'wrist', 'palm_spine')
S = [('claw outside', 100, 8, (150, -135, 75), 190, ARM), ('claw front', 10, 10, (140, -140, 75), 190, ARM), ('claw inside', 285, 8, (130, -140, 75), 190, ARM), ('claw top', 30, 65, (135, -140, 75), 190, ARM),
     ('mid leg', 75, 8, (95, 0, 58), 150, ('thigh_mid', 'shin_mid', 'foot_mid', 'toe_mid', 'knee_mid', 'socket_mid')), ('rear leg back', 140, 10, (95, 105, 58), 150, ('thigh_rear', 'shin_rear', 'foot_rear', 'toe_rear', 'knee_rear', 'socket_rear')),
     ('neck', 60, 12, (0, -130, 150), 170, ('neck', 'skull', 'helmet', 'jaw', 'horn', 'eye', 'body', 'plastron')), ('tail', 110, 14, (0, 145, 110), 150, ('tail', 'body'))]
if __name__ == '__main__':
    parts = build(); N = 520; W = Image.new('RGB', (4 * N, 2 * N))
    for i, (n, az, el, c, w, keep) in enumerate(S):
        scene([p for p in parts if p.name.startswith(keep) and not (p.name.endswith('.R') and i < 6)]); workbench()
        cam('c', az, el, tuple(x * SCALE for x in c), w * SCALE, (N, N)); shot('/tmp/an.png'); W.paste(Image.open('/tmp/an.png').convert('RGB'), (i % 4 * N, i // 4 * N))
    W.save(sys.argv[1])
