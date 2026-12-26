"""Makes the two extra versions of every train part that the style test needs. The originals are not touched.

SM_X_Styled.glb  Same shape as SM_X. Each face also carries one flat color and a material type (alpha: 1 bronze,
                 0.5 steel, 0 anything else), and UV2.x is 1 on rivets so a shader can hide them.
SM_X_Low.glb     No rivets, fewer sides on round parts, one flat color for each piece.

Usage: python3 make_style_meshes.py <folder with SM_*.glb> <folder with T_Train_*.png> <output folder>
Needs numpy, scipy, Pillow and fast-simplification, all free.
"""
import json
import struct
import sys
from pathlib import Path

import fast_simplification
import numpy as np
from PIL import Image
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

# Rivets are at most 17 cm across, so any loose piece smaller than this counts as one.
RIVET_MAX_M = 0.22
KINDS = {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}
WIDTHS = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
# Points inside a triangle where its texture is read.
SPOTS = np.array([[1, 1, 1], [4, 1, 1], [1, 4, 1], [1, 1, 4], [3, 3, 1], [1, 3, 3], [3, 1, 3]], float)
SPOTS /= SPOTS.sum(1, keepdims=True)


def read_glb(path):
    data = path.read_bytes()
    size = struct.unpack("<I", data[12:16])[0]
    doc = json.loads(data[20:20 + size])
    return doc, data[28 + size:]


def read_accessor(doc, blob, index):
    acc = doc["accessors"][index]
    view = doc["bufferViews"][acc["bufferView"]]
    kind, width = KINDS[acc["componentType"]], WIDTHS[acc["type"]]
    start = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
    return np.frombuffer(blob, kind, acc["count"] * width, start).reshape(-1, width)


def write_glb(path, name, arrays):
    # Corners that are equal in every way are stored once, which makes the files about a third of the size.
    table = np.concatenate([np.asarray(values, "<f4") for _, _, values in arrays], axis=1)
    _, first, index = np.unique(np.round(table, 5), axis=0, return_index=True, return_inverse=True)
    arrays = [(key, kind, np.asarray(values)[first]) for key, kind, values in arrays]
    raw = index.reshape(-1).astype("<u4").tobytes()
    views = [{"buffer": 0, "byteOffset": 0, "byteLength": len(raw), "target": 34963}]
    accessors = [{"bufferView": 0, "componentType": 5125, "count": len(index), "type": "SCALAR"}]
    blob, attributes = raw, {}
    for key, kind, values in arrays:
        raw = np.asarray(values, "<f4").tobytes()
        views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(raw), "target": 34962})
        acc = {"bufferView": len(views) - 1, "componentType": 5126, "count": len(values), "type": kind}
        if key == "POSITION":
            acc["min"], acc["max"] = values.min(0).tolist(), values.max(0).tolist()
        accessors.append(acc)
        attributes[key] = len(accessors) - 1
        blob += raw
    doc = {
        "asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": [0]}],
        "nodes": [{"name": name, "mesh": 0}], "meshes": [{"name": name, "primitives": [{"attributes": attributes, "indices": 0}]}],
        "buffers": [{"byteLength": len(blob)}], "bufferViews": views, "accessors": accessors,
    }
    text = json.dumps(doc).encode()
    text += b" " * (-len(text) % 4)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(text) + len(blob)) + struct.pack("<I4s", len(text), b"JSON")
                     + text + struct.pack("<I4s", len(blob), b"BIN\0") + blob)


def sample(image, uv):
    height, width = image.shape[:2]
    return image[(uv[..., 1] % 1 * height).astype(int) % height, (uv[..., 0] % 1 * width).astype(int) % width]


def flat_normals(tri):
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    return np.repeat(n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12), 3, axis=0)


def area(tri):
    return np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1).sum()


