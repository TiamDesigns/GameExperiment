"""Makes the calmer color textures in train_look/soft/. The specks go, and brick, stone, tile and plank lines stay at about two thirds of their painted strength.

Run after a model or its texture changes, because the copies only fit the texture layout they were made from:
    python Art/GodotLook/train_look/tools/soften_paint.py              every copy that exists
    python Art/GodotLook/train_look/tools/soften_paint.py T_Train_Engine_D  only these, new ones included
It needs numpy, scipy and opencv-python. nt_look.gd uses the copies when soft_paint is on.

Each copy mixes three pictures: one flat color for each part, the painted lines without their specks, and the original. Parts come from the model's own texture islands.
The train keeps the calmer mix it was agreed with, so heroes stay easy to read on its decks.
"""
import json
import struct
import sys
from multiprocessing import Pool
from pathlib import Path

import cv2
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

cv2.setNumThreads(1)
LOOK = Path(__file__).resolve().parent.parent
SOFT = LOOK / "soft"
TYPES = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
WIDTHS = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
# How much of the flat color, and of the lines without specks, goes into each copy. The original brushwork fills the rest.
# A lower first number brings back more bricks and planks. A lower second number brings back more specks.
TOWN_MIX = (0.35, 0.45)
TRAIN_MIX = (0.68, 0.0)
# Colors in one part further apart than this count as different colors, in lightness and in hue.
LIGHT_GAP, COLOR_GAP = 80, 16


def read_model(path):
    """Lists the color texture name, texture positions and triangles of every surface in a .glb."""
    data = path.read_bytes()
    size = struct.unpack("<I", data[12:16])[0]
    info, blob = json.loads(data[20:20 + size]), data[28 + size:]

    def values(index):
        a = info["accessors"][index]
        view = info["bufferViews"][a["bufferView"]]
        start = view.get("byteOffset", 0) + a.get("byteOffset", 0)
        width, kind = WIDTHS[a["type"]], np.dtype(TYPES[a["componentType"]])
        stride = view.get("byteStride", 0)
        if stride and stride != kind.itemsize * width:
            first = np.frombuffer(blob, kind, offset=start, count=1)
            return np.lib.stride_tricks.as_strided(first, (a["count"], width), (stride, kind.itemsize)).copy()
        return np.frombuffer(blob, kind, count=a["count"] * width, offset=start).reshape(-1, width)

    surfaces = []
    for mesh in info.get("meshes", []):
        for p in mesh["primitives"]:
            if "TEXCOORD_0" not in p["attributes"] or "material" not in p:
                continue
            color = info["materials"][p["material"]].get("pbrMetallicRoughness", {}).get("baseColorTexture")
            if color:
                image = info["images"][info["textures"][color["index"]]["source"]]
                name = Path(image.get("uri", image.get("name", ""))).stem
                surfaces.append((name, values(p["attributes"]["TEXCOORD_0"]), values(p["indices"]).reshape(-1, 3).astype(int)))
    return surfaces


def part_numbers(width, surfaces):
    """Paints the number of each texture island into a picture. 0 is unused space."""
    parts, base = np.zeros((width, width), np.int32), 1
    for uv, triangles in surfaces:
        # Corners at the same texture position belong together, even where shading splits them.
        _, key = np.unique((uv * 8192).round().astype(np.int64), axis=0, return_inverse=True)
        t = key.ravel()[triangles]
        links = (np.ones(len(t) * 2), (np.r_[t[:, 0], t[:, 1]], np.r_[t[:, 1], t[:, 2]]))
        _, island = connected_components(coo_matrix(links, (t.max() + 1,) * 2))
        corners = (uv * width * 16 - 8).round().astype(np.int32)[triangles]
        for triangle, number in zip(corners, island[t[:, 0]]):
            cv2.fillConvexPoly(parts, triangle, int(base + number), lineType=8, shift=4)
        base += island.max() + 1
    return parts


def flatten_part(lab, color):
    """One color for a part, plus any clearly different color that covers a tenth of it, such as a stripe or a painted sign."""
    out = np.zeros((len(lab), 3), np.float32)
    left, main = np.arange(len(lab)), None
    for turn in range(5):
        if len(left) == 0:
            break
        away = np.abs(lab[left] - np.median(lab[left], 0))
        near = (away[:, 0] < LIGHT_GAP) & (np.hypot(away[:, 1], away[:, 2]) < COLOR_GAP)
        if turn == 4 or not near.any():
            near[:] = True
        if turn > 0 and near.sum() < max(12, 0.10 * len(lab)):
            out[left] = main  # Small odd patches are stains or glints, not a second color.
            break
        found = np.median(color[left[near]], 0)
        out[left[near]] = found
        main = found if main is None else main
        left = left[~near]
    return out


def soften(job):
    path, surfaces = job
    image = cv2.imread(str(path))
    if image.shape[0] > 1024:
        image = cv2.resize(image, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA)
    width = image.shape[0]
    parts = part_numbers(width, surfaces)
    calm = image
    for _ in range(3):
        calm = cv2.bilateralFilter(calm, 13, 45, 7)
    lab = cv2.cvtColor(calm, cv2.COLOR_BGR2LAB).astype(np.float32).reshape(-1, 3)
    color, flat = calm.reshape(-1, 3), calm.copy().reshape(-1, 3)
    order = np.argsort(parts.ravel(), kind="stable")
    numbers = parts.ravel()[order]
    edges = np.r_[0, np.flatnonzero(np.diff(numbers)) + 1, len(numbers)]
    for start, end in zip(edges[:-1], edges[1:]):
        if numbers[start]:
            pixels = order[start:end]
            flat[pixels] = flatten_part(lab[pixels], color[pixels])
    flat = cv2.medianBlur(flat.reshape(width, width, 3), 5)
    # Spread colors a few pixels past each part, so no seam shows.
    unused = parts == 0
    spread = flat.copy()
    spread[unused] = 0
    spread = cv2.dilate(spread, np.ones((7, 7), np.uint8))
    flat[unused] = np.where(spread[unused].any(1)[:, None], spread[unused], flat[unused])
    flat_share, line_share = TRAIN_MIX if path.stem.startswith("T_Train_") else TOWN_MIX
    # A small filter takes out specks but keeps the lines between bricks.
    lines = cv2.bilateralFilter(cv2.medianBlur(image, 3), 7, 28, 3)
    out = cv2.addWeighted(cv2.addWeighted(flat, flat_share, image, 1 - flat_share - line_share, 0), 1, lines, line_share, 0)
    cv2.imwrite(str(SOFT / (path.stem + ".jpg")), out, [cv2.IMWRITE_JPEG_QUALITY, 92, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
    return path.stem, len(surfaces)


if __name__ == "__main__":
    wanted = set(sys.argv[1:]) or {p.stem for p in SOFT.glob("*.jpg")}
    SOFT.mkdir(exist_ok=True)
    used = {}
    for model in [*LOOK.glob("env/Models/*.glb"), *LOOK.glob("train/Godot/*.glb")]:
        for name, uv, triangles in read_model(model):
            if name in wanted:
                used.setdefault(name, []).append((uv, triangles))
    files = [p for p in [*LOOK.glob("env/Textures/*_D.png"), *LOOK.glob("train/Textures/*_D.png")] if p.stem in wanted]
    with Pool() as pool:
        for name, count in pool.imap_unordered(soften, [(p, used.get(p.stem, [])) for p in files]):
            print(f"{name}: {count} surfaces" if count else f"{name}: no model uses this texture, so only its brushwork was softened")
