"""Puts the iron wheel on the train: the running wheels, and every wheel and gear in the workshop. Run it after 08_godot.py, which writes the old spoked ones.
Usage: python 09_iron_wheel.py WORK [FOLDER ...]   (needs bpy, see Art/Environment/README.md)
WORK is any empty folder. Each FOLDER holds a Godot/ and a Textures/ folder of the train; without one, Art/Train is changed.

The wheel itself is drawn by wheel() in Art/Environment/source/assets_faith.py, so towns and train always share one design.
It has its own small texture, T_Train_IronWheel, because the train's textures are baked per set and can't take a new part.
"""
import sys, os, json, struct, math, shutil
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
HERE = os.path.dirname(os.path.abspath(__file__)); TRAIN = os.path.dirname(HERE); SOURCE = os.path.join(TRAIN, "..", "Environment", "source")
WORK = os.path.abspath(sys.argv[1]); sys.path.insert(0, SOURCE)
import bpy
import run, assets
from assets_faith import wheel
from nt_kit import Kit
run.OUT = WORK
TREAD, GAUGE, FLANGE, NAME = 0.47, 1.5, 0.513, "T_Train_IronWheel"
# Round things in the workshop: middle, axis, radius and half thickness, in Godot's axes, from station_workshop() in 03_build.py. The spare comes first.
ROUND = [((4.35, .52, -1.1), (-1, .28, -.1), .5, .14), ((-3.021, 1.26, -.467), (-.55, .8, -.2), .85, .2), ((2.45, 1.02, .95), (0, 1, 0), .36, .12),
         ((4.15, .6, 2.0), (-.15, 0, -1), .27, .11), ((3.5, .55, 2.0), (.1, 0, -1), .22, .09), ((3.8, 1.28, 2.0), (0, 0, -1), .28, .11)]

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


def pieces(P, T):
    """Numbers the loose pieces of a mesh, one number for each triangle. Corners at the same place belong together."""
    _, k = np.unique((P * 1e4).round().astype(int), axis=0, return_inverse=True); k = k.ravel()[T]; n = k.max() + 1
    _, c = connected_components(coo_matrix((np.ones(len(T) * 2), (np.r_[k[:, 0], k[:, 1]], np.r_[k[:, 1], k[:, 2]])), (n, n))); return c[k[:, 0]]


def inside(P, T, part, middle, axis, r, half):
    """Triangles of the loose pieces that fit completely in a short cylinder."""
    z = np.array(axis, float); z /= np.linalg.norm(z); d = P[T] - middle; a = d @ z; ok = ((np.linalg.norm(d - a[..., None] * z, axis=2) < r) & (np.abs(a) < half)).all(1)
    return ok & ~np.isin(part, part[~ok])


def place(g, middle, axis, scale):
    """Turns a wheel that faces +z to face along axis, with one opening at the top."""
    P, N, U, T = g; z = np.array(axis, float); z /= np.linalg.norm(z); up = np.array((0, 1, 0) if abs(z[1]) < .9 else (0, 0, -1), float); x = np.cross(up, z); x /= np.linalg.norm(x); turn = np.stack([x, np.cross(z, x), z], 1)
    keep, I = np.unique(T, return_inverse=True); return (P[keep] * scale @ turn.T + middle).astype(np.float32), (N[keep] @ turn.T).astype(np.float32), U[keep], I.reshape(-1, 3)


def join(G):
    base = np.cumsum([0] + [len(g[0]) for g in G]); return tuple(np.concatenate([g[i] for g in G]) for i in range(3)) + (np.concatenate([g[3] + b for g, b in zip(G, base)]).ravel().astype(np.uint32),)


