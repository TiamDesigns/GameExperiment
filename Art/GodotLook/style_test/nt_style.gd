class_name NTStyle
## The six art styles as a kit. It restyles any model of the game, and brings the light, sky, lines and screen effect that go with it.
##
## NTStyle.apply(some_node, 1)             every model below the node, scattered MultiMeshes too
## NTStyle.light(parent, camera, 1)        sun, sky, fog, outlines and the screen effect
## NTStyle.ground(1, {"ground_far": ...})  a material for the ground, with your own colors
##
## 1 anime, 2 pixel art, 3 ink and wash, 4 art deco, 5 low-poly, 6 Arcane. 0 is the current look, which nt_look.gd makes.

const HERE := "res://style_test/"
const LOOK := "res://train_look/"

## One entry for each style. "low" uses the low-poly parts. "ink" goes to st_outline.gdshader, and no entry means no lines.
## A line is only drawn where one thing is at least step_metres in front of another, so a big step gives silhouettes only.
static func looks() -> Array:
	return [
		{"name": "Now"},
		{
			"name": "Anime / Ghibli painterly", "shader": "st_anime",
			"train": {"detail": 0.35, "blur": 2.5, "hide_rivets": true, "bronze": Color("c49448"), "steel": Color("6a7080"), "saturation": 1.15, "emission_energy": 1.5, "glass_glow": 3.4},
			"smoke": Color("f6efe0"), "track": [Color("7d5a45"), Color("8b94a3")],
			"world": {"detail": 0.55, "blur": 1.5, "saturation": 1.2, "plain": Color("ffffff")},
			"leaf": {"grass_color": Color(0.42, 0.62, 0.30, 0.8), "detail": 0.75, "saturation": 1.15, "other_tint": Color("e2fff0")},
			"ice": {"plain": Color("a8dcea"), "detail": 0.8, "blur": 1.5},
			"ground": {"ground_path": Color("8a7a63"), "ground_far": Color("4f8258"), "ground_mark": Color("3a6a50"), "path_half_m": 9.5, "mist": 0.75, "mist_color": Color("7fa8b0")},
			"snow_ground": {"ground_path": Color("b4c4dc"), "ground_far": Color("c8d6ea"), "ground_mark": Color("a4b8d8"), "mist": 0.6, "mist_color": Color("9cc0d8")},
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
			"world": {"detail": 0.45, "blur": 2.0, "saturation": 1.15},
			"leaf": {"grass_color": Color(0.36, 0.54, 0.36, 1.0), "detail": 0.6, "saturation": 1.1, "sway": 0.0, "wash": Color(0.24, 0.42, 0.28, 0.5)},
			"ice": {"plain": Color("7cd4ff"), "detail": 0.6, "blur": 2.0},
			"ground": {"ground_path": Color("5c4e54"), "ground_far": Color("30524c"), "ground_mark": Color("24403f"), "path_half_m": 9.5, "mist": 0.45, "mist_color": Color("4a6880")},
			"snow_ground": {"ground_path": Color("848a9c"), "ground_far": Color("a8aab8"), "ground_mark": Color("848a9c"), "mist": 0.35, "mist_color": Color("7888b0")},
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
			"world": {"detail": 0.75, "saturation": 0.12, "other_tint": Color("fff6ea"), "hatch": 0.85, "hatch_px": 6.0},
			"leaf": {"detail": 0.9, "saturation": 0.0, "other_tint": Color("e8e4dc"), "hatch": 0.35, "hatch_px": 7.0},
			"ice": {"plain": Color("b4c4cc"), "hatch": 0.5, "detail": 1.0, "saturation": 0.25, "crack_color": Color("18181c"), "crack_energy": 1.0},
			"ground": {"ground_path": Color("6e6a64"), "ground_far": Color("4a4844"), "ground_mark": Color("34322f"), "path_half_m": 11.0, "hatch": 0.7, "hatch_px": 7.0, "mist": 0.5, "mist_color": Color("8a8c90")},
			"snow_ground": {"ground_path": Color("b2b4ba"), "ground_far": Color("d2d6de"), "ground_mark": Color("9c9ea6"), "mist": 0.4, "mist_color": Color("b4b4b4")},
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
			"world": {"detail": 0.0, "saturation": 0.8, "wash": Color(0.62, 0.50, 0.30, 0.30)},
			"leaf": {"grass_color": Color(0.36, 0.55, 0.44, 0.8), "detail": 0.35, "saturation": 0.75, "blobs": true, "wash": Color(0.30, 0.52, 0.44, 0.55)},
			"ice": {"plain": Color("a4d4cc"), "detail": 0.0, "crack_color": Color("c8a050"), "crack_energy": 1.0},
			"ground": {"ground_path": Color("2f4a54"), "ground_far": Color("25404c"), "ground_mark": Color("1b303c"), "path_half_m": 8.0, "ground_rough": 0.0},
			"snow_ground": {"ground_path": Color("8ca8ac"), "ground_far": Color("b4c8c4"), "ground_mark": Color("94b0b0"), "mist": 0.0, "mist_color": Color("b4c8c4")},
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
			"world": {"detail": 0.0, "saturation": 1.15},
			"leaf": {"grass_color": Color(0.45, 0.64, 0.32, 0.9), "detail": 0.25, "saturation": 1.1, "blobs": true, "sway": 0.0},
			"ice": {"plain": Color("9cdcf4"), "detail": 0.0, "crack_energy": 0.0},
			"ground": {"ground_path": Color("a08a6a"), "ground_far": Color("6a8c58"), "ground_mark": Color("6a8c58"), "path_half_m": 11.0, "ground_rough": 0.0},
			"snow_ground": {"ground_path": Color("b8c4d8"), "ground_far": Color("d0dcec"), "ground_mark": Color("d0dcec"), "mist": 0.0, "mist_color": Color("d0dcec")},
			"sun": [Color("ffe8c8"), 0.85], "ambient": [Color("8090b8"), 0.0], "fog": [Color("4e7488"), 58.0, 108.0],
			"sky": {"top": Color("2a4470"), "low": Color("4e7488")},
			"wisp": {"core": Color("d8f4ff"), "edge": Color("62b4ec"), "facets": 1.0, "alpha": 0.92},
		},
		{
			"name": "Stylized graphic / Arcane", "shader": "st_arcane",
			"train": {"detail": 0.45, "blur": 1.5, "hide_rivets": false, "bronze": Color("d08a34"), "steel": Color("5c5e74"), "saturation": 1.15, "emission_energy": 2.2, "glass_glow": 4.2},
			"smoke": Color("4a4456"), "track": [Color("6a4844"), Color("8488a8")],
			"world": {"detail": 0.6, "blur": 1.0, "saturation": 1.1, "wash": Color(0.42, 0.40, 0.62, 0.22)},
			"leaf": {"grass_color": Color(0.32, 0.46, 0.46, 0.75), "detail": 0.85, "saturation": 1.0, "wash": Color(0.22, 0.42, 0.52, 0.40)},
			"ice": {"plain": Color("50b4ff"), "detail": 0.8, "crack_color": Color("d8f4ff")},
			"ground": {"ground_path": Color("54465e"), "ground_far": Color("3a3c58"), "ground_mark": Color("2c2c48"), "path_half_m": 9.5, "mist": 0.8, "mist_color": Color("6c5a9c")},
			"snow_ground": {"ground_path": Color("7c7ca4"), "ground_far": Color("9ca0c8"), "ground_mark": Color("7478a8"), "mist": 0.7, "mist_color": Color("8874c0")},
			"sun": [Color("ffe6d0"), 1.05], "ambient": [Color("5a4c94"), 0.34], "fog": [Color("463276"), 55.0, 100.0],
			"sky": {"top": Color("1a1036"), "low": Color("463276"), "cloud": 0.9, "cloud_color": Color("6a4a9c")},
			"wisp": {"core": Color("9cd0ff"), "edge": Color("2464f0"), "hard": 0.45, "alpha": 0.9, "energy": 1.1},
			"ink": {"ink_color": Color("0e0a18"), "outline_px": 3.0, "crease_px": 0.0, "step_metres": 0.35},
		},
	]

