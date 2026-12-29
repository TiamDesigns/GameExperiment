"""Adds walking collision to the models in ../Godot: python collision.py [Name ...]   (no names = every model)

Needs numpy, shapely and scipy. Run it after run.py and collect.py, because they write models without collision. Running it again replaces the old collision.
Each shape is a small convex block named CollisionNN-convcolonly, which Godot turns into a StaticBody3D on import, the same way as for the train.

How it works, in Godot's axes (y up, metres):
- SOLID: everything between knee and head height is flattened onto the ground, holes are filled, and the outline is cut into convex blocks as tall as the model.
  Anything higher, such as eaves, arches and lantern strings, stays open so heroes walk under it. Leaves, cloth of light in gateways and soft plants never block.
- LOW: doorsteps and slabs below knee height become blocks with sloped edges, so heroes walk over them without a jump.
- HAND: stairs, porches and bridges are written by hand below, because heroes stand on them.
"""
import sys, os, json, struct, math, glob
import numpy as np
import shapely
from shapely.geometry import Polygon, MultiPoint, MultiPolygon, box
from shapely.ops import unary_union
from scipy.spatial import ConvexHull

HERE = os.path.dirname(os.path.abspath(__file__))
GODOT = os.environ.get('NT_GODOT', os.path.join(HERE, '..', 'Godot'))
KNEE, HEAD = .5, 1.9          # Below KNEE a hero steps over it; above HEAD a hero walks under it.
FEET = .1                     # Lower than this is ignored.
GAP = .6                      # Openings narrower than this are closed. A hero is about 0.8 m wide.
SLOPE = 1.25                  # Metres of run for each metre of rise on sloped edges, about 39 degrees. Godot's floor limit is 45.
DEPTH = -.3                   # Blocks reach this far into the ground.
ROOMS = os.path.join(HERE, 'rooms')      # <Name>.json, written by run.py: where the rooms, doorways and furniture of a building are.
# Their sheet of light can be walked through.
GATEWAYS = {'Ruin_WheelArch', 'Ruin_Portal'}
# Heroes brush through these. Cactus, bamboo and thorns are not on the list, so they block.
SOFT = {'Plant_Bush', 'Plant_VioletShrub', 'Plant_Fern', 'Plant_GlowShrooms', 'Plant_Sagebrush', 'Plant_DesertFlowers', 'Plant_GrassTuft', 'Plant_Tumbleweed', 'Plant_Reeds', 'Plant_EmberBush', 'Plant_WheelBloom'}


def read(path):
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]
    return json.loads(b[20:20+n]), b[28+n:]

def write(path, j, raw):
    raw += b'\0'*(-len(raw) % 4); j['buffers'][0]['byteLength'] = len(raw)
    a = json.dumps(j, separators=(',', ':')).encode(); a += b' '*(-len(a) % 4)
    with open(path, 'wb') as f: f.write(struct.pack('<III', 0x46546C67, 2, 28+len(a)+len(raw))+struct.pack('<II', len(a), 0x4E4F534A)+a+struct.pack('<II', len(raw), 0x004E4942)+raw)

def strip(j, raw):
    """Removes collision added earlier. It is always the last thing in the file."""
    first = next((i for i, n in enumerate(j['nodes']) if n['name'].startswith('Collision')), None)
    if first is None: return j, raw
    p = j['meshes'][j['nodes'][first]['mesh']]['primitives'][0]; acc = p['attributes']['POSITION']; view = j['accessors'][acc]['bufferView']; at = j['bufferViews'][view]['byteOffset']
    j['meshes'] = j['meshes'][:j['nodes'][first]['mesh']]; j['nodes'] = j['nodes'][:first]; j['accessors'] = j['accessors'][:acc]; j['bufferViews'] = j['bufferViews'][:view]
    j['scenes'][0]['nodes'] = [i for i in j['scenes'][0]['nodes'] if i < first]
    return j, raw[:at]

