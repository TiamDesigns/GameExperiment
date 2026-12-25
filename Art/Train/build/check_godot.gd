extends SceneTree
# Loads every part, compares it with the manifest, then drops rays along the deck of the assembled train.
# Put Godot/ and Textures/ in res://Train/ and asset-manifest.json in res://, import, then: godot --headless --path . -s check_godot.gd
func find(n: Node, t: String, a: Array) -> Array:
	if n.is_class(t): a.append(n)
	for c in n.get_children(): find(c, t, a)
	return a
func _initialize():
	var bad := 0
	for m in JSON.parse_string(FileAccess.get_file_as_string("res://asset-manifest.json")).objects:
		var s: Node = load("res://Train/Godot/%s.glb" % m.name).instantiate()
		var e := []
		var vis := find(s, "MeshInstance3D", [])
		if vis.size() != 1: e.append("meshes %d" % vis.size())
		var mi: MeshInstance3D = vis[0]
		var tris := 0
		for i in mi.mesh.get_surface_count(): tris += mi.mesh.surface_get_arrays(i)[Mesh.ARRAY_INDEX].size() / 3
		if tris != int(m.tris): e.append("tris %d" % tris)
		var z: Vector3 = mi.get_aabb().size
		var want := Vector3(m.size_m[1], m.size_m[2], m.size_m[0])
		if (z - want).abs().max_axis_index() >= 0 and (z - want).length() > 0.03: e.append("size %s" % z)
		var col := find(s, "CollisionShape3D", [])
		if col.size() != int(m.collision): e.append("collision %d" % col.size())
		for c in col:
			if not c.shape is ConvexPolygonShape3D: e.append("shape")
		var so := 0
		for n in find(s, "Node3D", []): if n.name.begins_with("Socket_"): so += 1
		if so != m.sockets.size(): e.append("sockets %d" % so)
		var mat = mi.mesh.surface_get_material(0)
		if mat == null or mat.albedo_texture == null: e.append("texture")
		else: e.append_array([])
		print("%-26s %s" % [m.name, "OK %d tris, %d collision, %d sockets, %d px" % [tris, col.size(), so, mat.albedo_texture.get_width() if mat and mat.albedo_texture else 0] if e.is_empty() else "BAD " + ", ".join(e)])
		if not e.is_empty(): bad += 1
		s.free()
	var w: Node3D = load("res://Train/Godot/train_on_track.tscn").instantiate()
	root.add_child(w)
	for i in 4: await physics_frame
	var sp := w.get_world_3d().direct_space_state
	var miss := 0; var hi := -9.0; var lo := 99.0; var n := 0
	for k in 760:                      # along the open lane, from beside the fuel hole to the last car
		var zz := -1.0 + k * 0.1
		var x := 2.9 if zz < 28.0 else 0.0
		if zz > 6.8 and zz < 10.0 : x = 0.0
		if zz > 23.2 : x = 0.0
		if zz > 73.0: break
		var h := sp.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x, 8, zz), Vector3(x, 0, zz)))
		n += 1
		if h.is_empty(): miss += 1; print("hole at z %.1f" % zz)
		else: hi = max(hi, h.position.y); lo = min(lo, h.position.y)
	print("deck ray: %d points, %d misses, floor %.2f to %.2f m" % [n, miss, lo, hi])
	print("ALL OK" if bad == 0 and miss == 0 else "FAILED %d" % bad)
	quit()
