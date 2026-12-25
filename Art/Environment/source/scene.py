"""Composes baked assets into a town and renders it: python3 scene.py out.png mode w h [scale]"""
import sys, os, math, random; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import bpy, numpy as np
from mathutils import Vector, noise
import nt_look as L, nt_kit as K
OUT = os.environ.get('NT_OUT', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'models')); MISSING = set()
class Scene:
    def __init__(s): bpy.ops.wm.read_factory_settings(use_empty=True); s.lib = {}; s.n = 1; s.lamps = []
    def put(s, name, x, y, rot=0, sc=1, z=0):
        if name not in s.lib:
            p = f'{OUT}/{name}/SM_{name}.blend'
            if not os.path.exists(p): MISSING.add(name); s.lib[name] = None
            else:
                with bpy.data.libraries.load(p) as (a, b): b.meshes = ['SM_'+name]
                s.lib[name] = b.meshes[0]
        if not s.lib[name]: return
        o = bpy.data.objects.new(name, s.lib[name]); bpy.context.scene.collection.objects.link(o); o.location = (x, y, z); o.rotation_euler = (0, 0, math.radians(rot)); o.scale = (sc,)*3; s.n += 1; o.pass_index = s.n; return o
    def light(s, x, y, z, e=60, c='ffb347', r=9): s.lamps.append((x, y, z, e, c))
    def ground(s, img, size=120):
        """Flat ground with a painted picture that covers size metres each way."""
        from PIL import Image
        p = f'/tmp/ground_{os.getpid()}.png'; Image.fromarray((np.clip(img, 0, 1)*255).astype(np.uint8)).save(p); q = 500; h = size/2
        for name, V, uv in (('ground', [(-h, -h, 0), (h, -h, 0), (h, h, 0), (-h, h, 0)], [(0, 0), (1, 0), (1, 1), (0, 1)]), ('far', [(-q, -q, -.05), (q, -q, -.05), (q, q, -.05), (-q, q, -.05)], [(.01, .01)]*4)):
            me = bpy.data.meshes.new(name); me.from_pydata(V, [], [(0, 1, 2, 3)]); me.uv_layers.new(name='UVMap').data.foreach_set('uv', [c for u in uv for c in u]); me.materials.append(L.final_material(name, bpy.data.images.load(p), 2)); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
def lerp(a, b, t): return tuple(x+(y-x)*t for x, y in zip(a, b))
def srgb(h, k): return np.array([max(0, 12.92*c if c <= .0031308 else 1.055*c**(1/2.4)-.055) for c in L.calm(h, k)])
def desert(paths, rails=None, plaza=None, size=120, n=3000, seed=2):
    """Painted desert floor: broad calm brush patches, stone paths and darker ballast under the rails. Returns an sRGB picture."""
    from scipy.spatial import cKDTree; from scipy import ndimage as ni
    rr = np.random.default_rng(seed); ax = (np.arange(n)+.5)/n*size-size/2; X, Y = np.meshgrid(ax, ax[::-1])
    def soft(cells): z = rr.random((cells+3, cells+3)); return ni.zoom(z, n/cells, order=3)[:n, :n]
    wx, wy = X+1.1*(soft(60)-.5)*2+.25*(soft(300)-.5)*2, Y+1.1*(soft(60)-.5)*2+.25*(soft(300)-.5)*2
    def cells(x, y, s, stretch=1.0, edge=False):
        m = int((size/s+4)**2); P = rr.random((m, 2))*(size+4*s)-size/2-2*s; P[:, 1] /= 1; t = cKDTree(P*[1, stretch]); d, i = t.query(np.stack([x.ravel(), y.ravel()*stretch], 1).astype(np.float32), k=2 if edge else 1, workers=2)
        v = rr.random(m); return (v[i[:, 0]].reshape(n, n), (d[:, 1]-d[:, 0]).reshape(n, n)) if edge else v[i].reshape(n, n)
    ramp = np.array([srgb(h, .8) for h in ('9d7259', 'ad8064', 'b98f6e', 'c59c79')]); t = .42*np.clip(soft(14), 0, 1)+.38*cells(wx, wy, 3.4, 1.7)+.20*cells(wx, wy, .9, 1.8); t = np.clip((t-.25)*1.7, 0, .999)*3; i = t.astype(int); f = (t-i)[..., None]*.6; img = ramp[i]*(1-f)+ramp[i+1]*f
    D = np.full((n, n), 9.0)
    for (x0, y0), (x1, y1), w in paths: dx, dy = x1-x0, y1-y0; u = np.clip(((wx-x0)*dx+(wy-y0)*dy)/(dx*dx+dy*dy), 0, 1); D = np.minimum(D, np.hypot(wx-x0-u*dx, wy-y0-u*dy)-w)
    if plaza: D = np.minimum(D, np.hypot(X-plaza[0], Y-plaza[1])-plaza[2])
    v, e = cells(X+.15*(wx-X), Y+.15*(wy-Y), 1.15, 1.0, True); pr = np.array([srgb(h, .7) for h in ('7d6d66', '8d7c70', 'a08e7f')]); q = v*1.99; j = q.astype(int); pave = pr[j]*(1-(q-j)[..., None])+pr[j+1]*(q-j)[..., None]
    pave = np.where((e < .085)[..., None], srgb('6b5b59', .8), pave); keep = (D+.9*(v-.5) < 0)&(D < .55); edge = (D < .8)&~keep; img = np.where(edge[..., None], img*.88, img); img = np.where(keep[..., None], pave, img)
    if rails is not None:
        b = np.abs(Y-rails) < 7.3+.8*(soft(80)-.5); v = cells(X, Y, .5); g = srgb('6f5d5a', .8)*(1-v[..., None])+srgb('927f74', .7)*v[..., None]; img = np.where(b[..., None], g, img)
    return img
