extends SceneTree
## Writes scenes/day_sand.tscn and scenes/night_town.tscn. Run after build_models.gd:
## godot --headless -s train_look/tools/build_scenes.gd
## After that the scenes are ordinary scenes. Running this again overwrites changes made by hand.
const R := "res://train_look/"
const CAM := Transform3D(Vector3(-0.766962, 0, -0.641693), Vector3(-0.236369, 0.929686, 0.282512), Vector3(0.596573, 0.368352, -0.713034), Vector3(29.783, 20.465, -36.026))
var top: Node3D

func _init() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(R + "scenes"))
	build()
	quit()

## build_town.gd replaces this to write its own scene with the same helpers.
func build() -> void:
	day()
	night()

func own(n: Node, p: Node = null) -> Node:
	(p if p else top).add_child(n)
	n.owner = top
	return n

func group(name: String) -> Node3D:
	var g := Node3D.new(); g.name = name; own(g); return g

func inst(path: String, p: Node, t := Transform3D()) -> Node3D:
	var n: Node3D = (load(path) as PackedScene).instantiate()
	n.transform = t
	return own(n, p)

func shader_mat(file: String, params := {}) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load(R + "shaders/" + file)
	for k in params: m.set_shader_parameter(k, params[k])
	return m

func start(name: String) -> void:
	top = Node3D.new(); top.name = name

func finish(file: String) -> void:
	var ps := PackedScene.new()
	# Meshes made here get their own files, which keeps the scene files small enough to compare in Git.
	for m in top.find_children("*", "MeshInstance3D", true, false):
		if m.mesh is ArrayMesh and m.mesh.resource_path == "":
			var path := R + "meshes/Scene_%s_%s.res" % [file.get_basename(), m.name]
			ResourceSaver.save(m.mesh, path, ResourceSaver.FLAG_COMPRESS)
			m.mesh.take_over_path(path)
	print(file, " ", error_string(ps.pack(top)), " ", error_string(ResourceSaver.save(ps, R + "scenes/" + file)))
	top.free()

func camera(ink: Dictionary) -> void:
	var c := Camera3D.new(); c.name = "ArtCamera"; c.transform = CAM; c.fov = 27.409; c.far = 600; c.near = 0.5; c.current = true
	c.set_script(load(R + "fly_camera.gd"))
	own(c)
	var q := MeshInstance3D.new(); q.name = "InkLines"
	var m := QuadMesh.new(); m.size = Vector2(2, 2); q.mesh = m
	var mat := shader_mat("nt_ink.gdshader", ink); mat.render_priority = -100
	q.material_override = mat; q.extra_cull_margin = 16384; q.position.z = -1; q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	own(q, c)

func train(look: Dictionary, aura: float) -> void:
	var g := Node3D.new(); g.name = "Train"; g.set_script(load(R + "nt_look.gd"))
	for k in look: g.set(k, look[k])
	g.set("aura_strength", aura)
	own(g)
	var t := inst(R + "train/Godot/night_train.tscn", g)
	t.name = "NightTrain"
	# The live fire in the engine's pit. aura() hands it the spirit light.
	var fire := Node3D.new(); fire.name = "Furnace"; fire.set_script(load(R + "nt_furnace_fire.gd")); fire.position = Vector3(0, 2.8, 0.3)
	own(fire, g)
	fire.set("painters", [g] as Array[Node3D]); fire.set("has_test_key", true)
	var tr := Node3D.new(); tr.name = "Track"; tr.set_script(load(R + "nt_look.gd")); own(tr)
	tr.set("tint", Color(0.80, 0.78, 0.80))
	for i in range(-5, 8): inst(R + "train/Godot/SM_Track_Straight.glb", tr, Transform3D(Basis(), Vector3(0, 0, i * 16.8)))

func effect(file: String, p: Node, at: Vector3, s := 1.0, lean := 0.0) -> void:
	var e: Node3D = ClassDB.instantiate("EffekseerEmitter3D")
	e.set("effect", load(R + "effects/" + file)); e.set("autoplay", true); e.name = file.get_basename()
	e.position = at; e.rotation.x = lean; e.scale = Vector3.ONE * s
	own(e, p)

