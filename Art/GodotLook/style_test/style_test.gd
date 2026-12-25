extends Node3D
## Shows the real train in seven looks, from the same cameras and with the same shapes, so only the style changes.
## 0 is the look on main now. Keys 0 to 6 pick a style, G switches between the picture's camera and the game's camera,
## F hides or shows the poster frame, and the arrow keys walk the stand-in hero in the game view.

const HERE := "res://style_test/"
const LOOK := "res://train_look/"
const PARTS := LOOK + "train/Godot/"
## The picture's camera. It copies the view on the style sheet.
const PICTURE := Transform3D(Vector3(-0.766962, 0, -0.641693), Vector3(-0.236369, 0.929686, 0.282512), Vector3(0.596573, 0.368352, -0.713034), Vector3(29.783, 20.465, -36.026))
const DECK_M := 4.42
const GROUND_Y := -0.26
## Main chimney and boiler chimney: where the smoke starts, how big it is and how many puffs it has.
const CHIMNEYS := [[Vector3(0, 9.9, -7.3), 1.0, 26], [Vector3(-0.3, 9.87, 16.25), 0.62, 22]]

@export_range(0, 6) var style := 1
@export var game_camera := false

var _stage: Node3D
var _camera: Camera3D
var _hero: MeshInstance3D
var _puffs: Array[MultiMeshInstance3D] = []
var _clock := 0.0
var _frame_on := true

static func hex(list: Array) -> Array:
	return list.map(func(h: String) -> Color: return Color(h))

