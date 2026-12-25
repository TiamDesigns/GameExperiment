"""Builds, bakes, exports and renders assets: python3 run.py [--fast] Name Name ..."""
import sys, os, json, math, time, glob
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import bpy
from mathutils import Vector
import nt_look as L, nt_kit as K
import assets
OUT = os.environ.get('NT_OUT', 'nt_out')  # Never the finished models folder, so a trial build can't overwrite them.
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def camera(ob, az=-32, el=22, w=1350, h=1350, lens=70, fit=1.2):
    s = bpy.context.scene; c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(c); s.camera = c; c.data.lens = lens
    a, e = math.radians(az), math.radians(el); d = Vector((math.sin(a)*math.cos(e), -math.cos(a)*math.cos(e), math.sin(e)))
    c.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); M = c.rotation_euler.to_matrix(); r, u = M.col[0], M.col[1]
    P = [Vector(b) for b in ob.bound_box]; t = 18/lens*(1 if w >= h else w/h); tv = t*h/w
    V = [v.co for v in ob.data.vertices][::max(1, len(ob.data.vertices)//3000)]
    ctr = sum(P, Vector())/8; dist = 1
    for _ in range(4):
        dd = [(v-ctr) for v in V]; dist = max(max(abs(q.dot(r))/t, abs(q.dot(u))/tv)+q.dot(d) for q in dd)*fit
        pr = [(q.dot(r)/(dist-q.dot(d)), q.dot(u)/(dist-q.dot(d))) for q in dd]
        ctr = ctr+r*(max(p[0] for p in pr)+min(p[0] for p in pr))/2*dist+u*(max(p[1] for p in pr)+min(p[1] for p in pr))/2*dist
    c.location = ctr+d*dist; c.data.clip_end = 2000; return -d
def sun(az=-68, el=48, st=math.pi):
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = st; l.angle = 0; l.color = L.SUN_RGB; o = bpy.data.objects.new('sun', l); bpy.context.scene.collection.objects.link(o)
    a, e = math.radians(az), math.radians(el); o.rotation_euler = Vector((math.sin(a)*math.cos(e), -math.cos(a)*math.cos(e), math.sin(e))).to_track_quat('Z', 'Y').to_euler()
def check(ob):
    import bmesh
    b = bmesh.new(); b.from_mesh(ob.data); r = dict(tris=sum(len(f.verts)-2 for f in b.faces), quads=round(sum(len(f.verts) == 4 for f in b.faces)/len(b.faces), 3),
        zero=sum(f.calc_area() < 1e-9 for f in b.faces), overshared=sum(len(e.link_faces) > 2 for e in b.edges), loose=sum(not v.link_faces for v in b.verts))
    b.free(); uv = ob.data.uv_layers['UVMap'].data; r['uv_out'] = sum(not(-.001 <= c <= 1.001) for d in uv for c in d.uv)
    d = ob.dimensions; r['size'] = [round(x, 2) for x in d]; r['ground'] = round(min(v.co.z for v in ob.data.vertices), 3); return r
def one(name, fast):
    t0 = time.time(); tk = lambda w: print('  ', name, w, round(time.time()-t0, 1), flush=True); clear(); K.RETOPO.clear(); K.FAILED.clear(); fn, tex = assets.ALL[name]; k = fn(); kit, wonk = k if isinstance(k, tuple) else (k, 0)
    ob = kit.build('SM_'+name, wonk, 21 if name.startswith('Rock') else 32); bpy.context.view_layer.update()
    tk('built'); ob.select_set(True); bpy.context.view_layer.objects.active = ob; ob.data.uv_layers.active = ob.data.uv_layers['UVMap']
    if fast: tex = 512
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.0015, scale_to_bounds=True); bpy.ops.object.mode_set(mode='OBJECT')
    tk('uv'); d = f'{OUT}/{name}'; os.makedirs(d, exist_ok=True); paints = list(ob['paints'])
    img = L.bake_paint(ob, f'{d}/T_{name}_D.png', tex, 2 if fast else 3)
    tk('baked'); kinds = [3 if p in L.GLOWS else 2 if p in L.FOLIAGE else 1 for p in paints]; mats = []; remap = []
    cache = {}
    for p, kd in zip(paints, kinds):
        key = p if kd == 3 else kd
        if key not in cache: cache[key] = len(mats); mats.append(ob.data.materials[paints.index(p)] if kd == 3 else L.final_material({1: 'M_Painted_', 2: 'M_Foliage_'}[kd]+name, img, kd))
        remap.append(cache[key])
    ix = [remap[f.material_index] for f in ob.data.polygons]; ob.data.materials.clear()
    for m in mats: ob.data.materials.append(m)
    ob.data.polygons.foreach_set('material_index', ix); ob.data.uv_layers.remove(ob.data.uv_layers['puv'])
    for a in ('rnd', 'grad'): ob.data.attributes.remove(ob.data.attributes[a])
    del ob['paints']; ob.pass_index = 1; r = check(ob); r['texture'] = tex; r['retopo'] = list(K.RETOPO); r['materials'] = len(mats); r['retopo_failed'] = list(K.FAILED)
    if not fast:
        for m in mats:                                         # Exported glow slots carry no node-only data.
            for n in m.node_tree.nodes:
                if n.type == 'TEX_IMAGE': n.image.filepath = f'//T_{name}_D.png'
        bpy.ops.wm.save_as_mainfile(filepath=f'{d}/SM_{name}.blend', compress=True)
        bpy.ops.export_scene.fbx(filepath=f'{d}/SM_{name}.fbx', use_selection=True, object_types={'MESH'}, mesh_smooth_type='FACE', path_mode='RELATIVE', axis_forward='-Z', axis_up='Y', add_leaf_bones=False)
    g = bpy.data.meshes.new('g'); q = 400; g.from_pydata([(-q, -q, 0), (q, -q, 0), (q, q, 0), (-q, q, 0)], [], [(0, 1, 2, 3)]); go = bpy.data.objects.new('g', g); bpy.context.scene.collection.objects.link(go); g.materials.append(L.final_material('G', None, 1))
    sun()
    for tag, az, el in (('', -32, 22), ('_top', 0, 50)):
        w = 600 if fast else 1200; view = camera(ob, az, el, w=w, h=w); L.render_passes(f'{d}/p.exr', w, w, 2 if fast else 3)
        L.ink(L.read_passes(f'{d}/p.exr'), view, 450 if fast else 800, px=1.0 if fast else 1.6).save(f'{d}/{name}{tag}.png'); os.remove(f'{d}/p.exr')
    r['seconds'] = round(time.time()-t0, 1); json.dump(r, open(f'{d}/check.json', 'w')); print('OK', name, json.dumps(r), flush=True)
if __name__ == '__main__':
    fast = '--fast' in sys.argv
    for n in [a for a in sys.argv[1:] if a[0] != '-']:
        if not fast and os.path.exists(f'{OUT}/{n}/check.json'): continue
        try: one(n, fast)
        except Exception:
            import traceback; print('FAIL', n, traceback.format_exc()[-900:], flush=True)