func smoke(time: String) -> void:
	var g := group("Effects")
	g.set_script(load(R + "clear_view.gd"))
	effect("FX_Smoke%s.efkefc" % time, g, Vector3(0, 9.9, -7.3), 1.0)
	effect("FX_Smoke%s.efkefc" % time, g, Vector3(-0.3, 9.87, 16.25), 0.75)
	effect("FX_Steam%s.efkefc" % time, g, Vector3(-0.65, 7.52, 13.7), 1.2)
	effect("FX_Steam%s.efkefc" % time, g, Vector3(-0.3, 7.92, 18.85), 1.2)
	effect("FX_Steam%s.efkefc" % time, g, Vector3(-1.62, 7.5, -6.5), 1.35, 0.9)  # Leans back, so it shows beside the chimney.

func dust() -> void:
	var g: Node = top.get_node("Effects")
	for i in 5: effect("FX_Dust.efkefc", g, Vector3(0, 0, 16.8 * i))

func sun(c: Color, energy: float, dir: Vector3) -> void:
	var l := DirectionalLight3D.new(); l.name = "MainLight"
	l.light_color = c; l.light_energy = energy; l.shadow_enabled = true
	l.directional_shadow_max_distance = 160; l.shadow_blur = 0.6; l.shadow_bias = 0.06; l.shadow_normal_bias = 1.2
	l.transform = Transform3D(Basis.looking_at(dir), Vector3(0, 30, 0))
	own(l)

func environment(f: Callable) -> void:
	var w := WorldEnvironment.new(); var e := Environment.new()
	e.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ssao_enabled = true; e.ssao_radius = 1.6; e.ssao_intensity = 2.2; e.ssao_light_affect = 0.25
	e.glow_enabled = true; e.glow_hdr_threshold = 1.0; e.glow_blend_mode = Environment.GLOW_BLEND_MODE_SCREEN
	f.call(e)
	w.environment = e; w.name = "Look"; own(w)

## Metres the ground rises above GY at this place. build_town.gd replaces this with its hills.
func height(_x: float, _z: float) -> float: return 0.0

## Places of the ground mesh's corners along one axis: 5.5 m apart, or 1 m apart inside a hilly stretch.
func corners(half: float, from: float, to: float) -> PackedFloat32Array:
	var o := PackedFloat32Array()
	if from >= to:
		for i in 121: o.append(-half + i * half / 60.0)
		return o
	var left := ceili((from + half) / 9.0); var right := ceili((half - to) / 9.0)
	for i in left: o.append(lerpf(-half, from, float(i) / left))
	for i in int(to - from): o.append(from + i)
	for i in right + 1: o.append(lerpf(to, half, float(i) / right))
	return o

func ground_mesh(half: float, edge: bool, hilly := Rect2()) -> Mesh:
	# At night the ground falls away behind the town, so the sky shows from this high camera as it does in the picture.
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var xs := corners(half, hilly.position.x, hilly.end.x); var zs := corners(half, hilly.position.y, hilly.end.y)
	for x in xs:
		for z in zs:
			var y := height(x, z)
			if edge:
				var d := EDGE_N.dot(Vector2(x, z)) - edge_d
				if d > 0.0: y += -d * 0.35 - d * d * 0.02
			st.add_vertex(Vector3(x, y + GY, z))
	var n := zs.size()
	for i in xs.size() - 1:
		for j in n - 1:
			var a := i * n + j
			for k in [a, a + n, a + 1, a + 1, a + n, a + n + 1]: st.add_index(k)
	st.generate_normals()
	return st.commit()

# Skyline: a straight line on the ground, given by its direction and distance from the middle of the train.
## Height of the ground. The track sits on it, with the rail tops at 0.
const GY := -0.26
const EDGE_N := Vector2(-0.80, 0.60)
var edge_d := 46.0

## One solid shape under Walking.
func solid(name: String, s: Shape3D, t := Transform3D()) -> StaticBody3D:
	var b := StaticBody3D.new(); b.name = name; b.transform = t
	own(b, top.get_node("Walking"))
	if b.name != name: b.name = "%s%d" % [name, b.get_index()]
	var c := CollisionShape3D.new(); c.name = "Shape"; c.shape = s; own(c, b)
	return b

