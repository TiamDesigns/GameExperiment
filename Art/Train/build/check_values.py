"""Brightness (L*, 0 to 100) of the parts that must not outshine heroes, read from the 25 m picture in sunlit spots.
Usage: check_values.py BATTLE_PNG"""
import sys, cv2, numpy as np
im = cv2.imread(sys.argv[1]); L = cv2.cvtColor(im.astype(np.float32) / 255, cv2.COLOR_BGR2Lab)[..., 0]
SPOTS = dict(deck=(440, 360, 610, 500), near_tent=(1260, 560, 1460, 660), far_tent=(1330, 210, 1385, 300), rail_top=(1500, 673, 1690, 679),
             armor_plate=(12, 585, 21, 615), post=(1548, 590, 1558, 612), yellow_hero=(768, 290, 792, 330), blue_hero=(636, 425, 655, 470))
for n, (a, b, c, d) in SPOTS.items():
    q = L[b:d, a:c]; print("%-12s typical %.0f  bright end %.0f" % (n, np.median(q), np.percentile(q, 95)))
