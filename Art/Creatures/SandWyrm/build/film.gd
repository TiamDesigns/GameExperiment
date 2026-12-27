extends SceneTree
# film.gd -- <view> <every>: steps the idle loop and saves frames; also prints the numbers Godot itself sees.
func find(n, c):
	if n.is_class(c): return n
	for k in n.get_children():
		var r = find(k, c)
		if r: return r
	return null
func _initialize():
	var arg = OS.get_cmdline_user_args(); var view = arg[0]; var every = int(arg[1])
	var s = load("res://SK_SandWyrm.glb").instantiate(); root.add_child(s)
	var sk = find(s, "Skeleton3D"); var ap = find(s, "AnimationPlayer")
	var nm = ap.get_animation_list()[0]; var an = ap.get_animation(nm)
	if view == "hero": print("animations ", ap.get_animation_list(), " length ", an.length, " loop ", an.loop_mode, " tracks ", an.get_track_count(), " bones ", sk.get_bone_count())
	var e = WorldEnvironment.new(); e.environment = Environment.new(); e.environment.background_mode = Environment.BG_COLOR; e.environment.background_color = Color(.85, .82, .76)
	e.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.environment.ambient_light_color = Color.WHITE; e.environment.ambient_light_energy = .3; root.add_child(e)
	var l = DirectionalLight3D.new(); l.rotation_degrees = Vector3(-50, 35, 0); l.shadow_enabled = true; l.light_energy = .38; root.add_child(l)
	var g = MeshInstance3D.new(); g.mesh = PlaneMesh.new(); g.mesh.size = Vector2(80, 80); var mt = StandardMaterial3D.new(); mt.albedo_color = Color(.72, .62, .47); g.mesh.material = mt; root.add_child(g)
	var c = Camera3D.new(); root.add_child(c); c.make_current(); root.msaa_3d = Viewport.MSAA_4X
	if view == "hero": c.fov = 25; c.look_at_from_position(Vector3(5.6, 2.6, 5.6), Vector3(-.08, 1.08, -.45))
	elif view == "head": c.fov = 19; c.look_at_from_position(Vector3(2.9, 2.3, 4.6), Vector3(.05, 1.85, 1.45))
	else:
		c.fov = 60; g.mesh.size = Vector2(300, 300); c.look_at_from_position(Vector3(8, 19.1, 13.9), Vector3(0, .8, 0))
	ap.play(nm); ap.pause()
	var hands = {}; var drift = 0.0
	for f in range(0, 240):
		if f % every: continue
		ap.seek(f / 30.0, true)
		await process_frame
		await process_frame
		for b in sk.get_bone_count():
			var n = sk.get_bone_name(b)
			if n.begins_with("hand") or n.begins_with("foot"):
				var p = sk.get_bone_global_pose(b).origin
				if not hands.has(n): hands[n] = p
				drift = max(drift, p.distance_to(hands[n]))
		root.get_texture().get_image().save_jpg("/tmp/film/%s_%03d.jpg" % [view, f / every], .93)
	if view == "hero": print("feet drift mm ", drift * 1000, " ", hands.keys())
	quit()