func block(size: Vector3) -> BoxShape3D:
	var s := BoxShape3D.new(); s.size = size; return s

## A long low mound between two points, with edges a hero can walk up. half and high are its half width and height in metres.
func mound(name: String, a: Vector2, b: Vector2, half: float, high: float) -> void:
	var side := (b - a).normalized().orthogonal(); var pts := PackedVector3Array()
	for e in [a, b]:
		for s in [-1.0, 1.0]:
			for q in [[half, high], [half + high * 1.25, 0.0]]:
				var v: Vector2 = e + side * s * q[0]; pts.append(Vector3(v.x, GY + q[1], v.y))
	var c := ConvexPolygonShape3D.new(); c.points = pts
	solid(name, c)

## Everything a walking hero needs that isn't part of a model: the floor, the main track's bed, invisible borders and the place where G starts.
## borders holds [x, z, distance]: heroes stay where the direction (x, z) times their place is less than the distance.
func walking(start_at: Vector3, borders: Array) -> void:
	if not top.has_node("Walking"): group("Walking")
	floor_shape()
	for b in borders:
		var s := WorldBoundaryShape3D.new(); s.plane = Plane(-Vector3(b[0], 0, b[1]).normalized(), -float(b[2]))
		solid("Border", s)
	# A little under the rail heads, so feet don't float between the sleepers.
	mound("TrackBed", Vector2(0, -170), Vector2(0, 270), 5.4, 0.18)
	var m := Marker3D.new(); m.name = "HeroStart"; m.position = start_at; own(m)

func floor_shape() -> void:
	var floor := WorldBoundaryShape3D.new(); floor.plane = Plane(Vector3.UP, GY)
	solid("Floor", floor)

func ground(params: Dictionary, half: float, edge := false, hilly := Rect2()) -> void:
	var g := MeshInstance3D.new(); g.name = "Ground"; g.mesh = ground_mesh(half, edge, hilly)
	g.material_override = shader_mat("nt_ground.gdshader", params); g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	own(g)

func day() -> void:
	start("DaySand")
	RenderingServer.global_shader_parameter_set("nt_band_soft", 1.0)
	environment(func(e: Environment):
		e.background_mode = Environment.BG_COLOR; e.background_color = Color("d2a970")
		e.ambient_light_color = Color("a99a9c"); e.ambient_light_energy = 0.62
		e.fog_enabled = true; e.fog_mode = Environment.FOG_MODE_DEPTH; e.fog_light_color = Color("cfa66d"); e.fog_depth_begin = 60; e.fog_depth_end = 200; e.fog_density = 0.75; e.fog_sky_affect = 0.0
		e.glow_intensity = 0.55; e.glow_strength = 0.9)
	sun(Color("fff7ee"), 1.12, Vector3(-0.60, -0.86, -0.44))
	ground({"base": Color("c3a27a"), "light_stroke": Color("d0af84"), "dark_stroke": Color("a57f56")}, 220.0)
	train({"emission_energy": 1.4, "glass_glow": 2.0, "contrast": 1.12, "weather": 0.9, "glint": 0.5, "shine": 1.35, "shine_color": Color(1.0, 0.88, 0.66)}, 0.0)
	smoke("Day")
	dust()
	walking(Vector3(3.5, 4.45, 5.0), [[1, 0, 60], [-1, 0, 60], [0, 1, 110], [0, -1, 60]])
	camera({})
	finish("day_sand.tscn")

func put(p: Node, n: String, x: float, z: float, yaw := 0.0, s := 1.0, y := GY) -> void:
	inst(R + "models/" + n + ".tscn", p, Transform3D(Basis(Vector3.UP, deg_to_rad(yaw)).scaled(Vector3.ONE * s), Vector3(x, y, z)))

func lamp(p: Node, x: float, y: float, z: float, r: float, e: float, c := "ffa548") -> void:
	var l := OmniLight3D.new(); l.position = Vector3(x, y, z); l.omni_range = r; l.light_energy = e; l.light_color = Color(c); l.omni_attenuation = 1.2; l.name = "Lamp"; own(l, p)
	l.name = "Lamp%d" % l.get_index()

