extends Node3D
## Shows the real train in seven looks, from the same cameras and with the same shapes, so only the style changes.
## 0 is the look on main now. Keys 0 to 6 pick a style, G switches between the picture's camera and the game's camera,
## B switches between woods and snow, F hides or shows the poster frame, and the arrow keys walk the stand-in hero in the game view.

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
@export var snowy := false

var _stage: Node3D
var _camera: Camera3D
var _hero: MeshInstance3D
var _puffs: Array[MultiMeshInstance3D] = []
var _clock := 0.0
var _frame_on := true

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
	var look: Dictionary = NTStyle.looks()[style]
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
	if snowy:
		var ground := _stage.get_node("Ground") as MeshInstance3D
		var paint := ground.get_active_material(0).duplicate() as ShaderMaterial
		for row in [["base", "aebcd0"], ["light_stroke", "c4d0e0"], ["dark_stroke", "93a4c0"], ["speck", "7d8dac"], ["grass_dark", "9aabc6"], ["grass_light", "bccadd"]]:
			paint.set_shader_parameter(row[0], Color(row[1]))
		ground.material_override = paint
	_surroundings()

# --- The six new looks ---

func _styled(look: Dictionary) -> void:
	NTStyle.light(_stage, _camera, style)
	_train(look)
	_ground(look)
	_surroundings()
	for chimney in CHIMNEYS:
		_smoke(look, chimney)
	_wisps(look)
	if look.has("motes"):
		_motes(look.motes)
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
			made[old] = NTStyle.surface(style, 0, settings.merged(look.train))
		part.mesh = made[file]
		part.material_override = made[old]
	_stage.add_child(train)
	for i in range(-5, 8):
		var track: Node3D = (load(PARTS + "SM_Track_Straight.glb") as PackedScene).instantiate()
		track.position.z = i * 16.8
		_stage.add_child(track)
		for part: MeshInstance3D in track.find_children("*", "MeshInstance3D", true, false):
			for s in part.mesh.get_surface_count():
				var material_name := part.mesh.surface_get_material(s).resource_name
				var key := "rail" if material_name.contains("Rail") else ("bed" if material_name.contains("Bed") else "sleeper")
				if not made.has(key):
					# The stone bed lies between the ground and the sleepers in color, so the sleepers stay easy to see.
					var plain: Color = look.track[1 if key == "rail" else 0]
					made[key] = NTStyle.surface(style, 2, {"plain": plain.lerp(look.ground.ground_path, 0.7) if key == "bed" else plain})
				part.set_surface_override_material(s, made[key])

func _ground_height(p: Vector2) -> float:
	var d := maxf(Vector2(-0.80, 0.60).dot(p) - 38.0, 0.0)
	return GROUND_Y - d * 0.35 - d * d * 0.02

func _ground(look: Dictionary) -> void:
	# The far side bends down behind the train, so the backdrop shows from this high camera as it does on the sheet.
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := 120
	for i in n + 1:
		for j in n + 1:
			var p := Vector2(-110.0 + i * 220.0 / n, -110.0 + j * 220.0 / n)
			st.add_vertex(Vector3(p.x, _ground_height(p), p.y))
	for i in n:
		for j in n:
			var a := i * (n + 1) + j
			for k in [a, a + n + 1, a + 1, a + 1, a + n + 1, a + n + 2]:
				st.add_index(k)
	st.generate_normals()
	var ground := MeshInstance3D.new()
	ground.mesh = st.commit()
	ground.material_override = NTStyle.ground(style, look.snow_ground if snowy else {})
	ground.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_stage.add_child(ground)