static func material(path: String, settings := {}) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load(path)
	for key in settings:
		m.set_shader_parameter(key, settings[key])
	return m

## A material in the style's shader. role is explained in st_base.gdshaderinc.
static func surface(style: int, role: int, settings := {}) -> ShaderMaterial:
	var kind := "_leaves" if role == 4 else ""
	return material(HERE + "shaders/%s%s.gdshader" % [looks()[style].shader, kind], {"role": role}.merged(settings))

## colors can hold ground_path, ground_far, ground_mark, mist, mist_color, path_half_m and ground_rough.
static func ground(style: int, colors := {}) -> ShaderMaterial:
	return surface(style, 1, colors.merged(looks()[style].ground))

## Restyles every ordinary model below root. The train's parts are left alone, because they have their own versions in meshes/.
## Models are told apart by the names of their materials: leaves, M_Env_Veil, M_Env_Ice, M_Env_Snow, and all others.
static func apply(root: Node, style: int) -> void:
	var look: Dictionary = looks()[style]
	var made := {}
	var parts := root.find_children("*", "GeometryInstance3D", true, false)
	if root is GeometryInstance3D:
		parts.append(root)
	for part: GeometryInstance3D in parts:
		if part is MeshInstance3D and part.mesh:
			for s in part.mesh.get_surface_count():
				var old: Material = part.mesh.surface_get_material(s)
				if old is BaseMaterial3D and not old.resource_name.begins_with("M_Train_"):
					part.set_surface_override_material(s, _restyled(old, part.mesh, s, style, look, made))
		elif part is MultiMeshInstance3D and part.multimesh and part.multimesh.mesh:
			# A MultiMesh has no material slots of its own, so it gets a copy of the mesh.
			var mesh: Mesh = part.multimesh.mesh.duplicate()
			for s in mesh.get_surface_count():
				var old: Material = mesh.surface_get_material(s)
				if old is BaseMaterial3D and not old.resource_name.begins_with("M_Train_"):
					mesh.surface_set_material(s, _restyled(old, mesh, s, style, look, made))
			part.multimesh.mesh = mesh
		if look.get("low", false):
			# Godot makes simpler versions of each model on import. A small bias shows them close up, as low-poly shapes.
			part.lod_bias = 0.12

