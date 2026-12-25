"""Builds, bakes, exports and renders assets: python3 run.py [--fast] Name Name ..."""
import sys, os, json, math, time, glob
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import bpy
from mathutils import Vector
import nt_look as L, nt_kit as K
import assets
OUT = os.environ.get('NT_OUT', 'nt_out')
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
SHARED = os.environ.get('NT_SHARED', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Textures'))
def pack(gltf, glb, tex):
    """Joins .gltf and .bin into one .glb. Pictures stay in ../Textures, so models share the leaf and glow ones. Materials are written here, by name."""
    import struct
    j = json.load(open(gltf)); raw = open(os.path.dirname(gltf)+'/'+j['buffers'][0].pop('uri'), 'rb').read(); im = []; j['samplers'] = [{'magFilter': 9729, 'minFilter': 9987}]
    def t(n):
        if n not in im: im.append(n)
        return {'index': im.index(n)}
    for m in j['materials']:
        n = m['name']; m.clear(); m['name'] = n
        if n == 'M_Env_Leaves': m.update(pbrMetallicRoughness={'baseColorTexture': t('T_Env_Leaves.png'), 'metallicFactor': 0, 'roughnessFactor': 1}, alphaMode='MASK', alphaCutoff=.4, doubleSided=True)
        elif n in ('M_Env_Glow', 'M_Env_Veil'): m.update(pbrMetallicRoughness={'baseColorTexture': t('T_Env_Glow.png'), 'baseColorFactor': [.3, .3, .3, 1], 'metallicFactor': 0, 'roughnessFactor': 1}, emissiveTexture=t('T_Env_Glow.png'), emissiveFactor=[1, 1, 1], doubleSided=n == 'M_Env_Veil')
        else:
            p = m['pbrMetallicRoughness'] = {'baseColorTexture': t(tex[0]), 'metallicFactor': 0, 'roughnessFactor': 1}
            if tex[1]: p['metallicRoughnessTexture'] = t(tex[1]); p['metallicFactor'] = .35      # Fully metal brass is black in a scene without a sky; the map keeps the true mask.
    for me in j['meshes']:
        for p in me['primitives']:
            if j['materials'][p['material']]['name'] != 'M_Env_Leaves': p['attributes'].pop('COLOR_0', None)
    j['images'] = [{'uri': '../Textures/'+n} for n in im]; j['textures'] = [{'sampler': 0, 'source': i} for i in range(len(im))]
    a = json.dumps(j, separators=(',', ':')).encode(); a += b' '*(-len(a) % 4); raw += b'\0'*(-len(raw) % 4)
    with open(glb, 'wb') as f: f.write(struct.pack('<III', 0x46546C67, 2, 28+len(a)+len(raw))+struct.pack('<II', len(a), 0x4E4F534A)+a+struct.pack('<II', len(raw), 0x004E4942)+raw)
ROOFS = {'Rail_StationHall': 7.35}
def one(name, fast):
    import bmesh, shutil
    t0 = time.time(); clear(); K.RETOPO.clear(); K.FAILED.clear(); fn, tex = assets.ALL[name]; k = fn(); kit, wonk = k if isinstance(k, tuple) else (k, 0); d = f'{OUT}/{name}'; shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    kit.finish(wonk); ob = kit.build('SM_'+name, 21 if name.startswith('Rock') else 32); lv = kit.L.build('leaves', kit.lights()); gl = kit.build_glow('glow'); img = (None, None); bpy.context.view_layer.update(); r = {}
    if fast: tex //= 2
    if ob:
        ob.select_set(True); bpy.context.view_layer.objects.active = ob; ob.data.uv_layers.active = ob.data.uv_layers['UVMap']
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.0015, scale_to_bounds=False)
        b = bmesh.from_edit_mesh(ob.data); uv = b.loops.layers.uv['UVMap']; low = 0
        for f in b.faces:                                      # The camera never sees undersides, so they get little of the texture.
            if f.normal.z < -.6:
                low += 1
                for q in f.loops: q[uv].uv *= .35
        bmesh.update_edit_mesh(ob.data)
        if low: bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=.0022, shape_method='AABB')
        bpy.ops.object.mode_set(mode='OBJECT'); img = L.bake_paint(ob, f'{d}/T_{name}_D.png', tex, 1 if fast else 2); ob.data.materials.clear(); m = L.final_material('M_Painted_'+name, img[0], 1); ob.data.materials.append(m)
        if img[1]: T = m.node_tree; t = T.nodes.new('ShaderNodeTexImage'); t.image = img[1]; q = T.nodes.new('ShaderNodeSeparateColor'); T.links.new(t.outputs[0], q.inputs[0]); T.links.new(q.outputs[1], T.nodes['Principled BSDF'].inputs['Roughness']); T.links.new(q.outputs[2], T.nodes['Principled BSDF'].inputs['Metallic'])
        ob.data.polygons.foreach_set('material_index', [0]*len(ob.data.polygons)); ob.data.uv_layers.remove(ob.data.uv_layers['puv'])
        for a in ('rnd', 'grad'): ob.data.attributes.remove(ob.data.attributes[a])
        del ob['paints']; r = check(ob); a = ob.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', [1.]*4*len(ob.data.vertices))
    share = lambda n: bpy.data.images.load(f'{SHARED}/{n}')
    if lv: lv.data.materials.append(L.leaves_material(share('T_Env_Leaves.png'))); r['leaf_tris'] = sum(len(p.vertices)-2 for p in lv.data.polygons)
    if gl:
        gi = share('T_Env_Glow.png'); mats = [n for n, on in (('M_Env_Glow', not all(kit.veil)), ('M_Env_Veil', any(kit.veil))) if on]; [gl.data.materials.append(L.glow_texture_material(n, gi)) for n in mats]; gl.data.polygons.foreach_set('material_index', [mats.index('M_Env_Veil' if v else 'M_Env_Glow') for v in kit.veil[:len(gl.data.polygons)]])
        a = gl.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', [1.]*4*len(gl.data.vertices)); r['glow_tris'] = sum(len(p.vertices)-2 for p in gl.data.polygons)
    P = [o for o in (ob, lv, gl) if o]; bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in P]; bpy.context.view_layer.objects.active = P[0]
    if len(P) > 1: bpy.ops.object.join()
    ob = P[0]; ob.name = ob.data.name = 'SM_'+name; r['tris'] = sum(len(p.vertices)-2 for p in ob.data.polygons); V = [v.co for v in ob.data.vertices]; r['size'] = [round(max(v[i] for v in V)-min(v[i] for v in V), 2) for i in range(3)]; r['ground'] = round(min(v.z for v in V), 3); r['materials'] = len(ob.data.materials); r['texture'] = tex; r['metal'] = bool(img[1]); r['retopo_failed'] = list(K.FAILED)
    if name in ROOFS:                                          # A roof over a walkway is its own part, so the game can fade it.
        for v in ob.data.vertices: v.select = False
        for e in ob.data.edges: e.select = False
        for p in ob.data.polygons: p.select = p.center.z > ROOFS[name]
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT'); q = [o for o in bpy.context.selected_objects if o != ob][0]; q.name = q.data.name = f'SM_{name}_Roof'; r['roof_part'] = True
    os.makedirs(d+'/tmp'); bpy.ops.export_scene.gltf(filepath=f'{d}/tmp/a.gltf', export_format='GLTF_SEPARATE', use_selection=True, export_apply=False, export_yup=True, export_animations=False, export_image_format='NONE', export_vertex_color='ACTIVE', export_extras=False)
    pack(f'{d}/tmp/a.gltf', f'{d}/SM_{name}.glb', (f'T_{name}_D.png', f'T_{name}_ORM.png' if img[1] else None)); shutil.rmtree(d+'/tmp')
    if not fast:
        for i in bpy.data.images:
            if i.filepath: b = os.path.basename(i.filepath); i.filepath = '//'+b if b.startswith('T_'+name) else '//../../Textures/'+b
        bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=f'{d}/SM_{name}.blend', compress=True)
    r['seconds'] = round(time.time()-t0, 1); json.dump(r, open(f'{d}/check.json', 'w')); print('OK', name, json.dumps(r), flush=True)
if __name__ == '__main__':
    fast = '--fast' in sys.argv
    for n in [a for a in sys.argv[1:] if a[0] != '-']:
        if not fast and os.path.exists(f'{OUT}/{n}/check.json'): continue
        try: one(n, fast)
        except Exception:
            import traceback; print('FAIL', n, traceback.format_exc()[-900:], flush=True)
