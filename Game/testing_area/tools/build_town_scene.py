"""Writes world/test_town.tscn, the first layout of the test town, from Tiam's sample town.

Only needed to start over. After that, move things in the Godot editor instead, because running this
again replaces the scene. Run:  python build_town_scene.py ART_FOLDER
It also copies the models it uses into models/, so the testing area works on its own.
"""
import math
import os
import shutil
import sys

ART = sys.argv[1]
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
RAIL_Y = -14.0        # Where the line runs, in the sample town's coordinates (Y is north).

PLACES = [  # name, x, y, turn in degrees, scale
    ("Rail_StationHall", -19, -2.6), ("Rail_SignalShrine", -8.9, -5.4), ("Rail_SignalShrine", 9.8, -5.6), ("Rail_TownGate", 40, RAIL_Y, 90),
    ("House_StationTower", -35, 1.2), ("House_WindCatcher", 14.5, .4), ("House_DomedBazaar", 27, 3.2),
    ("House_TallGable", -21.8, 13.8), ("House_TeaPagoda", -11.5, 14.4), ("House_CliffShrine", 13.8, 14), ("House_CornerInn", 13.5, 28.5),
    ("House_Workshop", -13.5, 28), ("Town_Paifang", 0, 21.8), ("Town_RailTorii", 0, -4.6), ("Town_MoonGate", -13.2, 7.3),
    ("Town_Fountain", 0, 12.5), ("Town_StallFruit", -6.4, 9, 25), ("Town_StallWares", 6.5, 9, -25), ("Town_LanternString", 0, 6.9),
    ("Town_SignPost", 4.4, 2.7), ("Town_Cart", 10.6, 6.2, 12), ("Shrine_SacredFlame", 5.3, 14.7), ("Prop_CrateStack", -11, 2.6, 10),
    ("Town_StreetLamp", -9.4, 3.2), ("Town_StreetLamp", 9.4, 2.8), ("Town_StreetLamp", -27.5, 3), ("Town_StreetLamp", 21, -2.7),
    ("Town_StreetLamp", -5.5, 17.4), ("Town_StreetLamp", 5.5, 17.4), ("Town_Banner", -6.2, -4.6), ("Town_Banner", 6.2, -4.6),
    ("Town_Brazier", 10.5, 10.6), ("Town_Brazier", -2.6, 25), ("Town_Brazier", 2.6, 25), ("Prop_RuneCrate", 8, -2.6, 15),
    ("Town_ClayJars", 17.3, -4.4), ("Town_ClayJars", -7.2, 6.4, 60),
    # A wall to walk behind.
    ("Town_WallSegment", 25, -5.4), ("Town_WallSegment", 31.2, -5.4), ("Town_WallSegment", 37.4, -5.4),
    # A small wood to walk through.
    ("Tree_Oak", 27, 19), ("Tree_Oak", 33.5, 24.5, 90), ("Tree_Maple", 31, 18, 30), ("Tree_CloudPine", 25.5, 25.5), ("Tree_Blossom", 29.5, 28),
    ("Tree_Oak", 38, 19, 200), ("Tree_Maple", 37, 28.5, 120), ("Tree_CloudPine", 34.6, 16.4, 40), ("Tree_Cypress", 24, 21.8), ("Tree_Cypress", 41, 24),
    ("Tree_Blossom", -7.8, 18.6), ("Tree_CloudPine", -28.5, 21.8), ("Tree_Maple", -21, 25, 30), ("Tree_Oak", -33, 14), ("Tree_Cypress", 20, 21),
    # South of the line: ruins, rocks and open ground for movement tests.
    ("Ruin_Portal", -20, -30), ("Ruin_Viaduct", -34, -27, 8), ("Ruin_Column", -13, -27), ("Ruin_Column", -26, -33), ("Rock_Arch", 30, -29, -15),
    ("Rock_CliffWall", 21, -36), ("Rock_Boulder_A", -11, -31), ("Rock_Cluster", 24, -24.5, 90), ("Rock_Crystals", 36, -24), ("Tree_Dead", 38, -30),
    ("Rock_CliffWall", -28, 38, 4, 1.4), ("Rock_CliffWall", -12, 39, 0, 1.3), ("Rock_CliffWall", 5, 39, 6, 1.4), ("Rock_CliffWall", 21, 39, -4, 1.4),
    ("Plant_Bush", -10, 19.6), ("Plant_Bush", 8, 18.4), ("Plant_Bush", 29, 22.6), ("Plant_Bush", 35, 20), ("Plant_Fern", 31.5, 21.6), ("Plant_Fern", 27.5, 23.6),
]
GRASS = [(-30, 6), (-15, 1), (3, -1), (18, 7), (22, 12), (-3, 28), (6, 32), (33, 10), (-6, -20), (4, -22), (15, -21), (-27, -21), (-37, -19), (12, -32), (26, 16), (36, 23), (30, 25.5), (-38, 20), (-26, 30), (18, 33)]
LAMPS = [  # x, y, height, color
    (-8.5, 2.8, 3, "ffb347"), (10.3, 2.4, 3, "ffb347"), (-26.6, 2.6, 3, "ffb347"), (21.9, -3.1, 3, "ffb347"), (-4.6, 17, 3, "ffb347"), (6.4, 17, 3, "ffb347"),
    (10.5, 10.6, 2.6, "ff7a32"), (-2.6, 25, 2.6, "ff7a32"), (2.6, 25, 2.6, "ff7a32"), (5.3, 13.4, 2.4, "ff9a40"), (0, 6.6, 3.2, "ffb347"),
    (-25, -6.6, 6.8, "ff9a40"), (-19, -6.6, 6.8, "ff9a40"), (-13, -6.6, 6.8, "ff9a40"), (-5.9, -11.4, 5.6, "ff9a40"), (-22.7, -11.4, 5.6, "ff9a40"), (-20, -31, 2.4, "5fe6f0"),
]