def convert(path, textures, out):
    doc, blob = read_glb(path)
    mesh = next(m for m in doc["meshes"] if m["name"] == path.stem)
    prim = mesh["primitives"][0]
    if "TEXCOORD_0" not in prim["attributes"]:
        return
    tex_set = doc["materials"][prim["material"]]["name"].removeprefix("M_Train_")
    pos, nor, uv = (read_accessor(doc, blob, prim["attributes"][k]).astype(float) for k in ("POSITION", "NORMAL", "TEXCOORD_0"))
    idx = read_accessor(doc, blob, prim["indices"]).reshape(-1, 3).astype(int)
    tri = pos[idx]

    spots = np.einsum("sk,tkc->tsc", SPOTS, uv[idx])
    color = np.median(sample(textures(tex_set, "D"), spots)[..., :3], axis=1) / 255
    metal = np.median(sample(textures(tex_set, "ORM"), spots)[..., 2], axis=1) / 255
    kind = np.where(metal > 0.75, 1.0, np.where(metal > 0.25, 0.5, 0.0))
    glow_map = textures(tex_set, "E")
    glows = np.zeros(len(idx), bool) if glow_map is None else sample(glow_map, spots)[..., :3].max((1, 2)) > 20

    # Loose pieces: corners at the same place are the same point, whatever their normal or UV.
    _, weld = np.unique(np.round(pos, 4), axis=0, return_inverse=True)
    weld = weld.reshape(-1)
    w = weld[idx]
    count = weld.max() + 1
    links = coo_matrix((np.ones(len(w) * 2), (np.r_[w[:, 0], w[:, 1]], np.r_[w[:, 1], w[:, 2]])), (count, count))
    _, point_piece = connected_components(links, directed=False)
    piece = point_piece[w[:, 0]]
    low_corner = np.full((piece.max() + 1, 3), np.inf)
    high_corner = -low_corner
    for k in range(3):
        np.minimum.at(low_corner, piece, tri[:, k])
        np.maximum.at(high_corner, piece, tri[:, k])
    # Lamps are small too, so nothing that glows is ever treated as a rivet.
    glow_piece = np.bincount(piece, glows, piece.max() + 1) > 0
    rivet = ((high_corner - low_corner).max(1) < RIVET_MAX_M) & ~glow_piece
    is_rivet = rivet[piece]

    rgba = np.repeat(np.c_[color, kind], 3, axis=0)
    flat = idx.reshape(-1)
    write_glb(out / f"{path.stem}_Styled.glb", path.stem, [
        ("POSITION", "VEC3", pos[flat]), ("NORMAL", "VEC3", nor[flat]), ("TEXCOORD_0", "VEC2", uv[flat]),
        ("TEXCOORD_1", "VEC2", np.c_[np.repeat(is_rivet, 3), np.zeros(len(flat))]), ("COLOR_0", "VEC4", rgba)])

    parts_p, parts_uv, parts_c = [], [], []
    order = np.argsort(piece, kind="stable")
    for faces in np.split(order, np.flatnonzero(np.diff(piece[order])) + 1):
        p = piece[faces[0]]
        if rivet[p]:
            continue
        t, c = tri[faces], np.c_[color[faces], kind[faces]]
        # A piece with bronze painted on part of it needs its texture to keep that edge straight.
        one_material = np.unique(kind[faces]).size == 1
        if len(faces) >= 48 and one_material and not glow_piece[p]:
            points, back = np.unique(np.round(t.reshape(-1, 3), 4), axis=0, return_inverse=True)
            goal = max(24, int(len(faces) * 0.45))
            np_, nf = fast_simplification.simplify(points.astype("f4"), back.reshape(-1, 3).astype("i4"), target_count=goal)
            new = np_[nf].astype(float)
            # Each new face takes the color of the old face nearest to its middle.
            old_mid, mid = t.mean(1), new.mean(1)
            near = ((mid[:, None] - old_mid[None]) ** 2).sum(-1).argmin(1)
            # Thin rings and cages can close up when simplified. If the surface area changed, keep the original piece.
            if 0.85 < area(new) / area(t) < 1.08:
                # A UV below zero tells the shader that this face has no texture.
                t, c, u = new, c[near], np.full((len(new) * 3, 2), -1.0)
            else:
                u = uv[idx[faces]].reshape(-1, 2)
        else:
            u = uv[idx[faces]].reshape(-1, 2)
        parts_p.append(t); parts_uv.append(u); parts_c.append(np.repeat(c, 3, axis=0))
    t = np.concatenate(parts_p)
    write_glb(out / f"{path.stem}_Low.glb", path.stem, [
        ("POSITION", "VEC3", t.reshape(-1, 3)), ("NORMAL", "VEC3", flat_normals(t)),
        ("TEXCOORD_0", "VEC2", np.concatenate(parts_uv)), ("COLOR_0", "VEC4", np.concatenate(parts_c))])
    print(f"{path.stem:28} {len(idx):6} triangles, {is_rivet.sum():6} of them in {rivet.sum():5} rivets, low version {len(t):6}")


def main():
    source, texture_dir, out = map(Path, sys.argv[1:4])
    out.mkdir(parents=True, exist_ok=True)
    cache = {}

    def textures(tex_set, kind):
        if (tex_set, kind) not in cache:
            file = texture_dir / f"T_Train_{tex_set}_{kind}.png"
            cache[tex_set, kind] = np.asarray(Image.open(file).convert("RGB")) if file.exists() else None
        return cache[tex_set, kind]

    for path in sorted(source.glob("SM_*.glb")):
        if not path.stem.startswith("SM_Aura"):
            convert(path, textures, out)


if __name__ == "__main__":
    main()