func night() -> void:
	start("NightTown")
	environment(func(e: Environment):
		var sky := Sky.new(); sky.sky_material = shader_mat("nt_night_sky.gdshader"); sky.radiance_size = Sky.RADIANCE_SIZE_32
		e.background_mode = Environment.BG_SKY; e.sky = sky
		e.ambient_light_color = Color("868a9c"); e.ambient_light_energy = 0.60
		e.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
		e.fog_enabled = true; e.fog_mode = Environment.FOG_MODE_DEPTH; e.fog_light_color = Color("2a3a55"); e.fog_depth_begin = 48; e.fog_depth_end = 130; e.fog_density = 0.7; e.fog_sky_affect = 0.0
		e.glow_intensity = 0.8; e.glow_strength = 1.0)
	sun(Color("e4e2e6"), 0.80, Vector3(-0.60, -0.86, -0.44))
	ground({"base": Color("6d5f50"), "light_stroke": Color("7f6f5c"), "dark_stroke": Color("54493f"), "speck": Color("2c2622"), "grass": 1.0}, 110.0, true)
	train({"emission_energy": 1.9, "glass_glow": 3.0, "contrast": 1.12, "weather": 0.9, "glint": 0.4, "shine": 1.15, "shine_color": Color(1.0, 0.80, 0.52)}, 1.0)
	# The skyline is close here, so the border follows it.
	walking(Vector3(-10.0, GY + 0.05, 2.0), [[EDGE_N.x, EDGE_N.y, edge_d - 2.0], [1, 0, 34], [0, -1, 40], [0, 1, 80], [-1, 0, 60]])
	var t := group("Town")
	town(t)
	shrine_bed()
	aura()
	smoke("Night")
	camera({"ink_color": Color(0.035, 0.03, 0.045), "fade_start": 90.0, "fade_end": 260.0})
	finish("night_town.tscn")

var _wisp_mat: ShaderMaterial
## One material for all five cars, so a script can change it in one place.
func wisp_material() -> ShaderMaterial:
	if _wisp_mat == null: _wisp_mat = shader_mat("nt_wisp.gdshader")
	return _wisp_mat

## Ghostly ribbons and motes along the bottom edge of one car. The shader bends and fades them.
## VERTEX is where a ribbon starts, NORMAL points away from the hull, UV is along and across it,
## COLOR.r is a random number, COLOR.g its size and COLOR.b is 1 for a mote.
func wisps(car: int) -> Mesh:
	var r := RandomNumberGenerator.new(); r.seed = 70 + car
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var roots := []
	for side in [-1.0, 1.0]:
		for i in 20: roots.append([Vector3(side * r.randf_range(6.7, 7.5), 0.0, -8.2 + 16.4 * (i + r.randf()) / 20.0), Vector3(side, 0, 0), 0.0])
		for i in 16: roots.append([Vector3(side * r.randf_range(7.0, 8.8), 0.0, r.randf_range(-8.2, 8.2)), Vector3(side, 0, 0), 1.0])
		if car == 0:
			# The pointed front of the engine.
			for i in 9:
				var t := (i + r.randf()) / 9.0
				roots.append([Vector3(side * lerpf(0.5, 6.0, t), 0.0, lerpf(-16.4, -8.4, t)), Vector3(side * 0.82, 0, -0.57), 0.0])
	var n := 0
	for q in roots:
		var steps := 1 if q[2] > 0.5 else 18
		st.set_normal(q[1]); st.set_color(Color(r.randf(), r.randf(), q[2]))
		for i in steps + 1:
			for v in 2: st.set_uv(Vector2(float(i) / steps, v)); st.add_vertex(q[0])
		for i in steps:
			var a := n + i * 2
			for k in [a, a + 1, a + 2, a + 2, a + 1, a + 3]: st.add_index(k)
		n += (steps + 1) * 2
	return st.commit()