## One entry for each style. "low" uses the low-poly parts. "ink" goes to st_outline.gdshader, and no entry means no lines.
## A line is only drawn where one thing is at least step_metres in front of another, so a big step gives silhouettes only.
static func looks() -> Array:
	return [
		{"name": "Now"},
		{
			"name": "Anime / Ghibli painterly", "shader": "st_anime",
			"train": {"detail": 0.35, "blur": 2.5, "hide_rivets": true, "bronze": Color("c49448"), "steel": Color("6a7080"), "saturation": 1.15, "emission_energy": 1.5, "glass_glow": 3.4},
			"smoke": Color("f6efe0"), "track": [Color("7d5a45"), Color("8b94a3")],
			"ground": {"ground_path": Color("8a7a63"), "ground_far": Color("4f8258"), "ground_mark": Color("3a6a50"), "path_half_m": 9.5, "mist": 0.75, "mist_color": Color("7fa8b0")},
			"sun": [Color("fff1dc"), 1.05], "ambient": [Color("7f96c4"), 0.34], "fog": [Color("3f7690"), 55.0, 100.0],
			"sky": {"top": Color("173f78"), "low": Color("3f7690"), "stars": 0.7, "cloud": 0.7, "cloud_color": Color("6d9ab0")},
			"wisp": {"core": Color("eafcff"), "edge": Color("7cc4e8"), "hard": 0.25, "alpha": 0.8},
			"ink": {"ink_color": Color("2a2230"), "outline_px": 3.6, "crease_px": 0.0, "step_metres": 0.35},
			"screen": {"mode": 1, "dab_px": 2.6, "grain": 0.025, "paper": Color("fffaf0")}, "motes": Color("ffd76a"),
		},
		{
			"name": "16-bit retro pixel art", "shader": "st_pixel",
			"train": {"detail": 0.30, "blur": 3.0, "hide_rivets": true, "bronze": Color("d08c30"), "steel": Color("70748a"), "saturation": 1.15, "emission_energy": 1.6, "glass_glow": 3.2},
			"smoke": Color("d2d0d8"), "track": [Color("7a5040"), Color("9098b0")],
			"ground": {"ground_path": Color("5c4e54"), "ground_far": Color("30524c"), "ground_mark": Color("24403f"), "path_half_m": 9.5, "mist": 0.45, "mist_color": Color("4a6880")},
			"sun": [Color("fff0e0"), 1.0], "ambient": [Color("5c6496"), 0.32], "fog": [Color("22304e"), 55.0, 100.0],
			"sky": {"top": Color("12143a"), "low": Color("22304e"), "stars": 1.0},
			"wisp": {"core": Color("d0f8ff"), "edge": Color("2c9cf0"), "hard": 1.0, "alpha": 1.0},
			"ink": {"ink_color": Color("14121e"), "outline_px": 4.2, "crease_px": 0.0, "step_metres": 0.35},
			"screen": {"mode": 2, "pixel_rows": 288.0, "dither": 0.45, "palette": [
				"0c0a16", "14143a", "1c2448", "22304e", "2c4460", "24403f", "30524c", "46705a", "6a8c5c", "2a2630", "3a3844", "4e4e5e", "666a7e", "848a9c",
				"a8aab8", "ccccd6", "f2f0ea", "3a2a2c", "5c4e54", "54382e", "7a5040", "a0704c", "5e3a1c", "8c5a20", "b87a28", "dca040", "f8d478", "b03020",
				"e85c20", "ff9a30", "ffe08a", "1c5cb0", "2c9cf0", "7cd4ff", "d0f8ff", "6c5a94"]},
		},
		{
			"name": "Dark gothic / ink and wash", "shader": "st_ink",
			"train": {"detail": 0.55, "blur": 1.0, "hide_rivets": false, "bronze": Color("c4ac84"), "steel": Color("7c7c80"), "other_tint": Color("d8d0c4"), "saturation": 0.30, "emission_energy": 1.6, "glass_glow": 3.0, "hatch": 0.85, "hatch_px": 6.0},
			"smoke": Color("cfc8ba"), "track": [Color("4a4642"), Color("8a8a8a")],
			"ground": {"ground_path": Color("6e6a64"), "ground_far": Color("4a4844"), "ground_mark": Color("34322f"), "path_half_m": 11.0, "hatch": 0.7, "hatch_px": 7.0, "mist": 0.5, "mist_color": Color("8a8c90")},
			"sun": [Color("fffaf2"), 1.5], "ambient": [Color("8a8a90"), 0.07], "fog": [Color("1c1e23"), 42.0, 92.0],
			"sky": {"top": Color("08080a"), "low": Color("1c1e23"), "hatch": 1.0},
			"wisp": {"core": Color("d4ecf6"), "edge": Color("86b4cc"), "hard": 0.85, "alpha": 0.95, "pen": 0.8},
			"ink": {"ink_color": Color("060507"), "outline_px": 3.0, "crease_px": 1.7, "step_metres": 0.05},
			"screen": {"mode": 3, "grain": 0.10, "paper": Color("fffaf0")},
		},
		{
			"name": "Vintage art deco poster", "shader": "st_deco",
			"train": {"detail": 0.0, "hide_rivets": true, "bronze": Color("d6a044"), "steel": Color("5e6c7c"), "saturation": 1.0, "emission_energy": 1.3, "glass_glow": 3.0},
			"smoke": Color("ece0c2"), "track": [Color("8a5a3a"), Color("a8a89c")],
			"ground": {"ground_path": Color("2f4a54"), "ground_far": Color("25404c"), "ground_mark": Color("1b303c"), "path_half_m": 8.0, "ground_rough": 0.0},
			"sun": [Color("fff2d8"), 1.05], "ambient": [Color("5a7a88"), 0.16], "fog": [Color("1c3a48"), 55.0, 100.0],
			"sky": {"top": Color("0c1c2a"), "low": Color("1c3a48"), "rays": 0.8},
			"wisp": {"core": Color("c4e8dc"), "edge": Color("6cacae"), "hard": 1.0, "alpha": 1.0},
			"ink": {"ink_color": Color("0c141c"), "outline_px": 3.0, "crease_px": 0.0, "step_metres": 0.35},
			"screen": {"mode": 3, "grain": 0.07, "paper": Color("fff4dc")}, "frame": true,
		},
		{
			"name": "Cozy low-poly 3D", "shader": "st_lowpoly", "low": true,
			"train": {"detail": 0.0, "bronze": Color("d8ab66"), "steel": Color("6c7288"), "saturation": 1.0, "emission_energy": 1.4, "glass_glow": 3.0},
			"smoke": Color("fbf5ea"), "track": [Color("94684a"), Color("8c94ac")],
			"ground": {"ground_path": Color("a08a6a"), "ground_far": Color("6a8c58"), "ground_mark": Color("6a8c58"), "path_half_m": 11.0, "ground_rough": 0.0},
			"sun": [Color("ffe8c8"), 0.85], "ambient": [Color("8090b8"), 0.0], "fog": [Color("4e7488"), 58.0, 108.0],
			"sky": {"top": Color("2a4470"), "low": Color("4e7488")},
			"wisp": {"core": Color("d8f4ff"), "edge": Color("62b4ec"), "facets": 1.0, "alpha": 0.92},
		},
		{
			"name": "Stylized graphic / Arcane", "shader": "st_arcane",
			"train": {"detail": 0.45, "blur": 1.5, "hide_rivets": false, "bronze": Color("d08a34"), "steel": Color("5c5e74"), "saturation": 1.15, "emission_energy": 2.2, "glass_glow": 4.2},
			"smoke": Color("4a4456"), "track": [Color("6a4844"), Color("8488a8")],
			"ground": {"ground_path": Color("54465e"), "ground_far": Color("3a3c58"), "ground_mark": Color("2c2c48"), "path_half_m": 9.5, "mist": 0.8, "mist_color": Color("6c5a9c")},
			"sun": [Color("ffe6d0"), 1.05], "ambient": [Color("5a4c94"), 0.34], "fog": [Color("463276"), 55.0, 100.0],
			"sky": {"top": Color("1a1036"), "low": Color("463276"), "cloud": 0.9, "cloud_color": Color("6a4a9c")},
			"wisp": {"core": Color("9cd0ff"), "edge": Color("2464f0"), "hard": 0.45, "alpha": 0.9, "energy": 1.1},
			"ink": {"ink_color": Color("0e0a18"), "outline_px": 3.0, "crease_px": 0.0, "step_metres": 0.35},
		},
	]