def triangles(j, raw, glow=True):
    """Every solid triangle as an (n, 3, 3) array. Leaves and sheets of light are left out."""
    def get(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = {5123: np.uint16, 5125: np.uint32, 5126: np.float32}[a['componentType']]; k = {'SCALAR': 1, 'VEC3': 3}[a['type']]
        return np.frombuffer(raw, t, a['count']*k, v.get('byteOffset', 0)+a.get('byteOffset', 0)).reshape(-1, k)
    out = []
    for n in j['nodes']:
        if 'mesh' not in n or n['name'].startswith('Door'): continue      # Doors swing out of the way.
        assert not {'matrix', 'rotation', 'scale', 'translation'} & set(n), n['name']
        for p in j['meshes'][n['mesh']]['primitives']:
            if j['materials'][p['material']]['name'] in ('M_Env_Leaves', 'M_Env_Veil') or (not glow and j['materials'][p['material']]['name'] == 'M_Env_Glow'): continue
            out.append(get(p['attributes']['POSITION'])[get(p['indices'])[:, 0]].astype(float).reshape(-1, 3, 3))
    return np.concatenate(out) if out else np.zeros((0, 3, 3))

def clip(tri, lo, hi):
    """Cuts one triangle to a band of heights."""
    P = list(tri)
    for s, h in ((1, lo), (-1, hi)):
        Q = []
        for a, b in zip(P, P[1:]+P[:1]):
            da, db = s*(a[1]-h), s*(b[1]-h)
            if da >= 0: Q.append(a)
            if (da < 0) != (db < 0): Q.append(a+(b-a)*(da/(da-db)))
        P = Q
        if not P: break
    return P

def footprint(T, lo, hi, gap=GAP, plan=()):
    """Outline on the ground (x, z) of everything between two heights."""
    keep = T[(T[:, :, 1].max(1) > lo) & (T[:, :, 1].min(1) < hi)]
    parts = [MultiPoint([(p[0], p[2]) for p in q]).convex_hull.buffer(.02, quad_segs=1) for q in (clip(t, lo, hi) for t in keep) if q]+[box(*r) for r in plan]
    if not parts: return MultiPolygon()
    u = unary_union(parts); u = u.buffer(gap/2, join_style='mitre', mitre_limit=1.5).buffer(-gap/2, join_style='mitre', mitre_limit=1.5)
    return unary_union([Polygon(p.exterior) for p in polys(u)]).simplify(.05)

def polys(g): return [p for p in getattr(g, 'geoms', [g]) if isinstance(p, Polygon) and p.area > 1e-4]

def convex(poly, slack=.07):
    """Splits an outline into few convex pieces. A piece may stick out of the outline by up to slack metres."""
    if poly.convex_hull.difference(poly.buffer(slack)).is_empty: return [poly.convex_hull]
    P = [t for t in shapely.constrained_delaunay_triangles(poly).geoms if t.area > 1e-5]; fat = poly.buffer(slack)
    while True:
        best = None
        for i in range(len(P)):
            for k in range(i+1, len(P)):
                if P[i].distance(P[k]) > .01: continue
                h = P[i].union(P[k]).convex_hull
                if fat.contains(h) and h.area-P[i].area-P[k].area < .15:
                    extra = h.area-P[i].area-P[k].area-.02*h.area
                    if best is None or extra < best[0]: best = (extra, i, k, h)
        if not best: return [p for p in P if p.area > .004]
        _, i, k, h = best; P = [p for n, p in enumerate(P) if n not in (i, k)]+[h]

def top_of(T, piece, lo, hi):
    """Height that at least half of a piece reaches."""
    x0, z0, x1, z1 = piece.bounds; n = 9
    G = [q for q in (shapely.Point(x0+(x1-x0)*(a+.5)/n, z0+(z1-z0)*(b+.5)/n) for a in range(n) for b in range(n)) if piece.contains(q)] or [piece.representative_point()]
    M = T[(T[:, :, 0].min(1) < x1) & (T[:, :, 0].max(1) > x0) & (T[:, :, 2].min(1) < z1) & (T[:, :, 2].max(1) > z0)]; H = []
    a, b, c = M[:, 0], M[:, 1], M[:, 2]; d = (b[:, 2]-c[:, 2])*(a[:, 0]-c[:, 0])+(c[:, 0]-b[:, 0])*(a[:, 2]-c[:, 2]); ok = abs(d) > 1e-9; a, b, c, d = a[ok], b[ok], c[ok], d[ok]
    for q in G:
        u = ((b[:, 2]-c[:, 2])*(q.x-c[:, 0])+(c[:, 0]-b[:, 0])*(q.y-c[:, 2]))/d; v = ((c[:, 2]-a[:, 2])*(q.x-c[:, 0])+(a[:, 0]-c[:, 0])*(q.y-c[:, 2]))/d; w = 1-u-v
        y = (u*a[:, 1]+v*b[:, 1]+w*c[:, 1])[(u >= 0) & (v >= 0) & (w >= 0)]; y = y[(y > lo) & (y < hi)]
        if len(y): H.append(y.max())
    return float(np.median(H)) if H else None

def block(poly, y0, y1, skirt=0.):
    """An upright block. skirt widens its foot to make walkable edges."""
    foot = poly.buffer(skirt, join_style='bevel').convex_hull if skirt else poly
    return [(x, y1, z) for x, z in poly.exterior.coords[:-1]]+[(x, y0, z) for x, z in foot.exterior.coords[:-1]]

def void(rooms, front=False):
    """The inside of the rooms and their doorways, as one outline on the ground. front adds the way up to the door."""
    out = []
    for r in rooms:
        out.append(shapely.Point((r['lo'][0]+r['hi'][0])/2, -(r['lo'][1]+r['hi'][1])/2).buffer(r['round'], quad_segs=4) if 'round' in r else box(r['lo'][0], -r['hi'][1], r['hi'][0], -r['lo'][1]))
        x0, y0, x1, y1 = r['way']; out.append(box(x0, -y1-.35, x1, max(-y0, -r['outside'][1]) if front else -y0))
    return unary_union(out) if out else None

def indoors(rooms, solids):
    """The floor of each room with a walkable edge at the door, and the furniture."""
    out = []
    for r in rooms:
        if r['outside'][2] < .01 and r['floor'] < .3:      # On a porch the porch itself is the floor.
            x0, y0, x1, y1 = r['way']; f = r['floor']; y0 = min(y0, r['outside'][1]+.4)      # Level as far as the boards in front of the door, so no dip between them catches feet.
            out += [block(box(r['lo'][0], -r['hi'][1], r['hi'][0], -r['lo'][1]), DEPTH, f), block(box(x0, -y1-.35, x1, -y0), DEPTH, f)]
            out.append([(x, z, -y) for x in (x0, x1) for y, z in ((y0+.05, f), (y0+.05, DEPTH), (y0-f*SLOPE, 0), (y0-f*SLOPE, DEPTH))])
    return out+[block(box(x0, -y1, x1, -y0), z0-.05, z1) for x0, x1, y0, y1, z0, z1 in solids]

def solid(T, floor=0., knee=KNEE, head=HEAD, limit=1e9, plan=()):
    out = []; f = footprint(T, floor+knee, floor+head, plan=plan); f = f.difference(OPEN[1]) if OPEN[1] else f
    for p in polys(f):
        if p.area < .015: continue
        for q in convex(p): out.append(block(q, floor+(DEPTH if floor == 0 else -.1), max(min(top_of(T, q, floor+knee, limit) or 0, limit), floor+knee+.5)))
    return out

OPEN = [None, None]      # The rooms of the building at work, without and with the way up to the door. Each building is its own process or turn.
def low(T, blocked):
    """Slabs a hero walks over. Thin sticks and pebbles are left out."""
    out = []; r = .2; f = footprint(T, FEET, KNEE, .5); f = f.difference(OPEN[0]) if OPEN[0] else f; f = f.buffer(-r, join_style='mitre').buffer(r, join_style='mitre')
    for p in polys(f):
        for q in convex(Polygon(p.exterior).simplify(.08), .12):
            seen = q.difference(blocked.buffer(.03)).buffer(-.05).buffer(.05)      # The part that isn't hidden under a wall.
            h = max((top_of(T, s, FEET/2, KNEE) or 0 for s in polys(seen)), default=0)
            if h < FEET or q.area < .1 or seen.area < .05: continue
            if q.area < .9 and h > .2: out.append(block(q, DEPTH, h))              # Post bases and stones: walk round them.
            elif q.area > .4: out.append(block(q, 0, h, h*SLOPE))
    return out

# --- by hand, in Blender's axes like the model code: x right, y back, z up --------------------------
def cube(x0, x1, y0, y1, z0, z1): return [(x, z, -y) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
def ramp(w, n, y, rise, back, run=.36, x=0.):
    """Slope over the noses of steps() in assets_town.py, then level until back."""
    f = y-run*n/2; return [(x+s*w/2, z, -q) for s in (-1, 1) for q, z in ((f-run, 0), (f-run, DEPTH), (f+run*(n-1), rise*n), (back, rise*n), (back, DEPTH))]

def pagoda(T): return [cube(-4, 4, -4, 4, DEPTH, .6), ramp(2.4, 3, -4.9, .2, -3.9)]+solid(T, .6, .4)
def hall(T): return [cube(-5.5, 5.5, -3.4, 3.4, DEPTH, .7), ramp(3.4, 3, -4.2, .23, -3.3)]+solid(T, .7, .4)
def shrine(T): return [cube(-a, a, -a, a, DEPTH, h) for a, h in ((3.2, .35), (2.8, .75), (2.4, 1.15))]+[ramp(1.9, 5, -4.1, .23, -2.3)]+solid(T, 1.15, .4)
def stairs(T):
    out = [cube(-2.2, 2.2, -.25, 2.45, DEPTH, 2.08), ramp(2.6, 8, -1.5, .25, -.2)]
    for s in (-1, 1): out += [cube(*sorted((s*1.35, s*2.15)), -3.2, 0, DEPTH, .95), cube(*sorted((s*1.28, s*2.22)), -3.68, -2.72, DEPTH, 1.55), cube(*sorted((s*1.25, s*2.15)), -.45, .45, 0, 2.9)]
    return out+[cube(1.3, 2.2, 1.5, 2.3, 2, 2.75), cube(-2.78, -2.1, 0, .4, DEPTH, 1.4), cube(2.1, 2.78, .8, 1.2, .6, 2.7)]      # The last two are the pipes.
def bridge(T):
    g = lambda x: 1.7*(1-(x/4.6)**2); X = [-4.6+9.2*i/14 for i in range(15)]
    return [[(x, g(x)+.21, s*1.25) for x in X for s in (-1, 1)]+[(e*4.9, h, s*1.25) for e in (-1, 1) for s in (-1, 1) for h in (0, DEPTH)]]+[[(x, g(x)+1.17, s*1.15+d) for x in X for d in (-.12, .12)]+[(e*4.6, DEPTH, s*1.15+d) for e in (-1, 1) for d in (-.12, .12)] for s in (-1, 1)]
def station(T): return [cube(-8.15, 8.15, -3.4, 3.4, DEPTH, 4.4)]+solid(T, 4.4, .3, 2.0, 7.4)
def platform_stairs(T):
    L = 18*.38; return [ramp(2.7, 18, -L/2, 4.4/18, 0, .38)]+[[(s*1.45+d, z, -y) for d in (-.17, .17) for y, z in ((0, DEPTH), (-L-.6, DEPTH), (-L-.6, 1.2), (-L, 1.2), (0, 5.4))] for s in (-1, 1)]
def boarding_bridge(T): return [[(x, z, -y) for x in (-.68, .68) for y, z in ((.6, -.2), (0, .0), (-2.7, .0), (-2.95, -.1), (0, -.2))]]+[cube(*sorted((s*.65, s*.75)), -2.7, -.05, -.1, 1.0) for s in (-1, 1)]
HAND = {'Rail_PlatformStairs': platform_stairs, 'Rail_BoardingBridge': boarding_bridge, 'House_TeaPagoda': pagoda, 'House_CourtyardHall': hall, 'House_CliffShrine': shrine, 'Ruin_Stairs': stairs, 'Town_FootBridge': bridge, 'Rail_StationHall': station}


def shapes(name, T):
    if name in SOFT: return []
    note = f'{ROOMS}/{name}.json'; note = json.load(open(note)) if os.path.exists(note) else {'rooms': [], 'solids': []}; OPEN[:] = void(note['rooms']), void(note['rooms'], True)
    return outside(name, T)+indoors(**note)
def outside(name, T):
    if name in HAND: return HAND[name](T)
    if name.startswith('Tree_'): return solid(T, 0, .4 if name == 'Tree_HollowStump' else .7, 1.6, 4.0)      # The trunk. Roots and low twigs don't trip anyone.
    s = solid(T, 0, .25 if name.startswith('Plant_') else KNEE, plan=()); u = unary_union([MultiPoint([(p[0], p[2]) for p in b]).convex_hull for b in s]) if s else MultiPolygon()
    return s if name.startswith('Plant_') else s+low(T, u)

def one(path):
    name = os.path.basename(path)[3:-4]; j, raw = strip(*read(path)); T = triangles(j, raw, name not in GATEWAYS); S = shapes(name, T); raw += b'\0'*(-len(raw) % 4)
    for i, pts in enumerate(S):
        P = np.unique(np.round(np.array(pts), 3), axis=0); H = ConvexHull(P); P = P[H.vertices]; F = ConvexHull(P)
        tri = np.array([t if np.dot(np.cross(P[t[1]]-P[t[0]], P[t[2]]-P[t[0]]), e[:3]) > 0 else t[::-1] for t, e in zip(F.simplices, F.equations)])
        a = P.astype('<f4').tobytes(); b = tri.astype('<u2').tobytes(); at = len(raw); raw += a+b; raw += b'\0'*(-len(raw) % 4); v = len(j['bufferViews']); c = len(j['accessors'])
        j['bufferViews'] += [{'buffer': 0, 'byteOffset': at, 'byteLength': len(a), 'target': 34962}, {'buffer': 0, 'byteOffset': at+len(a), 'byteLength': len(b), 'target': 34963}]
        p32 = P.astype('<f4'); j['accessors'] += [{'bufferView': v, 'componentType': 5126, 'count': len(P), 'type': 'VEC3', 'min': p32.min(0).tolist(), 'max': p32.max(0).tolist()}, {'bufferView': v+1, 'componentType': 5123, 'count': tri.size, 'type': 'SCALAR'}]
        j['meshes'].append({'name': f'UCX_{name}_{i+1:02d}', 'primitives': [{'attributes': {'POSITION': c}, 'indices': c+1}]}); j['scenes'][0]['nodes'].append(len(j['nodes'])); j['nodes'].append({'name': f'Collision{i+1:02d}-convcolonly', 'mesh': len(j['meshes'])-1})
    write(path, j, raw); print(f'{name}: {len(S)} shapes', flush=True)

if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    N = [f'{GODOT}/SM_{n}.glb' for n in sys.argv[1:]] or sorted(glob.glob(GODOT+'/SM_*.glb'))
    with ProcessPoolExecutor() as ex: list(ex.map(one, N))
