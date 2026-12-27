"""Puts the iron wheel on the train: the running wheels and the workshop's spare. Run it after 08_godot.py, which writes the old spoked ones.
Usage: python 09_iron_wheel.py WORK [FOLDER ...]   (needs bpy, see Art/Environment/README.md)
WORK is any empty folder. Each FOLDER holds a Godot/ and a Textures/ folder of the train; without one, Art/Train is changed.

The wheel itself is drawn by wheel() in Art/Environment/source/assets_faith.py, so towns and train always share one design.
It has its own small texture, T_Train_IronWheel, because the train's textures are baked per set and can't take a new part.
"""
import sys, os, json, struct, math, shutil
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); TRAIN = os.path.dirname(HERE); SOURCE = os.path.join(TRAIN, "..", "Environment", "source")
WORK = os.path.abspath(sys.argv[1]); sys.path.insert(0, SOURCE)
import bpy
import run, assets
from assets_faith import wheel
from nt_kit import Kit
run.OUT = WORK
TREAD, GAUGE, NAME = 0.47, 1.5, "T_Train_IronWheel"
SPARE, SPARE_AXIS, SPARE_R = np.array((4.35, 0.52, -1.1)), np.array((-1, 0.28, -0.1)), 0.53      # in Godot's axes, from 03_build.py


def half():
    """One wheel and half the axle, lying on its back. The paint is lighter on faces that look up, so a standing wheel would get a dark side that spins round."""
    k = Kit(7); wheel(k, (0, 0, 0), TREAD / .98, (0, 0, 0), d=.18)                       # .98 is where the tread sits in wheel()
    k.cyl(.075, GAUGE / 2, (0, 0, -GAUGE / 2), "steel", 10); return k, 0