def multiply(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def move(x, y, z):
    return [[1, 0, 0, x], [0, 1, 0, y], [0, 0, 1, z], [0, 0, 0, 1]]


def turn(axis, degrees):
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    return {"x": [[1, 0, 0, 0], [0, c, -s, 0], [0, s, c, 0], [0, 0, 0, 1]],
            "y": [[c, 0, s, 0], [0, 1, 0, 0], [-s, 0, c, 0], [0, 0, 0, 1]],
            "z": [[c, -s, 0, 0], [s, c, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]}[axis]


def scaled(k):
    return [[k, 0, 0, 0], [0, k, 0, 0], [0, 0, k, 0], [0, 0, 0, 1]]


def chain(*matrices):
    out = move(0, 0, 0)
    for m in matrices:
        out = multiply(out, m)
    return out


TO_GODOT = [[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1]]   # Blender is Z-up, Godot is Y-up.
TO_BLENDER = [[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1]]


def godot(m):
    m = chain(TO_GODOT, m, TO_BLENDER)
    numbers = [m[i][j] for i in range(3) for j in range(3)] + [m[i][3] for i in range(3)]
    return "Transform3D(%s)" % ", ".join("%g" % round(n, 6) for n in numbers)


def main():
    models = os.path.join(HERE, "models")
    os.makedirs(models, exist_ok=True)
    ids, resources, nodes = {}, [], []

    def model(name):
        if name not in ids:
            ids[name] = "m%d" % (len(ids) + 1)
            resources.append('[ext_resource type="PackedScene" path="res://testing_area/models/%s.fbx" id="%s"]' % (name, ids[name]))
            source = os.path.join(ART, "Environment/models", name[3:])
            shutil.copyfile(os.path.join(source, name + ".fbx"), os.path.join(models, name + ".fbx"))
            texture = os.path.join(source, "T_%s_D.png" % name[3:])
            if os.path.exists(texture):
                shutil.copyfile(texture, os.path.join(models, os.path.basename(texture)))
        return ids[name]

    def place(name, parent, matrix, count={}):
        count[name] = count.get(name, 0) + 1
        nodes.append('[node name="%s_%d" parent="%s" instance=ExtResource("%s")]\ntransform = %s\n' % (name[3:], count[name], parent, model(name), godot(matrix)))

    for item in PLACES:
        name, x, y, angle, size = tuple(item) + (0, 1)[len(item) - 3:]
        place("SM_" + name, "Town", chain(move(x, y, 0), turn("z", angle), scaled(size)))
    for i, (x, y) in enumerate(GRASS):
        for k in range(3):
            kind = ("Plant_GrassTuft", "Plant_GrassTuft", "Plant_Sagebrush")[(i + k) % 3]
            place("SM_" + kind, "Town", chain(move(x + 1.5 * math.cos(i * 2 + k * 2.1), y + 1.2 * math.sin(i + k * 2.1), 0), turn("z", i * 47 + k * 110), scaled(1 + .1 * k)))

    lamps = []
    for i, (x, y, z, color) in enumerate(LAMPS):
        r, g, b = [int(color[k:k + 2], 16) / 255 for k in (0, 2, 4)]
        lamps.append('[node name="Lamp%d" type="OmniLight3D" parent="Lamps" groups=["test_lamps"]]\ntransform = %s\nlight_color = Color(%.3f, %.3f, %.3f, 1)\nlight_energy = 0.0\nomni_range = 9.0\n' % (i + 1, godot(move(x, y, z)), r, g, b))
    with open(os.path.join(HERE, "world/test_town.tscn"), "w", newline="\n") as f:
        f.write("[gd_scene format=3]\n\n" + "\n".join(resources) + "\n\n")
        f.write('[node name="TestTown" type="Node3D"]\n\n[node name="Town" type="Node3D" parent="."]\n\n[node name="Lamps" type="Node3D" parent="."]\n\n')
        f.write("\n".join(nodes) + "\n" + "\n".join(lamps))
    print(len(ids), "models,", len(nodes), "placed")


main()