func _ready() -> void:
	show_style(style)

func show_style(which: int) -> void:
	style = which
	if _stage:
		_stage.free()
	_puffs.clear()
	_hero = null
	_stage = Node3D.new()
	add_child(_stage)
	_camera = Camera3D.new()
	_camera.near = 0.5
	_camera.far = 600.0
	_stage.add_child(_camera)
	_camera.make_current()
	var look: Dictionary = looks()[style]
	if style == 0:
		_now()
	else:
		_styled(look)
	_view()

# --- The look on main, rebuilt with the settings of night_town.tscn ---

func _now() -> void:
	var town: Node = (load(LOOK + "scenes/night_town.tscn") as PackedScene).instantiate()
	for part in ["MainLight", "Look", "Train", "Track", "SpiritAura", "Effects", "Ground"]:
		var node := town.get_node(part)
		town.remove_child(node)
		node.owner = null
		_stage.add_child(node)
	var lines := town.get_node("ArtCamera/InkLines")
	lines.get_parent().remove_child(lines)
	lines.owner = null
	_camera.add_child(lines)
	town.free()

# --- The six new looks ---

func _styled(look: Dictionary) -> void:
	_light(look)
	_train(look)
	_ground(look)
	for chimney in CHIMNEYS:
		_smoke(look, chimney)
	_wisps(look)
	if look.has("motes"):
		_motes(look.motes)
	if look.has("ink"):
		var quad := MeshInstance3D.new()
		var mesh := QuadMesh.new()
		mesh.size = Vector2(2, 2)
		quad.mesh = mesh
		quad.material_override = _material(HERE + "shaders/st_outline.gdshader", {"fade_start": 90.0, "fade_end": 260.0}.merged(look.ink))
		# Lines go on before the smoke-like ribbons, so those stay free of ink.
		quad.material_override.render_priority = -100
		quad.extra_cull_margin = 16384
		quad.position.z = -1
		quad.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_camera.add_child(quad)
	if look.has("screen"):
		var layer := CanvasLayer.new()
		var rect := ColorRect.new()
		rect.set_anchors_preset(Control.PRESET_FULL_RECT)
		rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var settings: Dictionary = look.screen.duplicate()
		if settings.has("palette"):
			var colors := PackedVector3Array()
			for c: Color in hex(settings.palette):
				colors.append(Vector3(c.r, c.g, c.b))
			settings.palette_size = colors.size()
			colors.resize(40)
			settings.palette = colors
		rect.material = _material(HERE + "shaders/st_screen.gdshader", settings)
		layer.add_child(rect)
		_stage.add_child(layer)
	if look.get("frame", false):
		var layer := CanvasLayer.new()
		layer.layer = 2
		layer.name = "Frame"
		var frame := Control.new()
		frame.set_anchors_preset(Control.PRESET_FULL_RECT)
		frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
		frame.draw.connect(_draw_frame.bind(frame))
		layer.add_child(frame)
		_stage.add_child(layer)