## What stands around the line in each season. Low plants stand near the track and trees further off, so nothing hides the train.
## Each row: model, how many, smallest and largest size, x from and to, z from and to, the space it needs around it in meters
## (0 is ground cover, which may overlap), and how patchy it grows (0 is everywhere, higher leaves bigger gaps).
## The first rows of each season stand at the front of the picture, so every style shows the same large things up close.
## Large flat things come before the trees, because the trees would take all the open places.
const PLANTS := {
	false: [
		["Rock_BoulderGroup", 1, 0.85, 0.85, 12.3, 12.8, -9.5, -8.5, 1.9, 0.0],
		["Tree_StumpMossy", 1, 1.0, 1.0, 13.0, 13.6, -3.5, -2.5, 1.5, 0.0],
		["Plant_Toadstools", 1, 1.2, 1.2, 11.6, 12.0, 0.5, 1.5, 0.9, 0.0],
		["Tree_Beech", 20, 0.85, 1.15, -56.0, -16.0, -24.0, 78.0, 2.6, 0.0],
		["Tree_Birch", 30, 0.85, 1.2, -52.0, -15.0, -32.0, 74.0, 1.6, 0.0],
		["Tree_PineTall", 22, 0.85, 1.2, -58.0, -17.0, -28.0, 78.0, 2.0, 0.0],
		["Tree_Spruce", 26, 0.8, 1.2, -58.0, -17.0, -28.0, 78.0, 1.9, 0.0],
		["Tree_Oak", 12, 0.8, 1.2, -50.0, -15.0, -30.0, 70.0, 2.6, 0.0],
		["Tree_Birch", 3, 0.7, 0.9, 22.0, 34.0, 22.0, 60.0, 2.0, 0.0],
		["Tree_Oak", 3, 0.7, 0.9, 22.0, 34.0, 20.0, 60.0, 3.0, 0.0],
		["Tree_Gnarled", 3, 0.8, 1.1, -30.0, -13.0, -24.0, 44.0, 2.2, 0.0],
		["Tree_Sapling", 30, 0.7, 1.2, -44.0, -12.0, -34.0, 60.0, 0.8, 0.0],
		["Tree_SpruceYoung", 14, 0.6, 1.2, -44.0, -12.0, -34.0, 60.0, 1.1, 0.0],
		["Tree_SpruceYoung", 4, 0.6, 0.9, 12.5, 24.0, -6.0, 34.0, 1.1, 0.0],
		["Tree_StumpMossy", 5, 0.8, 1.1, -32.0, -11.5, -30.0, 44.0, 1.6, 0.0],
		["Tree_StumpMossy", 2, 0.8, 1.0, 12.0, 20.0, -14.0, 20.0, 1.6, 0.0],
		["Tree_LogMossy", 5, 0.8, 1.1, -32.0, -12.0, -30.0, 44.0, 2.0, 0.0],
		["Rock_BoulderGroup", 7, 0.7, 1.4, -40.0, -12.5, -34.0, 55.0, 2.2, 0.0],
		["Rock_BoulderGroup", 2, 0.6, 0.9, 13.0, 22.0, -12.0, 28.0, 2.2, 0.0],
		["Rock_BoulderMossy", 7, 0.7, 1.3, -40.0, -12.5, -34.0, 55.0, 2.2, 0.0],
		["Rock_BoulderMossy", 2, 0.6, 0.9, 13.0, 22.0, -18.0, 28.0, 2.2, 0.0],
		["Rock_Tall", 6, 0.8, 1.4, -38.0, -12.0, -34.0, 55.0, 1.3, 0.0],
		["Rock_Field", 26, 0.7, 1.4, -36.0, -9.5, -38.0, 50.0, 0.8, 0.0],
		["Rock_Field", 10, 0.7, 1.2, 9.5, 22.0, -20.0, 30.0, 0.8, 0.0],
		["Plant_Bush", 16, 0.8, 1.3, -44.0, -11.5, -34.0, 60.0, 1.0, 0.0],
		["Plant_Bush", 5, 0.8, 1.2, 12.0, 24.0, -10.0, 34.0, 1.0, 0.0],
		["Plant_Fern", 44, 0.7, 1.2, -40.0, -11.0, -38.0, 50.0, 0.6, 0.42],
		["Plant_Fern", 14, 0.7, 1.2, 11.5, 24.0, -20.0, 34.0, 0.6, 0.42],
		["Plant_Toadstools", 7, 0.8, 1.3, -28.0, -10.5, -30.0, 34.0, 0.9, 0.0],
		["Plant_Toadstools", 4, 0.8, 1.2, 10.5, 18.0, -18.0, 18.0, 0.9, 0.0],
		["Plant_CurlFern", 14, 0.7, 1.1, -34.0, -11.0, -34.0, 44.0, 0.8, 0.0],
		["Plant_CurlFern", 6, 0.7, 1.0, 11.0, 20.0, -14.0, 24.0, 0.8, 0.0],
		["Plant_GhostCaps", 4, 0.8, 1.1, -26.0, -11.5, -26.0, 30.0, 0.9, 0.0],
		["Rock_Pebbles", 90, 0.7, 1.5, -26.0, 26.0, -40.0, 50.0, 0.0, 0.0],
		["Plant_MossPatch", 60, 0.7, 1.4, -40.0, -9.0, -40.0, 50.0, 0.0, 0.45],
		["Plant_Clover", 70, 0.8, 1.5, -36.0, 26.0, -40.0, 50.0, 0.0, 0.45],
		["Plant_LeafLitter", 60, 0.8, 1.3, -46.0, -14.0, -30.0, 60.0, 0.0, 0.0],
		["Plant_MeadowShort", 3600, 0.8, 1.5, -46.0, 28.0, -44.0, 60.0, 0.0, 0.36],
		["Plant_MeadowTall", 2000, 0.7, 1.2, -46.0, 28.0, -44.0, 60.0, 0.0, 0.46],
		["Plant_MeadowSeed", 420, 0.7, 1.1, -46.0, 28.0, -44.0, 60.0, 0.0, 0.52],
		["Plant_Wildflowers", 220, 0.8, 1.3, -40.0, 26.0, -40.0, 50.0, 0.0, 0.54],
		["Plant_Lupins", 70, 0.7, 1.1, -34.0, 24.0, -36.0, 40.0, 0.0, 0.58],
	],
	true: [
		["Rock_SnowBoulder", 1, 0.85, 0.85, 12.5, 13.0, -9.5, -8.5, 1.9, 0.0],
		["Ice_Patch", 1, 1.0, 1.0, 13.2, 13.8, -3.6, -3.0, 2.8, 0.0],
		["Rock_ArcaneCrystals", 1, 0.9, 0.9, 11.4, 11.8, 1.5, 2.5, 1.2, 0.0],
		["Snow_DriftLong", 9, 0.8, 1.3, -42.0, -13.5, -36.0, 60.0, 3.0, 0.0],
		["Ice_Patch", 7, 0.8, 1.4, -32.0, -12.5, -34.0, 40.0, 2.6, 0.0],
		["Ice_Patch", 3, 0.8, 1.0, 12.5, 20.0, -18.0, 18.0, 2.6, 0.0],
		["Ice_PatchCracked", 5, 0.8, 1.3, -32.0, -12.5, -34.0, 40.0, 2.1, 0.0],
		["Ice_PatchCracked", 2, 0.8, 1.0, 12.0, 20.0, -18.0, 18.0, 2.1, 0.0],
		["Ice_Spikes", 9, 0.7, 1.4, -36.0, -12.0, -34.0, 44.0, 1.6, 0.0],
		["Ice_Spikes", 2, 0.6, 0.8, 13.0, 22.0, -10.0, 24.0, 1.6, 0.0],
		["Tree_SpruceSnow", 85, 0.75, 1.25, -58.0, -15.0, -30.0, 78.0, 1.9, 0.0],
		["Tree_SpruceSnow", 4, 0.6, 0.8, 21.0, 34.0, 20.0, 60.0, 2.3, 0.0],
		["Tree_SpruceDead", 14, 0.8, 1.2, -46.0, -14.0, -32.0, 60.0, 1.3, 0.0],
		["Tree_SpruceSnow", 12, 0.3, 0.5, -40.0, -12.0, -34.0, 50.0, 1.4, 0.0],
		["Rock_SnowBoulder", 9, 0.8, 1.4, -40.0, -12.5, -34.0, 55.0, 2.1, 0.0],
		["Rock_SnowBoulder", 5, 0.6, 0.9, 13.0, 22.0, -14.0, 28.0, 2.1, 0.0],
		["Rock_SnowRocks", 28, 0.8, 1.4, -36.0, -10.5, -38.0, 50.0, 1.0, 0.0],
		["Rock_SnowRocks", 14, 0.7, 1.2, 10.5, 22.0, -20.0, 30.0, 1.0, 0.0],
		["Snow_Drift", 12, 0.8, 1.5, -42.0, -12.5, -36.0, 60.0, 2.1, 0.0],
		["Snow_Drift", 7, 0.7, 1.0, 12.5, 24.0, -16.0, 32.0, 2.1, 0.0],
		["Tree_SpruceSnow", 5, 0.3, 0.45, 12.5, 24.0, -20.0, 32.0, 1.4, 0.0],
		["Snow_Mound", 36, 0.7, 1.5, -40.0, -10.5, -38.0, 55.0, 1.2, 0.0],
		["Snow_Mound", 18, 0.7, 1.2, 10.5, 24.0, -20.0, 32.0, 1.2, 0.0],
		["Rock_ArcaneCrystals", 4, 0.8, 1.2, -28.0, -12.0, -28.0, 34.0, 1.3, 0.0],
		["Plant_GhostCaps", 5, 0.8, 1.1, -26.0, -11.5, -26.0, 30.0, 0.9, 0.0],
		["Plant_GhostCaps", 1, 0.9, 0.9, 11.5, 13.0, 6.0, 9.0, 0.9, 0.0],
		["Plant_ArcticWillow", 26, 0.7, 1.2, -36.0, 22.0, -36.0, 44.0, 0.9, 0.0],
		["Plant_Tussock", 420, 0.6, 1.2, -44.0, 26.0, -42.0, 55.0, 0.0, 0.50],
	],
}

