"""Every size of the train, in metres. Measured from the sheet unless the comment says otherwise."""
import math
from nt_kit import V

CAR_LEN = 16.0        # chosen for gameplay: 10 m battle floor plus a 5 m station zone
GAP = 0.8             # same as CarGapCm in TrainSettings.csv
DECK_Z = 4.4          # ladder and crew height in the 3/4 view
WAIST_Z = 1.6
BOTTOM_Z = 1.0
DECK_HW = 5.0         # front view: the deck is 0.78 of the full width
WAIST_HW = 6.6
BOTTOM_HW = 6.0
GANG_HW = 1.5         # flat part of each end. Narrow, so cars can turn 30 degrees before they touch
OPEN_HW = 2.45        # half width of the opening in the rails between cars
CHAMFER = math.tan(math.radians(15))   # gameplay: the end corners are cut back so cars can turn 30 degrees
TRACK_Y = 4.2         # two parallel tracks, front view
GAUGE = 1.5           # matches the 75 cm half gauge in the game's train test
WHEEL_R = 0.5
LADDER_X = 5.1
DOOR_HW, DOOR_Z0, DOOR_Z1 = 1.6, 1.3, 3.4
DORMER_HW, DORMER_Y, DORMER_Z0, DORMER_Z1 = 3.35, 6.72, 1.05, 3.62
HATCH_X, HATCH_LX, HATCH_HW = -0.3, 3.0, 1.38   # fuel hole in the engine deck: centre, half length, half width. The width leaves 3 m to walk on each side
HATCH_RIM = 0.42
RIM_H = 0.1          # how far the rim stands above the deck
PIT_Z = 2.35          # bottom of the fuel pit
STACK_X = 7.3         # main chimney, measured from the second concept through its fitted camera

H = CAR_LEN / 2


def end_x(y):
    return H - max(0.0, abs(y) - GANG_HW) * CHAMFER


def car_rings():
    out = []
    for hw, z in ((BOTTOM_HW, BOTTOM_Z), (WAIST_HW, WAIST_Z), (DECK_HW, DECK_Z)):
        x = end_x(hw)
        out.append([V((H, -GANG_HW, z)), V((H, GANG_HW, z)), V((x, hw, z)), V((-x, hw, z)),
                    V((-H, GANG_HW, z)), V((-H, -GANG_HW, z)), V((-x, -hw, z)), V((x, -hw, z))])
    return out


def engine_rings():
    out = []
    for hw, z, fx in ((BOTTOM_HW, BOTTOM_Z, 7.6), (WAIST_HW, WAIST_Z, 8.0), (DECK_HW, DECK_Z, 6.6)):
        x = end_x(hw)
        out.append([V((fx, -hw, z)), V((fx, hw, z)), V((-x, hw, z)), V((-H, GANG_HW, z)), V((-H, -GANG_HW, z)), V((-x, -hw, z))])
    return out


# Prow. "o" is the outer corner (y > 0) and "c" is on the centre line.
HEAD_To, HEAD_Tc = V((8.0, 3.6, DECK_Z)), V((10.2, 0, DECK_Z))
HEAD_Bo, HEAD_Bc = V((8.97, 4.3, 2.9)), V((11.6, 0, 2.9))
BEAK_TIP, BEAK_TIP2 = V((16.2, 0, 0.62)), V((15.7, 0, 0.34))
BEAK_Co, BEAK_Co2 = V((8.3, 5.7, 1.15)), V((8.2, 5.35, 0.8))
NOSE_LEN = BEAK_TIP.x - H


def mir(p):
    return V((p.x, -p.y, p.z))


def visor(u, v, s=1):
    """Point on the visor face. u runs from the centre line out, v from the brow up."""
    p = HEAD_Bc.lerp(HEAD_Bo, u).lerp(HEAD_Tc.lerp(HEAD_To, u), v)
    return p if s > 0 else mir(p)


def inset(pts, d):
    """Moves each side of a flat polygon inwards. d[i] is for the side from point i to the next, in metres."""
    n = (pts[1] - pts[0]).cross(pts[2] - pts[0]).normalized(); k = len(pts)
    e = [(pts[(i + 1) % k] - pts[i]).normalized() for i in range(k)]
    ins = [n.cross(q) for q in e]
    out = []
    for i in range(k):                                # corner i lies between side i-1 and side i
        a, b = i - 1, i; s = e[a].cross(e[b]).dot(n)
        out.append(pts[i] + (e[b] * d[a] - e[a] * d[b]) * (1 / s))
    return out


def window(s=1):
    """Opening in the visor. Its sides run parallel to the bronze bars round it, so the iron margin is the same width everywhere."""
    q = inset([HEAD_Bc, HEAD_Bo, HEAD_To, HEAD_Tc], (0.53, 0.5, 0.53, 0.5))
    return q if s > 0 else [mir(v) for v in q]

SLOPE_N = V((0, DECK_Z - WAIST_Z, WAIST_HW - DECK_HW)).normalized()


def slope(x, t, s=1, lift=0.0):
    """Point on the sloped side. t = 0 at the waist and 1 at the deck. s picks the side."""
    p = V((x, WAIST_HW + (DECK_HW - WAIST_HW) * t, WAIST_Z + (DECK_Z - WAIST_Z) * t)) + SLOPE_N * lift
    return p if s > 0 else mir(p)


def slope_n(s=1):
    return SLOPE_N if s > 0 else mir(SLOPE_N)