func _material(path: String, settings := {}) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load(path)
	for key in settings:
		m.set_shader_parameter(key, settings[key])
	return m

func _surface(look: Dictionary, role: int, settings := {}) -> ShaderMaterial:
	return _material(HERE + "shaders/%s.gdshader" % look.shader, {"role": role}.merged(settings))

func _light(look: Dictionary) -> void:
	var sun := DirectionalLight3D.new()
	sun.light_color = look.sun[0]
	sun.light_energy = look.sun[1]
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 160
	sun.shadow_blur = 2.0 if look.get("low", false) else 0.6
	sun.shadow_bias = 0.06
	sun.shadow_normal_bias = 1.2
	sun.basis = Basis.looking_at(Vector3(-0.60, -0.86, -0.44))
	_stage.add_child(sun)
	var e := Environment.new()
	var sky := Sky.new()
	sky.sky_material = _material(HERE + "shaders/st_sky.gdshader", look.sky)
	e.background_mode = Environment.BG_SKY
	e.sky = sky
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = look.ambient[0]
	e.ambient_light_energy = look.ambient[1]
	e.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	e.fog_enabled = true
	e.fog_mode = Environment.FOG_MODE_DEPTH
	e.fog_light_color = look.fog[0]
	e.fog_depth_begin = look.fog[1]
	e.fog_depth_end = look.fog[2]
	e.fog_density = 1.0
	e.fog_sky_affect = 0.0
	e.ssao_enabled = true
	e.ssao_radius = 2.0
	e.ssao_intensity = 2.0
	e.ssao_light_affect = 0.25
	e.glow_enabled = look.shader != "st_ink" and look.shader != "st_deco"
	e.glow_hdr_threshold = 1.0
	e.glow_intensity = 0.7
	e.glow_blend_mode = Environment.GLOW_BLEND_MODE_SCREEN
	var world := WorldEnvironment.new()
	world.environment = e
	_stage.add_child(world)

func _train(look: Dictionary) -> void:
	var train: Node3D = (load(PARTS + "night_train.tscn") as PackedScene).instantiate()
	var kind := "Low" if look.get("low", false) else "Styled"
	var made := {}
	for part: MeshInstance3D in train.find_children("*", "MeshInstance3D", true, false):
		if part.name.begins_with("SM_Aura"):
			part.visible = false
			continue
		var file := part.scene_file_path
		if part.mesh == null:
			continue
		var old := part.mesh.surface_get_material(0) as BaseMaterial3D
		file = HERE + "meshes/%s_%s.glb" % [part.name.rstrip("0123456789"), kind]
		if old == null or not ResourceLoader.exists(file):
			continue
		if not made.has(file):
			var holder: Node = (load(file) as PackedScene).instantiate()
			made[file] = (holder.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D).mesh
			holder.free()
		if not made.has(old):
			var settings: Dictionary = {"albedo_tex": old.albedo_texture, "metal_tex": old.metallic_texture}
			if old.emission_enabled:
				settings.emission_tex = old.emission_texture
			made[old] = _surface(look, 0, settings.merged(look.train))
		part.mesh = made[file]
		part.material_override = made[old]
	_stage.add_child(train)
	for i in range(-5, 8):
		var track: Node3D = (load(PARTS + "SM_Track_Straight.glb") as PackedScene).instantiate()
		track.position.z = i * 16.8
		_stage.add_child(track)
		for part: MeshInstance3D in track.find_children("*", "MeshInstance3D", true, false):
			for s in part.mesh.get_surface_count():
				var rail := part.mesh.surface_get_material(s).resource_name.contains("Rail")
				var key := "rail" if rail else "sleeper"
				if not made.has(key):
					made[key] = _surface(look, 2, {"plain": look.track[1 if rail else 0]})
				part.set_surface_override_material(s, made[key])

