"""Brightness (L*, 0 to 100) of the parts that must not outshine heroes, read from the 25 m picture in sunlit spots.
Usage: check_values.py BATTLE_PNG"""
import sys, cv2, numpy as np
im = cv2.imread(sys.argv[1]); L = cv2.cvtColor(im.astype(np.float32) / 255, cv2.COLOR_BGR2Lab)[..., 0]
SPOTS = dict(deck=(420, 540, 580, 640), near_tent=(1260, 560, 1460, 660), far_tent=(1330, 210, 1385, 310), rail_top=(1500, 670, 1690, 676),
             hull_plate=(330, 760, 460, 820), blue_hero=(636, 425, 655, 470), yellow_hero=(770, 290, 790, 330), aura_on_ground=(800, 1000, 960, 1060))
for n, (a, b, c, d) in SPOTS.items():
    q = L[b:d, a:c]; print("%-12s typical %.0f  bright end %.0f" % (n, np.median(q), np.percentile(q, 95)))
