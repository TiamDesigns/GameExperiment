"""Builds, bakes, exports and renders assets: python3 run.py [--fast] Name Name ..."""
import sys, os, json, math, time, glob
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import bpy, mathutils
from mathutils import Vector
import nt_look as L, nt_kit as K
import assets, foliage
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
SWING = {}      # Degrees each door leaf of the current model turns to open.
SHARED = os.environ.get('NT_SHARED', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Textures'))
def pack(gltf, glb, tex, rooms=()):
    """Joins .gltf and .bin into one .glb. Pictures stay in ../Textures, so models share the leaf and glow ones. Materials are written here, by name."""
    import struct
    j = json.load(open(gltf)); raw = open(os.path.dirname(gltf)+'/'+j['buffers'][0].pop('uri'), 'rb').read(); im = []; j['samplers'] = [{'magFilter': 9729, 'minFilter': 9987}]
    def t(n):
        if n not in im: im.append(n)
        return {'index': im.index(n)}
    for m in j['materials']:
        n = m['name']; m.clear(); m['name'] = n
        if n in ('M_Env_Leaves', 'M_Env_Leaves2'): m['name'] = 'M_Env_Leaves'; m.update(pbrMetallicRoughness={'baseColorTexture': t(n.replace('M_', 'T_')+'.png'), 'metallicFactor': 0, 'roughnessFactor': 1}, alphaMode='MASK', alphaCutoff=.4, doubleSided=True)
        elif n in ('M_Env_Glow', 'M_Env_Veil'): m.update(pbrMetallicRoughness={'baseColorTexture': t('T_Env_Glow.png'), 'baseColorFactor': [.3, .3, .3, 1], 'metallicFactor': 0, 'roughnessFactor': 1}, emissiveTexture=t('T_Env_Glow.png'), emissiveFactor=[1, 1, 1], doubleSided=n == 'M_Env_Veil')
        else:
            p = m['pbrMetallicRoughness'] = {'baseColorTexture': t(tex[0]), 'metallicFactor': 0, 'roughnessFactor': 1}
            if tex[1]: p['metallicRoughnessTexture'] = t(tex[1]); p['metallicFactor'] = .35      # Fully metal brass is black in a scene without a sky; the map keeps the true mask.
    for me in j['meshes']:
        for p in me['primitives']:
            if j['materials'][p['material']]['name'] != 'M_Env_Leaves': p['attributes'].pop('COLOR_0', None)
    g = lambda p: [round(p[0], 3), round(p[2], 3), round(-p[1], 3)]      # Blender's axes to Godot's.
    for i, q in enumerate(rooms):                        # Empty nodes that tell the game where each room is. nt_house.gd reads them.
        x0, y0, x1, y1 = *q['lo'], *q['hi']; c = g(((x0+x1)/2, (y0+y1)/2, q['floor'])); e = {'size': [round(2*q['round'], 3)]*2 if 'round' in q else [round(x1-x0, 3), round(y1-y0, 3)], 'inside': g(q['inside']), 'sill': g(q['sill']), 'outside': g(q['outside']), 'cut': q['cut'], 'light': q['light']}
        j['scenes'][0]['nodes'].append(len(j['nodes'])); j['nodes'].append({'name': f'Room{i+1}', 'translation': c, 'extras': e})
    for n in j['nodes']:
        if n['name'] in SWING: n['extras'] = {'swing': SWING[n['name']]}
    j['images'] = [{'uri': '../Textures/'+n} for n in im]; j['textures'] = [{'sampler': 0, 'source': i} for i in range(len(im))]
    a = json.dumps(j, separators=(',', ':')).encode(); a += b' '*(-len(a) % 4); raw += b'\0'*(-len(raw) % 4)
    with open(glb, 'wb') as f: f.write(struct.pack('<III', 0x46546C67, 2, 28+len(a)+len(raw))+struct.pack('<II', len(a), 0x4E4F534A)+a+struct.pack('<II', len(raw), 0x004E4942)+raw)
def leafy(lv):
    """Both leaf textures get their own slot. An unused one is dropped on export."""
    for n in ('T_Env_Leaves', 'T_Env_Leaves2'): m = (bpy.data.materials.get(n.replace('T_', 'M_')) or L.leaves_material(bpy.data.images.load(f'{SHARED}/{n}.png'))) if any((p.material_index == 1) == (n[-1] == '2') for p in lv.data.polygons) else None; lv.data.materials.append(m); m and setattr(m, 'name', n.replace('T_', 'M_'))
def export(P, d, name, tex, rooms=()):
    import shutil
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in P]; bpy.context.view_layer.objects.active = P[0]; os.makedirs(d+'/tmp')
    bpy.ops.export_scene.gltf(filepath=f'{d}/tmp/a.gltf', export_format='GLTF_SEPARATE', use_selection=True, export_apply=False, export_yup=True, export_animations=False, export_image_format='NONE', export_vertex_color='ACTIVE', export_extras=False)
    pack(f'{d}/tmp/a.gltf', f'{d}/SM_{name}.glb', tex, rooms); shutil.rmtree(d+'/tmp')
