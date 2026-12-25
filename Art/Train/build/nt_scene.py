"""Places the separate game objects as a full train, the way the game would."""
import math
import bpy
from mathutils import Matrix, Vector
from nt_dims import *
STATIONS = {2: "SM_Station_Camp", 3: "SM_Station_Forge", 4: "SM_Station_Workshop"}


def inst(col, name, M, tag=""):
    ob = bpy.data.objects.new("I_%s%s_%d" % (name, tag, len(col.objects)), bpy.data.objects[name].data)
    ob.matrix_world = M
    col.objects.link(ob)
    return ob


def assemble(cars=5, hull=("Engine_SHELL", "Engine_PARTS", "Carriage_SHELL", "Carriage_PARTS"), door_open=0.8, spread=0.0, track=True):
    col = bpy.data.collections.new("SCENE")
    bpy.context.scene.collection.children.link(col)
    T = Matrix.Translation
    Rz = lambda a: Matrix.Rotation(math.radians(a), 4, "Z")
    Rx = lambda a: Matrix.Rotation(math.radians(a), 4, "X")
    out = []
    for i in range(cars):
        C = T((-i * (CAR_LEN + GAP + spread), 0, 0))
        for n in (hull[:2] if i == 0 else hull[2:]):
            if n:
                out.append(inst(col, n, C))
        for sx in (-1, 1):
            for sy in (-1, 1):
                B = C @ T((sx * 4.9, sy * TRACK_Y, 0))
                inst(col, "SM_Train_Bogie", B)
                for ax in (-0.85, 0.85):
                    inst(col, "SM_Train_Wheelset", B @ T((ax, 0, WHEEL_R - 0.03)))
        if "SM_Aura_Engine" in bpy.data.objects:
            inst(col, "SM_Aura_Engine" if i == 0 else "SM_Aura_Carriage", C)
        if i < cars - 1:
            inst(col, "SM_Train_Gangway", C @ T((-(CAR_LEN + GAP) / 2, 0, DECK_Z + 0.02)))
        if i == 0:
            mounts = []
        else:
            for s in (1, -1):
                for sx in (-1, 1):
                    o = door_open if (s < 0) else 0.0
                    inst(col, "SM_Carriage_Door", C @ T((sx * (DOOR_HW / 2 + o * DOOR_HW), s * (DORMER_Y + 0.1), DOOR_Z0 + 0.02)) @ Rz(0 if s > 0 else 180))
                a = -22 if s < 0 else 83
                inst(col, "SM_Carriage_Ramp", C @ T((0, s * (DORMER_Y + 0.24), DOOR_Z0 - 0.02)) @ Rz(0 if s > 0 else 180) @ Rx(a if s < 0 else -82))
            inst(col, "SM_Train_SignalLamp", C @ T((6.2, 4.45, DECK_Z)))
            if i == 1:
                inst(col, "SM_Train_DeckBoiler", C @ T((0.2, 0.3, DECK_Z + 0.015)))
            if i == 2:
                inst(col, "SM_Train_Crates", C @ T((3.2, 4.1, DECK_Z + 0.015)))
            if i in STATIONS:
                inst(col, STATIONS[i], C @ T((-4.6 if i < 4 else 0.0, 0, DECK_Z + 0.015)))
            last = i == cars - 1
            if last:
                inst(col, "SM_Train_EndRail", C @ T((-end_x(OPEN_HW) + 0.12, 0, DECK_Z)))
            mounts = [(-6.1, 3.3, 180), (-6.1, -3.3, 180)] if last else []
        for x, y, a in mounts:
            inst(col, "SM_Train_Ballista_Base", C @ T((x, y, DECK_Z + 0.015)))
            inst(col, "SM_Train_Ballista_Head", C @ T((x, y, DECK_Z + 1.62)) @ Rz(a + (12 if y > 0 else -12)) @ Matrix.Rotation(math.radians(-8), 4, "Y"))
    return col


def camera(loc, look, lens=None, fov=None, ortho=None, res=(1600, 900)):
    s = bpy.context.scene
    cd = bpy.data.cameras.new("Cam")
    co = bpy.data.objects.new("Cam", cd)
    s.collection.objects.link(co)
    co.location = loc
    co.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    if ortho:
        cd.type, cd.ortho_scale = "ORTHO", ortho
    if fov:
        cd.angle = math.radians(fov)
    if lens:
        cd.lens = lens
    cd.clip_end = 2000
    s.camera = co
    s.render.resolution_x, s.render.resolution_y = res
    return co


def game_camera(middle_x, dist=55.0, down=50.0, fov=60.0, res=(1920, 1080), az=90.0):
    """The camera from TrainCameraSettings.csv: it looks down at the middle of the train from one side."""
    d, a = math.radians(down), math.radians(az)
    look = Vector((middle_x, 0, 2))
    off = Vector((-math.cos(a) * math.cos(d), -math.sin(a) * math.cos(d), math.sin(d))) * dist
    return camera(look + off, look, fov=fov, res=res)