func _surroundings() -> void:
	var dice := RandomNumberGenerator.new()
	dice.seed = 21
	var patches := FastNoiseLite.new()
	patches.frequency = 0.07
	var taken: Array[Vector3] = []
	for row in PLANTS[snowy]:
		var spots: Array[Transform3D] = []
		patches.seed = hash(row[0])
		for i in row[1] * 8:
			if spots.size() >= row[1]:
				break
			var p := Vector2(dice.randf_range(row[4], row[5]), dice.randf_range(row[6], row[7]))
			var size := dice.randf_range(row[2], row[3])
			# The strip along the track stays bare.
			if absf(p.x) < 8.8 + dice.randf() * 1.5:
				continue
			if row[9] > 0.0 and patches.get_noise_2d(p.x, p.y) * 0.8 + 0.5 < row[9]:
				continue
			# x and y are the place of a thing that already stands there, z is its radius.
			if row[8] > 0.0:
				if taken.any(func(t: Vector3) -> bool: return Vector2(t.x, t.y).distance_to(p) < t.z + row[8] * size):
					continue
				taken.append(Vector3(p.x, p.y, row[8] * size))
			elif snowy and taken.any(func(t: Vector3) -> bool: return Vector2(t.x, t.y).distance_to(p) < t.z):
				# No grass grows on the ice.
				continue
			spots.append(Transform3D(Basis(Vector3.UP, dice.randf() * TAU).scaled(Vector3.ONE * size), Vector3(p.x, _ground_height(p) - 0.04, p.y)))
		_scatter(row[0], spots, row[8] > 0.0)