LIGHT = lambda n: n.startswith('Tree_')             # These also get SM_<Name>_Light.glb with the same textures, to fill forests with.
def light(name, ob, d, tex, budget=1500):
    """Fewer, larger leaf cards on a thinned trunk."""
    foliage.LIGHT = K.LITE = True; kit = assets.ALL[name][0](); kit, wonk = kit if isinstance(kit, tuple) else (kit, 0); kit.finish(wonk); lv = kit.L.build('leaves', kit.lights()); foliage.LIGHT = K.LITE = False; P = []
    lt = sum(len(p.vertices)-2 for p in lv.data.polygons) if lv else 0
    if lv: leafy(lv)
    if ob:
        q = ob.copy(); q.data = ob.data.copy(); bpy.context.collection.objects.link(q); n = sum(len(p.vertices)-2 for p in q.data.polygons); m = q.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, max(160, min(budget-lt, 520))/n); bpy.ops.object.select_all(action='DESELECT'); q.select_set(True); bpy.context.view_layer.objects.active = q; bpy.ops.object.modifier_apply(modifier='d'); P.append(q)
    if lv: P.append(lv)
    if len(P) > 1: bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in P]; bpy.context.view_layer.objects.active = P[0]; bpy.ops.object.join()
    P[0].name = P[0].data.name = f'SM_{name}_Light'; export(P[:1], d, name+'_Light', tex); n = sum(len(p.vertices)-2 for p in P[0].data.polygons); bpy.data.objects.remove(P[0]); return n