func aura() -> void:
	var g := group("SpiritAura")
	for i in 5:
		var w := MeshInstance3D.new(); w.mesh = wisps(i); w.position.z = 16.8 * i; w.name = "Wisps%d" % i
		w.material_override = wisp_material(); w.extra_cull_margin = 6.0; w.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		own(w, g)
	for i in 5:
		for s in [-1, 1]:
			var z := -8.0 + i * 11.0
			lamp(g, s * 7.2, 0.5, z, 3.2, 0.55, "2a90ff")
	lamp(g, 0, 0.5, -12.5, 5.0, 0.6, "2a90ff")
	# It only shows during a perfect burn.
	top.get_node("Train/Furnace").set("spirit_light", g)

func town(t: Node) -> void:
	# Places were measured from the picture by casting each building's base back onto the ground.
	put(t, "House_BoilerHearth", 15.9, 6.0, 128, 0.62); lamp(t, 13.2, 1.6, 4.6, 8, 1.6)
	put(t, "House_StationTower", -17.4, 1.2, 128, 0.70); lamp(t, -13.6, 2.4, -1.0, 9, 1.4)
	put(t, "House_CarriageTenement", -19.0, 18.0, 112, 0.78); lamp(t, -14.5, 3.0, 17.0, 10, 1.6)
	put(t, "House_TallGable", -15.6, 24.6, 112, 0.66); lamp(t, -12.2, 2.4, 24.0, 9, 1.4)
	put(t, "House_Workshop", -33.0, 20.0, 120, 0.6)
	put(t, "Ruin_WheelArch", -25.4, -1.6, 86, 1.0)
	lamp(t, -23.4, 2.0, -1.6, 9, 2.2, "38c8ff")
	put(t, "Ruin_FlameAltar", -12.8, -8.8, 150, 0.72); lamp(t, -11.2, 1.4, -10.6, 7, 2.4, "ff7a2a")
	put(t, "Ruin_TicketStone", -10.8, -6.2, 140, 0.8)
	put(t, "Tree_SpikeWillow", -11.8, -15.0, 40, 0.95); lamp(t, -9.4, 3.2, -16.4, 7, 0.8, "ff8a3a")
	put(t, "Tree_SpikeWillow", 15.4, -8.4, 200, 0.80); lamp(t, 17.0, 3.6, -9.6, 7, 0.8, "ff8a3a")
	put(t, "Tree_SpikeWillow", -15.6, 33.6, 90, 0.9); lamp(t, -13.6, 3.4, 32.6, 8, 1.2)
	put(t, "Tree_SpikeWillow", -36.0, -2.4, 10, 0.9); lamp(t, -33.6, 3.4, -4.0, 8, 1.2)
	put(t, "Town_StreetLamp", 11.9, 4.0, 160, 0.72); lamp(t, 12.2, 2.7, 3.4, 9, 2.6)
	put(t, "Prop_CrateStack", 18.2, 2.4, 60, 0.62)
	put(t, "Prop_CrateStack", 11.0, 6.2, 120, 0.6)
	for a in [[17.0, -4.0, 1.25, 0], [18.2, -3.0, 1.0, 80], [13.4, -11.8, 1.5, 30], [11.2, 8.6, 1.3, 10], [-7.9, -17.0, 1.3, 0], [15.6, 12.6, 1.2, 40]]:
		put(t, "Plant_EmberBush", a[0], a[1], a[3], a[2])
	for a in [[11.6, -13.8, 1.2, 0], [12.6, 14.0, 1.3, 50], [20.6, 7.0, 1.4, 90], [-10.0, 9.0, 1.2, 10], [-9.6, 14.0, 1.0, 200], [20.0, -2.6, 1.1, 10]]:
		put(t, "Plant_Bush", a[0], a[1], a[3], a[2])
	for a in [[13.2, 1.6, 75], [9.0, 3.6, 78], [17.4, 0.8, 76], [15.4, -1.6, 76]]: put(t, "Town_Fence", a[0], a[1], a[2] - 60, 0.62)
	for a in [[-9.8, 2.6, 0.9], [-21.0, -5.0, 1.3], [-28.0, 4.4, 1.4], [12.9, -2.2, 0.6]]: put(t, "Rock_Cluster", a[0], a[1], a[2] * 200, a[2])
	planks(t, Vector2(12.6, 2.2), Vector2(7.6, 3.4), 1.9)
	planks(t, Vector2(19.6, 0.4), Vector2(15.0, -0.4), 1.9)
	planks(t, Vector2(-9.2, -8.4), Vector2(-12.0, -11.2), 1.8)
	wall(t, [Vector2(18.9, -1.2), Vector2(18.5, -4.6), Vector2(17.9, -8.6), Vector2(17.4, -11.4)])
	wall(t, [Vector2(22.4, 3.0), Vector2(19.4, 6.6), Vector2(17.6, 10.2), Vector2(18.0, 15.0)])
	wall(t, [Vector2(-7.6, -14.4), Vector2(-8.4, -18.0), Vector2(-9.4, -22.0)])
	# The second line, through the wheel arch.
	var tr := Node3D.new(); tr.name = "ShrineLine"; tr.set_script(load(R + "nt_look.gd")); own(tr, t)
	var half := single_track()
	for i in 7:
		var m := MeshInstance3D.new(); m.mesh = half; m.name = "Line%d" % i
		m.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(90 - 4)), Vector3(-10.6 - i * 5.6, 0, -2.6 + i * 0.39)); own(m, tr)
	grass(t)
	hills(t)