def load(path):
    b = open(path, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; return json.loads(b[20:20 + n]), b[28 + n:]


def save(path, j, raw):
    raw += b"\0" * (-len(raw) % 4); j["buffers"] = [{"byteLength": len(raw)}]; a = json.dumps(j, separators=(",", ":")).encode(); a += b" " * (-len(a) % 4)
    open(path, "wb").write(struct.pack("<III", 0x46546C67, 2, 28 + len(a) + len(raw)) + struct.pack("<II", len(a), 0x4E4F534A) + a + struct.pack("<II", len(raw), 0x004E4942) + raw)


KIND = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; WIDE = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
def values(j, raw, i):
    a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; w = WIDE[a["type"]]
    return np.frombuffer(raw, KIND[a["componentType"]], a["count"] * w, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, w)


def append(j, raw, data, kind, target):
    raw += b"\0" * (-len(raw) % 4); j["bufferViews"].append({"buffer": 0, "byteOffset": len(raw), "byteLength": data.nbytes, "target": target})
    a = {"bufferView": len(j["bufferViews"]) - 1, "componentType": {v: k for k, v in KIND.items()}[data.dtype.type], "count": len(data), "type": kind}
    if kind == "VEC3": a["min"], a["max"] = data.min(0).tolist(), data.max(0).tolist()
    j["accessors"].append(a); return len(j["accessors"]) - 1, raw + data.tobytes()


def iron(j, raw):
    """Adds the wheel's material and returns its number."""
    j.setdefault("images", []); j.setdefault("textures", []); n = len(j["images"])
    for s in ("D", "ORM"): j["images"].append({"name": f"{NAME}_{s}", "uri": f"../Textures/{NAME}_{s}.png"}); j["textures"].append({"sampler": 0, "source": len(j["images"]) - 1})
    t = len(j["textures"]); j["materials"].append({"doubleSided": True, "name": "M_Train_IronWheel", "pbrMetallicRoughness": {"baseColorTexture": {"index": t - 2}, "metallicRoughnessTexture": {"index": t - 1}, "metallicFactor": .35}})
    return len(j["materials"]) - 1


def geometry(path):
    j, raw = load(path); p = next(m for m in j["meshes"] if len(m["primitives"]))["primitives"][0]; a = p["attributes"]
    return (values(j, raw, a["POSITION"]).astype(np.float32), values(j, raw, a["NORMAL"]).astype(np.float32), values(j, raw, a["TEXCOORD_0"]).astype(np.float32), values(j, raw, p["indices"]).ravel().astype(np.uint32))


def add_surface(j, raw, g, material):
    P, N, U, I = g; p, raw = append(j, raw, P, "VEC3", 34962); n, raw = append(j, raw, N, "VEC3", 34962); u, raw = append(j, raw, U, "VEC2", 34962); i, raw = append(j, raw, I, "SCALAR", 34963)
    return {"attributes": {"POSITION": p, "NORMAL": n, "TEXCOORD_0": u}, "indices": i, "material": material}, raw


def swap(folder, wheel_only, whole):
    for s in ("D", "ORM"): shutil.copy(f"{WORK}/Train_IronWheel/{NAME}_{s}.png", f"{folder}/Textures/")
    P, N, U, T = whole; path = f"{folder}/Godot/SM_Train_Wheelset.glb"; j, raw = load(path)
    if any(m["name"] == "M_Train_IronWheel" for m in j["materials"]): sys.exit(f"{path} already has the iron wheel. Start from the file 08_godot.py wrote.")
    m = next(n["mesh"] for n in j["nodes"] if n["name"] == "SM_Train_Wheelset")
    # Each side is the same half, turned so its face looks away from the middle.
    sides = [np.array(((0, 0, s), (0, 1, 0), (-s, 0, 0)), float) for s in (1, -1)]
    g = (np.concatenate([P @ r.T + r @ (0, 0, GAUGE / 2) for r in sides]).astype(np.float32), np.concatenate([N @ r.T for r in sides]).astype(np.float32), np.concatenate([U, U]), np.concatenate([T, T + len(P)]).ravel().astype(np.uint32))
    s, raw = add_surface(j, raw, g, iron(j, raw)); j["meshes"][m]["primitives"] = [s]; save(path, j, raw)
    keep, I = np.unique(wheel_only, return_inverse=True); z = SPARE_AXIS / np.linalg.norm(SPARE_AXIS); x = np.cross((0, 1, 0), z); x /= np.linalg.norm(x); turn = np.stack([x, np.cross(z, x), z], 1)
    g = ((P[keep] @ turn.T + SPARE).astype(np.float32), (N[keep] @ turn.T).astype(np.float32), U[keep], I.ravel().astype(np.uint32))
    path = f"{folder}/Godot/SM_Station_Workshop.glb"; j, raw = load(path); m = next(n["mesh"] for n in j["nodes"] if n["name"] == "SM_Station_Workshop"); old = j["meshes"][m]["primitives"][0]
    V = values(j, raw, old["attributes"]["POSITION"]); t = values(j, raw, old["indices"]).reshape(-1, 3); d = V[t] - SPARE; a = d @ z
    gone = ((np.linalg.norm(d - a[..., None] * z, axis=2) < SPARE_R) & (np.abs(a) < .14)).all(1)
    old["indices"], raw = append(j, raw, t[~gone].ravel().copy(), "SCALAR", 34963); s, raw = add_surface(j, raw, g, iron(j, raw)); j["meshes"][m]["primitives"] = [old, s]; save(path, j, raw)
    print(f"{folder}: wheelset {2 * len(T)} triangles; workshop {gone.sum()} old triangles out, {len(wheel_only)} in")


if __name__ == "__main__":
    assets.ALL["Train_IronWheel"] = (half, 512); run.one("Train_IronWheel", False)
    P, N, U, I = geometry(f"{WORK}/Train_IronWheel/SM_Train_IronWheel.glb")
    P, N = (np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1) for v in (P, N))        # back from glTF's y up, so the wheel faces +z
    T = I.reshape(-1, 3); on_wheel = ~((np.hypot(P[T][:, :, 0], P[T][:, :, 1]) < .08) & (P[T][:, :, 2] < .02)).all(1)
    for f in sys.argv[2:] or [TRAIN]: swap(os.path.abspath(f), T[on_wheel], (P, N, U, T))