SPLIT = {'Ice_BlockBroken', 'Rock_BlockBroken'}     # Every loose piece becomes its own node, with its origin in its middle.
ROOFS = {'Rail_StationHall': 7.35}
def one(name, fast):
    import bmesh, shutil
    t0 = time.time(); clear(); K.RETOPO.clear(); K.FAILED.clear(); fn, tex = assets.ALL[name]; k = fn(); kit, wonk = k if isinstance(k, tuple) else (k, 0); d = f'{OUT}/{name}'; shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    kit.finish(wonk); ob = kit.build('SM_'+name, 21 if name.startswith('Rock') else 32); lv = kit.L.build('leaves', kit.lights()); gl = kit.build_glow('glow'); img = (None, None); bpy.context.view_layer.update(); r = {}
    if fast: tex //= 2
    if ob:
        ob.select_set(True); bpy.context.view_layer.objects.active = ob; ob.data.uv_layers.active = ob.data.uv_layers['UVMap']
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.0015, scale_to_bounds=False)
        b = bmesh.from_edit_mesh(ob.data); uv = b.loops.layers.uv['UVMap']; inn = b.faces.layers.int['indoors']; low = 0
        for f in b.faces:                                      # The camera never sees undersides, so they get little of the texture.
            if f[inn]:                                         # Rooms are seen for a moment, so they get less too.
                low += 1
                for q in f.loops: q[uv].uv *= .6
            if f.normal.z < -.6:
                low += 1
                for q in f.loops: q[uv].uv *= .35
        bmesh.update_edit_mesh(ob.data)
        if low: bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=.0022, shape_method='AABB')
        bpy.ops.object.mode_set(mode='OBJECT'); surf = [{'snow': 'M_Env_Snow', 'ice': 'M_Env_Ice'}.get(m.name[2:].rsplit('_', 1)[0], 'M_Painted_'+name) for m in ob.data.materials]; slot = sorted(set(surf)); where = [slot.index(surf[p.material_index]) for p in ob.data.polygons]; img = L.bake_paint(ob, f'{d}/T_{name}_D.png', tex, 1 if fast else 2); ob.data.materials.clear(); [ob.data.materials.append(L.final_material(q, img[0], 1)) for q in slot]; m = ob.data.materials[-1]
        if img[1]: T = m.node_tree; t = T.nodes.new('ShaderNodeTexImage'); t.image = img[1]; q = T.nodes.new('ShaderNodeSeparateColor'); T.links.new(t.outputs[0], q.inputs[0]); T.links.new(q.outputs[1], T.nodes['Principled BSDF'].inputs['Roughness']); T.links.new(q.outputs[2], T.nodes['Principled BSDF'].inputs['Metallic'])
        ob.data.polygons.foreach_set('material_index', where); ob.data.uv_layers.remove(ob.data.uv_layers['puv'])
        for a in ('rnd', 'grad'): ob.data.attributes.remove(ob.data.attributes[a])
        del ob['paints']; r = check(ob); a = ob.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', [1.]*4*len(ob.data.vertices))
    share = lambda n: bpy.data.images.load(f'{SHARED}/{n}')
    if lv: leafy(lv); r['leaf_tris'] = sum(len(p.vertices)-2 for p in lv.data.polygons)
    if gl:
        gi = share('T_Env_Glow.png'); mats = [n for n, on in (('M_Env_Glow', not all(kit.veil)), ('M_Env_Veil', any(kit.veil))) if on]; [gl.data.materials.append(L.glow_texture_material(n, gi)) for n in mats]; gl.data.polygons.foreach_set('material_index', [mats.index('M_Env_Veil' if v else 'M_Env_Glow') for v in kit.veil[:len(gl.data.polygons)]])
        a = gl.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', [1.]*4*len(gl.data.vertices)); r['glow_tris'] = sum(len(p.vertices)-2 for p in gl.data.polygons)
    texs = (f'T_{name}_D.png', f'T_{name}_ORM.png' if img[1] else None); os.makedirs(d, exist_ok=True)
    if LIGHT(name): r['light_tris'] = light(name, ob, d, texs)
    P = [o for o in (ob, lv, gl) if o]; bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in P]; bpy.context.view_layer.objects.active = P[0]
    if len(P) > 1: bpy.ops.object.join()
    ob = P[0]; ob.name = ob.data.name = 'SM_'+name; r['tris'] = sum(len(p.vertices)-2 for p in ob.data.polygons); V = [v.co for v in ob.data.vertices]; r['size'] = [round(max(v[i] for v in V)-min(v[i] for v in V), 2) for i in range(3)]; r['ground'] = round(min(v.z for v in V), 3); r['materials'] = len(ob.data.materials); r['texture'] = tex; r['metal'] = bool(img[1]); r['retopo_failed'] = list(K.FAILED)
    if name in ROOFS:                                          # A roof over a walkway is its own part, so the game can fade it.
        for v in ob.data.vertices: v.select = False
        for e in ob.data.edges: e.select = False
        for p in ob.data.polygons: p.select = p.center.z > ROOFS[name]
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT'); q = [o for o in bpy.context.selected_objects if o != ob][0]; q.name = q.data.name = f'SM_{name}_Roof'; r['roof_part'] = True
    SWING.clear()
    def part(select, new):
        """Moves the selected faces into an object of their own."""
        for v in ob.data.vertices: v.select = False
        for e in ob.data.edges: e.select = False
        for p in ob.data.polygons: p.select = select(p)
        if not any(p.select for p in ob.data.polygons): return None
        bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT'); q = [o for o in bpy.context.selected_objects if o != ob][0]; q.name = q.data.name = new; made.append(q); return q
    made, was = [], list(bpy.context.selected_objects)
    for i, h in enumerate(kit.doors):                          # Door leaves, with their origin at the hinge.
        at = ob.data.attributes['leaf'].data; q = part(lambda p, i=i: at[p.index].value == i+1, f'Door{i+1}'); q.data.transform(mathutils.Matrix.Translation(-h['hinge'])); q.location = h['hinge']; SWING[q.name] = h['swing']
    if kit.rooms:                                              # Cut everything above chest height loose, so the game can look into the room.
        q = kit.rooms[0]; b = bmesh.new(); b.from_mesh(ob.data); cut = q['cut']; ex, ey, high = q['only'] or (99, 99, 0); hit = lambda c: c.z > high or (q['lo'][0]-ex < c.x < q['hi'][0]+ex and q['lo'][1]-ey < c.y < q['hi'][1]+ey)
        G = [f for f in b.faces if min(v.co.z for v in f.verts) < cut-1e-4 and max(v.co.z for v in f.verts) > cut+1e-4 and hit(f.calc_center_median())]; G += list({x for f in G for x in (*f.edges, *f.verts)}); bmesh.ops.bisect_plane(b, geom=G, dist=1e-4, plane_co=(0, 0, cut), plane_no=(0, 0, 1)); b.to_mesh(ob.data); b.free()
        part(lambda p: p.center.z > cut and hit(p.center), f'SM_{name}_Upper')
    json.dump(dict(rooms=kit.rooms, solids=kit.solids), open(f'{d}/rooms.json', 'w'))
    for o in [ob, *made]:
        for a in ('leaf', 'indoors'):
            if a in o.data.attributes: o.data.attributes.remove(o.data.attributes[a])
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in was+made]; bpy.context.view_layer.objects.active = ob
    if name in SPLIT:
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.separate(type='LOOSE'); bpy.ops.object.mode_set(mode='OBJECT'); Q = sorted(bpy.context.selected_objects, key=lambda o: (min((o.matrix_world@v.co).z for v in o.data.vertices), o.name)); bpy.ops.object.origin_set(type='ORIGIN_CENTER_OF_VOLUME'); r['pieces'] = len(Q)
        for i, o in enumerate(Q): o.name = o.data.name = f'Piece_{i+1:02d}'
    export(list(bpy.context.selected_objects), d, name, texs, kit.rooms)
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