func _ground(look: Dictionary) -> void:
	# The far side bends down behind the train, so the backdrop shows from this high camera as it does on the sheet.
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := 120
	for i in n + 1:
		for j in n + 1:
			var p := Vector2(-110.0 + i * 220.0 / n, -110.0 + j * 220.0 / n)
			var d := maxf(Vector2(-0.80, 0.60).dot(p) - 38.0, 0.0)
			st.add_vertex(Vector3(p.x, GROUND_Y - d * 0.35 - d * d * 0.02, p.y))
	for i in n:
		for j in n:
			var a := i * (n + 1) + j
			for k in [a, a + n + 1, a + 1, a + 1, a + n + 1, a + n + 2]:
				st.add_index(k)
	st.generate_normals()
	var ground := MeshInstance3D.new()
	ground.mesh = st.commit()
	ground.material_override = _surface(look, 1, look.ground)
	ground.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_stage.add_child(ground)

## A puff is one big ball with smaller ones around it. In low-poly it is a single 80-sided ball.
func _puff_mesh(low: bool) -> Mesh:
	var st := SurfaceTool.new()
	var dice := RandomNumberGenerator.new()
	dice.seed = 7
	if low:
		var ball := _icosphere(1)
		return ball
	var sphere := SphereMesh.new()
	sphere.radial_segments = 28
	sphere.rings = 14
	st.append_from(sphere, 0, Transform3D(Basis().scaled(Vector3.ONE * 1.55), Vector3.ZERO))
	for i in 11:
		var y := 1.0 - 2.0 * (i + 0.5) / 11.0
		var a := i * 2.39996
		var way := Vector3(cos(a) * sqrt(1.0 - y * y), y, sin(a) * sqrt(1.0 - y * y))
		st.append_from(sphere, 0, Transform3D(Basis().scaled(Vector3.ONE * dice.randf_range(0.7, 1.05)), way * 0.62))
	# Normals lean toward the middle of the whole puff, so it is lit as one cloud with soft lumps, not as separate balls.
	var arrays := st.commit_to_arrays()
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var normals: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
	for i in points.size():
		normals[i] = (normals[i] * 0.4 + points[i].normalized() * 0.6).normalized()
	arrays[Mesh.ARRAY_NORMAL] = normals
	var puff := ArrayMesh.new()
	puff.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return puff

func _icosphere(steps: int) -> Mesh:
	var t := (1.0 + sqrt(5.0)) / 2.0
	var p: Array[Vector3] = [Vector3(-1, t, 0), Vector3(1, t, 0), Vector3(-1, -t, 0), Vector3(1, -t, 0), Vector3(0, -1, t), Vector3(0, 1, t),
		Vector3(0, -1, -t), Vector3(0, 1, -t), Vector3(t, 0, -1), Vector3(t, 0, 1), Vector3(-t, 0, -1), Vector3(-t, 0, 1)]
	var tris := [[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8],
		[3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]]
	var faces: Array = tris.map(func(f: Array) -> Array: return f.map(func(i: int) -> Vector3: return p[i].normalized()))
	for s in steps:
		var next := []
		for f in faces:
			var ab: Vector3 = (f[0] + f[1]).normalized()
			var bc: Vector3 = (f[1] + f[2]).normalized()
			var ca: Vector3 = (f[2] + f[0]).normalized()
			next.append_array([[f[0], ab, ca], [f[1], bc, ab], [f[2], ca, bc], [ab, bc, ca]])
		faces = next
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for f in faces:
		for v: Vector3 in f:
			st.set_normal(v)
			st.add_vertex(v)
	return st.commit()