func box(st: SurfaceTool, c: Vector3, b: Basis, s: Vector3, shade: float, along := 0) -> void:
	var h := s * 0.5
	st.set_color(Color(shade, 1, 1))
	for f in [[0, 1, 2, 1], [0, 1, 2, -1], [1, 2, 0, 1], [1, 2, 0, -1], [2, 0, 1, 1], [2, 0, 1, -1]]:
		var n := Vector3.ZERO; n[f[2]] = f[3]
		st.set_normal(b * n)
		var v := []
		for q in [[-1, -1], [1, -1], [1, 1], [-1, 1]]:
			var p := Vector3.ZERO; p[f[0]] = q[0] * h[f[0]]; p[f[1]] = q[1] * h[f[1]]; p[f[2]] = f[3] * h[f[2]]
			v.append(p)
		var order := [0, 2, 1, 0, 3, 2] if f[3] > 0 else [0, 1, 2, 0, 2, 3]
		for o in order:
			var p: Vector3 = v[o]
			var a := along; var o2 := (a + 1) % 3 if f[2] != (a + 1) % 3 else (a + 2) % 3
			st.set_uv(Vector2(p[a], p[o2]) + Vector2(shade * 7.0, shade * 3.0))
			st.add_vertex(c + b * p)

func plain(st: SurfaceTool, name: String, p: Node, cols: Array, stroke: Vector2) -> void:
	var m := MeshInstance3D.new(); m.mesh = st.commit(); m.name = name
	m.material_override = shader_mat("nt_plain.gdshader", {"dark": Color(cols[0]), "mid": Color(cols[1]), "pale": Color(cols[2]), "stroke": stroke})
	own(m, p); m.name = "%s%d" % [name, m.get_index()]

const WOOD := ["2b1f1b", "5a4335", "7d6049"]
const STONE := ["3c3d45", "5f616b", "82838a"]
func planks(p: Node, a: Vector2, b: Vector2, w: float) -> void:
	var r := RandomNumberGenerator.new(); r.seed = 5
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var d := (b - a).normalized(); var n := int(a.distance_to(b) / 0.36); var ang := -atan2(d.y, d.x)
	for i in n:
		var c := a + d * (i + 0.5) * 0.36
		box(st, Vector3(c.x, GY + 0.08 + r.randf() * 0.05, c.y), Basis(Vector3.UP, ang + r.randf_range(-0.05, 0.05)) * Basis(Vector3.RIGHT, r.randf_range(-0.02, 0.02)), Vector3(0.31, 0.12, w * r.randf_range(0.88, 1.08)), r.randf(), 2)
	plain(st, "Planks", p, WOOD, Vector2(0.8, 14))