static func _restyled(old: BaseMaterial3D, mesh: Mesh, s: int, style: int, look: Dictionary, made: Dictionary) -> ShaderMaterial:
	var leaves := old.transparency == BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	var blobs: bool = leaves and look.leaf.get("blobs", false) and _has_core(mesh, s)
	var key := [old, blobs]
	if made.has(key):
		return made[key]
	var settings := {"albedo_tex": old.albedo_texture, "plain": old.albedo_color, "face_colors": false, "bronze": look.train.bronze, "steel": look.train.steel}
	var m: ShaderMaterial
	if leaves:
		m = surface(style, 4, settings.merged(look.leaf))
		m.set_shader_parameter("blobs", blobs)
		# Only the first leaf texture has the dry gold grass. The second one is colored by its models.
		if old.albedo_texture and not old.albedo_texture.resource_path.ends_with("T_Env_Leaves.png"):
			m.set_shader_parameter("grass_color", Color(0, 0, 0, 0))
	elif old.resource_name == "M_Env_Veil":
		m = material(LOOK + "shaders/nt_veil.gdshader")
	elif old.resource_name.begins_with("M_Env_Ice"):
		m = surface(style, 5, look.ice.merged({"albedo_tex": old.albedo_texture, "face_colors": false}))
	elif old.resource_name.begins_with("M_Env_Snow"):
		# Snow keeps its own white, so the forest's wash is left out.
		m = surface(style, 0, settings.merged(look.world).merged({"wash": Color(0, 0, 0, 0)}, true))
	else:
		if old.metallic_texture:
			settings.metal_tex = old.metallic_texture
		if old.emission_enabled:
			settings.emission_tex = old.emission_texture
		settings.emission_energy = look.train.emission_energy
		m = surface(style, 0, settings.merged(look.world))
	made[key] = m
	return m

## True if a leaf mesh has solid clumps under its cards. Grass and ferns are only cards, so those must stay visible.
static func _has_core(mesh: Mesh, s: int) -> bool:
	for uv: Vector2 in mesh.surface_get_arrays(s)[Mesh.ARRAY_TEX_UV]:
		if uv.x > 0.63 and uv.y > 0.505 and uv.y < 0.87:
			return true
	return false

## Adds the sun, sky and fog to parent, the outlines to camera and the screen effect over everything.
static func light(parent: Node, camera: Camera3D, style: int) -> void:
	var look: Dictionary = looks()[style]
	var sun := DirectionalLight3D.new()
	sun.light_color = look.sun[0]
	sun.light_energy = look.sun[1]
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 160
	sun.shadow_blur = 2.0 if look.get("low", false) else 0.6
	sun.shadow_bias = 0.06
	sun.shadow_normal_bias = 1.2
	sun.basis = Basis.looking_at(Vector3(-0.60, -0.86, -0.44))
	parent.add_child(sun)
	var e := Environment.new()
	var sky := Sky.new()
	sky.sky_material = material(HERE + "shaders/st_sky.gdshader", look.sky)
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
	parent.add_child(world)
	if look.has("ink"):
		var quad := MeshInstance3D.new()
		var mesh := QuadMesh.new()
		mesh.size = Vector2(2, 2)
		quad.mesh = mesh
		quad.material_override = material(HERE + "shaders/st_outline.gdshader", {"fade_start": 90.0, "fade_end": 260.0}.merged(look.ink))
		# Lines go on before the smoke-like ribbons, so those stay free of ink.
		quad.material_override.render_priority = -100
		quad.extra_cull_margin = 16384
		quad.position.z = -1
		quad.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		camera.add_child(quad)
	if look.has("screen"):
		var layer := CanvasLayer.new()
		var rect := ColorRect.new()
		rect.set_anchors_preset(Control.PRESET_FULL_RECT)
		rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var settings: Dictionary = look.screen.duplicate()
		if settings.has("palette"):
			var colors := PackedVector3Array()
			for c: Color in settings.palette.map(func(h: String) -> Color: return Color(h)):
				colors.append(Vector3(c.r, c.g, c.b))
			settings.palette_size = colors.size()
			colors.resize(40)
			settings.palette = colors
		rect.material = material(HERE + "shaders/st_screen.gdshader", settings)
		layer.add_child(rect)
		parent.add_child(layer)