func _smoke(look: Dictionary, chimney: Array) -> void:
	var low: bool = look.get("low", false)
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.mesh = _puff_mesh(low)
	many.instance_count = chimney[2] * 2 / 3 if low else chimney[2]
	var node := MultiMeshInstance3D.new()
	node.multimesh = many
	node.material_override = _surface(look, 3, {"plain": look.smoke})
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.set_meta("chimney", chimney)
	node.custom_aabb = AABB(Vector3(-60, 0, -40), Vector3(100, 60, 140))
	_stage.add_child(node)
	_puffs.append(node)
	_move_smoke()

## Smoke rises, then the wind takes it back and off the far side of the deck, so it never sits over the players.
func _move_smoke() -> void:
	for node in _puffs:
		var chimney: Array = node.get_meta("chimney")
		var many := node.multimesh
		for i in many.instance_count:
			var age := fposmod(float(i) / many.instance_count + _clock * 0.05, 1.0)
			var dice := RandomNumberGenerator.new()
			dice.seed = i * 7919 + 13
			var side := Vector3(dice.randf_range(-1, 1), dice.randf_range(-0.6, 0.6), dice.randf_range(-1, 1))
			var size: float = (1.25 + 5.2 * pow(age, 0.75)) * smoothstep(1.0, 0.82, age) * dice.randf_range(0.6, 1.2)
			var at := Vector3(-10.0 * pow(age, 1.3), 0.3 + 6.0 * (1.0 - exp(-4.0 * age)), 26.0 * pow(age, 1.12)) + side * (0.2 + 3.4 * age)
			many.set_instance_transform(i, Transform3D(Basis.from_euler(side * 3.0).scaled(Vector3.ONE * maxf(size * 0.62, 0.001) * chimney[1]), chimney[0] + at * chimney[1]))

## Three ribbons on each side, from the nose back along the train.
func _wisps(look: Dictionary) -> void:
	var facets: bool = look.wisp.get("facets", 0.0) > 0.5
	var steps := 22 if facets else 160
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var base := 0
	for side in [-1.0, 1.0]:
		for k in 3:
			var start: float = [-16.0, -13.5, -9.0][k]
			var length: float = [36.0, 27.0, 32.0][k]
			var width: float = [1.55, 0.7, 0.9][k]
			for i in steps + 1:
				var u := float(i) / steps
				var z := start + u * length
				var hull := 6.2 * clampf((z + 16.4) / 8.4, 0.0, 1.0)
				var grow := smoothstep(0.0, 0.45, u)
				var wave := sin(z * 0.38 + k * 0.35) * 1.1 + sin(z * 0.21 + k * 0.3) * 0.8
				var x: float = side * (hull + 0.7 + k * 0.4 + (2.0 + k * 0.75 + wave) * grow)
				var y := 0.35 + k * 0.22 + (sin(z * 0.55 + k * 1.7) * 0.4 + 0.4) * grow
				var wide := width * pow(sin(PI * clampf(u * 0.94 + 0.06, 0.0, 1.0)), 0.7) * (1.0 + 0.3 * sin(z * 0.8 + k)) * (0.35 + 0.65 * grow)
				var across := Vector3(side * 0.75, 0.66, 0.0)
				for v in [0.0, 0.5, 1.0]:
					# The middle is raised, so low-poly ribbons get two differently lit sides.
					var lift := Vector3(-side * 0.5, 0.6, 0.0) * (0.35 * wide if v == 0.5 else 0.0)
					st.set_uv(Vector2(u, v))
					st.add_vertex(Vector3(x, y, z) + across * wide * (v - 0.5) * 2.0 + lift)
			for i in steps:
				for v in 2:
					var a := base + i * 3 + v
					for q in [a, a + 3, a + 1, a + 1, a + 3, a + 4]:
						st.add_index(q)
			base += (steps + 1) * 3
	var node := MeshInstance3D.new()
	node.mesh = st.commit()
	node.material_override = _material(HERE + "shaders/st_wisp.gdshader", look.wisp)
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_stage.add_child(node)