func wall(p: Node, pts: Array) -> void:
	var r := RandomNumberGenerator.new(); r.seed = int(pts[0].x * 100)
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for k in pts.size() - 1:
		var a: Vector2 = pts[k]; var b: Vector2 = pts[k + 1]; var d := (b - a).normalized(); var len := a.distance_to(b); var ang := -atan2(d.y, d.x)
		for row in 3:
			var x := -r.randf() * 0.4
			while x < len:
				var w := r.randf_range(0.45, 0.85)
				if not (row == 2 and r.randf() < 0.12):
					var c := a + d * (x + w * 0.5)
					box(st, Vector3(c.x, GY + height(c.x, c.y) + 0.14 + row * 0.30 + r.randf_range(-0.02, 0.02), c.y), Basis(Vector3.UP, ang + r.randf_range(-0.06, 0.06)), Vector3(w * 0.97, 0.30, r.randf_range(0.48, 0.62)), r.randf(), 0)
				x += w
		solid("WallBlock", block(Vector3(len, 1.9, 0.55)), Transform3D(Basis(Vector3.UP, ang), Vector3((a.x + b.x) * 0.5, GY + height((a.x + b.x) * 0.5, (a.y + b.y) * 0.5), (a.y + b.y) * 0.5)))
	plain(st, "Wall", p, STONE, Vector2(1.6, 3.5))

## Lets heroes walk over the old line that leads to the wheel arch.
func shrine_bed() -> void: mound("ShrineBed", Vector2(-7.9, -2.8), Vector2(-46.9, -0.1), 1.25, 0.18)

func single_track() -> Mesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var r := RandomNumberGenerator.new(); r.seed = 9
	for i in 8: box(st, Vector3(0, GY + 0.06, -2.45 + i * 0.7), Basis(Vector3.UP, r.randf_range(-0.03, 0.03)), Vector3(2.5, 0.16, 0.36), r.randf(), 0)
	var m := st.commit()
	m.surface_set_material(0, shader_mat("nt_plain.gdshader", {"dark": Color(WOOD[0]), "mid": Color(WOOD[1]), "pale": Color(WOOD[2])}))
	st = SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for s in [-0.75, 0.75]:
		box(st, Vector3(s, GY + 0.17, 0), Basis(), Vector3(0.20, 0.06, 5.62), 0.4, 2); box(st, Vector3(s, GY + 0.25, 0), Basis(), Vector3(0.10, 0.14, 5.62), 0.6, 2)
	st.commit(m)
	m.surface_set_material(1, shader_mat("nt_plain.gdshader", {"dark": Color("4b525e"), "mid": Color("7f8a98"), "pale": Color("a9b6c4"), "stroke": Vector2(0.4, 10)}))
	return m

func grass(p: Node) -> void:
	var m := MultiMeshInstance3D.new(); m.name = "GrassTufts"; m.set_script(load(R + "grass_scatter.gd"))
	m.material_override = shader_mat("nt_grass.gdshader"); m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	own(m, p)

func hills(p: Node) -> void:
	var dir := Vector2(-EDGE_N.y, EDGE_N.x)
	for layer in 3:
		var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var dist: float = edge_d + 4.0 + layer * 16.0
		var base := EDGE_N * dist
		var drop := -4.0 - layer * 4.0
		for i in 80:
			var q := []
			for k in 2:
				var u := (i + k - 40) * 3.0
				var h := 2.2 + layer * 3.0 + sin(u * 0.045 + layer * 2.1) * (1.6 + layer) + sin(u * 0.11 + layer) * 0.7
				q.append([Vector3(base.x + dir.x * u, drop - 12, base.y + dir.y * u), Vector3(base.x + dir.x * u, drop + h, base.y + dir.y * u)])
			for v in [q[0][0], q[0][1], q[1][1], q[0][0], q[1][1], q[1][0]]: st.set_normal(Vector3.UP); st.add_vertex(v)
		var m := MeshInstance3D.new(); m.mesh = st.commit(); m.name = "Hills%d" % layer
		var mat := StandardMaterial3D.new(); mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; mat.cull_mode = BaseMaterial3D.CULL_DISABLED; mat.disable_fog = true
		mat.albedo_color = Color("1c2838").lerp(Color("2a3e58"), layer * 0.5); m.material_override = mat; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		own(m, p)