def floor_sign(uv):
    """The wheel as a flat picture for the round floor plate, all in the one color found at uv."""
    n = 80; ring = lambda i, r, y: (r * math.cos(2 * math.pi * i / n), y, r * math.sin(2 * math.pi * i / n)); P, N = [], []
    def quad(a, b, normal): P.extend((*a, *b)); N.extend([normal] * 4)
    for i in range(n):
        gap = abs((i + .5) * 360 / n % 72 - 36) < 20
        for r0, r1 in ((.68, .82), (.48, .61), (.13, .25)) + (() if gap else ((.25, .48),)):
            quad((ring(i, r0, .075), ring(i, r1, .075)), (ring(i + 1, r1, .075), ring(i + 1, r0, .075)), (0, 1, 0))
            c = ring(i + .5, 1, 0); quad((ring(i, r1, .075), ring(i, r1, .03)), (ring(i + 1, r1, .03), ring(i + 1, r1, .075)), c)
    q = np.arange(len(P)).reshape(-1, 4); T = np.concatenate([q[:, (0, 2, 1)], q[:, (0, 3, 2)]]); return np.array(P, np.float32), np.array(N, np.float32), np.tile(uv, (len(P), 1)).astype(np.float32), T


def swap(folder, wheel_only, whole):
    for s in ("D", "ORM"): shutil.copy(f"{WORK}/Train_IronWheel/{NAME}_{s}.png", f"{folder}/Textures/")
    P, N, U, T = whole; path = f"{folder}/Godot/SM_Train_Wheelset.glb"; j, raw = load(path)
    if any(m["name"] == "M_Train_IronWheel" for m in j["materials"]): sys.exit(f"{path} already has the iron wheel. Start from the file 08_godot.py wrote.")
    m = next(n["mesh"] for n in j["nodes"] if n["name"] == "SM_Train_Wheelset")
    # Each side is the same half, turned so its face looks away from the middle.
    s, raw = add_surface(j, raw, join([place(whole, (GAUGE / 2 * s, 0, 0), (s, 0, 0), 1) for s in (1, -1)]), iron(j, raw)); j["meshes"][m]["primitives"] = [s]; save(path, j, raw)
    path = f"{folder}/Godot/SM_Station_Workshop.glb"; j, raw = load(path); m = next(n["mesh"] for n in j["nodes"] if n["name"] == "SM_Station_Workshop"); old = j["meshes"][m]["primitives"][0]
    V, t = values(j, raw, old["attributes"]["POSITION"]), values(j, raw, old["indices"]).reshape(-1, 3).astype(int); u, normal = values(j, raw, old["attributes"]["TEXCOORD_0"]), values(j, raw, old["attributes"]["NORMAL"]); part = pieces(V, t)
    gone = np.zeros(len(t), bool)
    for c, z, r, half in ROUND:
        found = inside(V, t, part, c, z, r * 1.1, half); gone |= found
        if not found.any(): sys.exit(f"{path}: nothing round found at {c}. Update ROUND from 03_build.py.")
    sign = inside(V, t, part, (0, .0525, 0), (0, 1, 0), .9, .03); top = t[sign][(normal[t[sign]][:, :, 1] > .9).all(1)]; p = floor_sign(np.median(u[top].reshape(-1, 3, 2).mean(1), 0) if len(top) == 1 else u[top[0]].mean(0))
    n = len(V); kept = join([(V, normal, u, t[~(gone | sign)]), p]); s, raw = add_surface(j, raw, kept, old["material"])
    w, raw = add_surface(j, raw, join([place((P, N, U, wheel_only), c, z, r / FLANGE) for c, z, r, _ in ROUND]), iron(j, raw)); j["meshes"][m]["primitives"] = [s, w]; save(path, j, raw)
    print(f"{folder}: wheelset {2 * len(T)} triangles; workshop {gone.sum() + sign.sum()} old triangles out, {len(wheel_only) * len(ROUND) + len(p[3])} in")


if __name__ == "__main__":
    assets.ALL["Train_IronWheel"] = (half, 512); run.one("Train_IronWheel", False)
    P, N, U, I = geometry(f"{WORK}/Train_IronWheel/SM_Train_IronWheel.glb")
    P, N = (np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1) for v in (P, N))        # back from glTF's y up, so the wheel faces +z
    T = I.reshape(-1, 3); on_wheel = ~((np.hypot(P[T][:, :, 0], P[T][:, :, 1]) < .08) & (P[T][:, :, 2] < .02)).all(1)
    for f in sys.argv[2:] or [TRAIN]: swap(os.path.abspath(f), T[on_wheel], (P, N, U, T))