## Fireflies, for the painterly style.
func _motes(color: Color) -> void:
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	var ball := SphereMesh.new()
	ball.radius = 0.09
	ball.height = 0.18
	ball.radial_segments = 8
	ball.rings = 4
	many.mesh = ball
	many.instance_count = 46
	var dice := RandomNumberGenerator.new()
	dice.seed = 4
	for i in many.instance_count:
		many.set_instance_transform(i, Transform3D(Basis(), Vector3(dice.randf_range(-20, 9), dice.randf_range(5.5, 15), dice.randf_range(-16, 34))))
	var paint := StandardMaterial3D.new()
	paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	paint.albedo_color = color
	var node := MultiMeshInstance3D.new()
	node.multimesh = many
	node.material_override = paint
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_stage.add_child(node)

func _draw_frame(on: Control) -> void:
	var s := on.size
	var u := s.y / 1080.0
	var cream := Color("e6d8b4")
	var gold := Color("b8944c")
	var m := 26.0 * u
	for r in [Rect2(0, 0, s.x, m), Rect2(0, s.y - m, s.x, m), Rect2(0, 0, m, s.y), Rect2(s.x - m, 0, m, s.y)]:
		on.draw_rect(r, cream)
	on.draw_rect(Rect2(Vector2.ONE * 44 * u, s - Vector2.ONE * 88 * u), gold, false, 3.0 * u)
	for cx in [0, 1]:
		for cy in [0, 1]:
			var corner := Vector2(44 * u if cx == 0 else s.x - 44 * u, 44 * u if cy == 0 else s.y - 44 * u)
			var way := Vector2(1 if cx == 0 else -1, 1 if cy == 0 else -1)
			for k in [22.0, 40.0]:
				var far: Vector2 = corner + way * k * u
				on.draw_line(Vector2(corner.x, far.y), far, gold, 3.0 * u)
				on.draw_line(Vector2(far.x, corner.y), far, gold, 3.0 * u)

# --- Cameras and keys ---

func _view() -> void:
	var frame := _stage.find_child("Frame", true, false) as CanvasLayer
	for node in _stage.get_children():
		if node is CanvasLayer and node.layer == 2:
			frame = node
	if frame:
		frame.visible = _frame_on and not game_camera
	if not game_camera:
		_camera.transform = PICTURE
		_camera.fov = 27.409
		if _hero:
			_hero.visible = false
		return
	if _hero == null:
		_hero = MeshInstance3D.new()
		var body := CapsuleMesh.new()
		body.height = 1.8
		body.radius = 0.4
		_hero.mesh = body
		var paint := StandardMaterial3D.new()
		paint.albedo_color = Color(0.85, 0.2, 0.16)
		_hero.material_override = paint
		_hero.position = Vector3(1.6, DECK_M + 0.9, 4.0)
		var feet := Node3D.new()
		feet.position.y = -0.9
		feet.add_to_group("heroes")
		_hero.add_child(feet)
		_stage.add_child(_hero)
	_hero.visible = true
	# The game's camera: 25 m from the hero, looking 50 degrees down.
	var spot := _hero.position - Vector3.UP * 0.9
	_camera.fov = 36.0
	_camera.position = spot + Vector3(cos(deg_to_rad(50.0)), sin(deg_to_rad(50.0)), 0.0) * 25.0
	_camera.look_at(spot)

func _process(delta: float) -> void:
	_clock += delta
	_move_smoke()
	if Engine.get_process_frames() % 30 == 0:
		get_window().title = "Train styles  |  %d frames a second  |  %d: %s  |  0 to 6 style, G game camera, F frame" % [Engine.get_frames_per_second(), style, looks()[style].name]
	if game_camera and _hero:
		var go := Vector2(Input.get_axis("ui_left", "ui_right"), Input.get_axis("ui_down", "ui_up"))
		if go != Vector2.ZERO:
			_hero.position = (_hero.position + Vector3(-go.y, 0, -go.x) * 6.0 * delta).clamp(Vector3(-4.5, 0, -9), Vector3(4.5, 10, 75))
			_view()

func _unhandled_key_input(event: InputEvent) -> void:
	if not event.is_pressed() or event.is_echo():
		return
	var key: int = (event as InputEventKey).physical_keycode
	if key >= KEY_0 and key <= KEY_6:
		show_style(key - KEY_0)
	elif key == KEY_G:
		game_camera = not game_camera
		_view()
	elif key == KEY_F:
		_frame_on = not _frame_on
		_view()