func _scatter(model: String, spots: Array[Transform3D], shadows: bool) -> void:
	var scene: Node = (load(NTStyle.LOOK + "env/Models/SM_%s.glb" % model) as PackedScene).instantiate()
	for part: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
		var many := MultiMesh.new()
		many.transform_format = MultiMesh.TRANSFORM_3D
		many.mesh = part.mesh
		many.instance_count = spots.size()
		for i in spots.size():
			many.set_instance_transform(i, spots[i] * part.transform)
		var node := MultiMeshInstance3D.new()
		node.multimesh = many
		if not shadows:
			node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_stage.add_child(node)
		if style > 0:
			NTStyle.apply(node, style)
		else:
			var painter := NTLook.new()
			many.mesh = part.mesh.duplicate()
			for s in many.mesh.get_surface_count():
				many.mesh.surface_set_material(s, painter._painted(many.mesh.surface_get_material(s)))
			painter.free()
	scene.free()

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
	node.material_override = NTStyle.surface(style, 3, {"plain": look.smoke})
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
	node.material_override = NTStyle.material(HERE + "shaders/st_wisp.gdshader", look.wisp)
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
		get_window().title = "Train styles  |  %d frames a second  |  %d: %s  |  0 to 6 style, G game camera, B snow, F frame" % [Engine.get_frames_per_second(), style, NTStyle.looks()[style].name]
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
	elif key == KEY_B:
		snowy = not snowy
		show_style(style)
	elif key == KEY_G:
		game_camera = not game_camera
		_view()
	elif key == KEY_F:
		_frame_on = not _frame_on
		_view()
