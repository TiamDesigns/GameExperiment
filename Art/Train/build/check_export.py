"""Opens every FBX in an empty Blender and compares it with the manifest."""
import sys, os, json, bpy, bmesh
D = sys.argv[sys.argv.index("--") + 1]
man = json.load(open(D + "/asset-manifest.json"))["objects"]; bad = 0
for m in man:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath="%s/FBX/%s.fbx" % (D, m["name"]))
    O = bpy.data.objects; e = []
    o = O.get(m["name"])
    if not o: print("MISSING", m["name"]); bad += 1; continue
    tris = sum(len(p.vertices) - 2 for p in o.data.polygons); size = [round(v, 2) for v in o.dimensions]
    w = o.matrix_world
    pts = [w @ v.co for v in o.data.vertices]; ws = [round(max(p[i] for p in pts) - min(p[i] for p in pts), 2) for i in range(3)]
    if tris != m["tris"]: e.append("tris %d" % tris)
    if any(abs(a - b) > .02 for a, b in zip(ws, m["size_m"])): e.append("size %s" % ws)
    uv = o.data.uv_layers.active
    tile = m["name"].startswith("SM_Aura")                       # the aura texture repeats along U on purpose
    if not uv or not tile and any(not (-.001 <= l.uv.x <= 1.001 and -.001 <= l.uv.y <= 1.001) for l in uv.data): e.append("uv")
    ux = [q for q in O if q.name.startswith("UCX_")]; so = [q for q in O if q.name.startswith("SOCKET_")]
    if len(ux) != m["collision"] or len(so) != len(m["sockets"]): e.append("ucx %d sockets %d" % (len(ux), len(so)))
    for q in ux:
        b = bmesh.new(); b.from_mesh(q.data)
        if any(len(x.link_faces) != 2 for x in b.edges): e.append(q.name + " open")
    im = [i for i in bpy.data.images if i.source == "FILE"]
    if not im or any(not os.path.exists(bpy.path.abspath(i.filepath)) for i in im): e.append("texture link")
    z = sum(p.area < 1e-7 for p in o.data.polygons)
    if z: e.append("%d zero-area faces" % z)
    bad += bool(e); print("%-26s %s" % (m["name"], "; ".join(e) or "OK  %d tris, %d collision, %d sockets, textures found" % (tris, len(ux), len(so))))
print("FAILED" if bad else "ALL OK", bad)