def rails(s, y0, x0=-120, x1=120):
    k = K.Kit(9)
    for cy in (-4.2, 4.2):
        for r in (-.75, .75): k.box((x1-x0, .2, .26), ((x0+x1)/2, y0+cy+r, .33), 'iron', b=.04)
        for i in range(int((x1-x0)/1.5)): k.box((.55, 2.7, .22), (x0+i*1.5, y0+cy, .12), 'wooddark', (0, 0, k.u(-3, 3)), b=.05)
    me = bpy.data.meshes.new('rails'); me.from_pydata([tuple(p) for p in k.v], [], k.f)
    for h, kd in (('5d6270', 1), ('5a4238', 1)):
        m = L.final_material('r'+h, None, kd); m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*L.hexlin(h), 1); me.materials.append(m)
    me.polygons.foreach_set('material_index', [0 if p == 'iron' else 1 for p in k.paint]); o = bpy.data.objects.new('rails', me); bpy.context.scene.collection.objects.link(o); s.n += 1; o.pass_index = s.n
def shoot(s, out, w, h, target, dist=55, el=50, az=0, fov=60, night=False, ss=1.5, samples=3, fog=None):
    sc = bpy.context.scene; c = bpy.data.objects.new('cam', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.data.sensor_width = 36; c.data.lens = 18/math.tan(math.radians(fov/2)); c.data.clip_end = 2000
    a, e = math.radians(az), math.radians(el); d = Vector((math.sin(a)*math.cos(e), -math.cos(a)*math.cos(e), math.sin(e))); c.location = Vector(target)+d*dist; c.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    l = bpy.data.lights.new('sun', 'SUN'); l.angle = 0; o = bpy.data.objects.new('sun', l); sc.collection.objects.link(o); sa, se = math.radians(-62), math.radians(46); o.rotation_euler = Vector((math.sin(sa)*math.cos(se), -math.cos(sa)*math.cos(se), math.sin(se))).to_track_quat('Z', 'Y').to_euler()
    if night:
        l.energy = math.pi*.32; l.color = (.45, .62, 1.0)
        for x, y, z, en, col in s.lamps:
            p = bpy.data.lights.new('p', 'POINT'); p.energy = en*2.6; p.color = L.hexlin(col); p.shadow_soft_size = .02; q = bpy.data.objects.new('p', p); q.location = (x, y, z); sc.collection.objects.link(q)
    else: l.energy = math.pi; l.color = L.SUN_RGB
    W, H = int(w*ss), int(h*ss); ex = out+'.exr'; L.render_passes(ex, W, H, samples if not night else 8); p = L.read_passes(ex); os.remove(ex)
    kw = dict(ground_flat=False, fog=fog, px=w/1920*1.0)
    im = L.ink(p, -d, w, bg=((.09, .10, .20), (.05, .05, .11)), ambient=.34, sun=1.2, glow=1.5, smooth=True, **kw) if night else L.ink(p, -d, w, **kw)
    im.save(out, quality=92); print('saved', out, 'missing', sorted(MISSING))
