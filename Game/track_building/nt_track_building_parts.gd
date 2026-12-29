class_name NTTrackBuildingParts
extends RefCounted
## Turns the pieces of a block of track into pieces that build themselves, and back.
##
## The building pieces have the same shape and paint. Their shader adds track_build.gdshaderinc to the shader they had, so a change
## to the paint shows here too, and a finished piece looks the same with both.

const MOVES := "res://track_building/track_build.gdshaderinc"
const FLASH: Shader = preload("res://track_building/track_flash.gdshader")
const FLASHES := "Flashes"
## Tells the shader what a piece is. The order is the one in track_build.gdshaderinc.
const KINDS: Array[String] = ["Track_Sleeper", "Track_Rail", "Track_Joint", "Track_Rod", "Track_Bed"]
## No side of a spike is longer than this, in meters. All other separate parts of a sleeper are longer.
const SPIKE_SIZE := 0.1

## The building mesh for each finished mesh, and the other way around.
var _building: Dictionary[Mesh, Mesh] = {}
var _finished: Dictionary[Mesh, Mesh] = {}
var _materials: Array[ShaderMaterial] = []
var _shaders: Dictionary[Shader, Shader] = {}
var _flash_mesh: ArrayMesh


## Gives the shaders the progress of all rows and the look from the settings.
func update(progress: Texture2D, settings: NTTrackBuildingSettings) -> void:
	for material in _materials:
		material.set_shader_parameter("nt_rows", progress)
		material.set_shader_parameter("nt_light_color", settings.light)
		material.set_shader_parameter("nt_light_strength", settings.light_strength)
		material.set_shader_parameter("nt_drop_height", settings.drop_height)
		material.set_shader_parameter("nt_spike_size", settings.spike_size)


func start_work(block: Node3D, cull_margin: float) -> void:
	if block.has_node(FLASHES):
		return
	var places: Array[Transform3D] = []
	var marks := PackedColorArray()
	for piece: MultiMeshInstance3D in block.get_children():
		var pieces := piece.multimesh
		pieces.mesh = _get_building_mesh(pieces.mesh, String(piece.name))
		piece.extra_cull_margin = cull_margin
		if String(piece.name).begins_with(KINDS[0]):
			for index in pieces.instance_count:
				places.append(pieces.get_instance_transform(index))
				marks.append(pieces.get_instance_custom_data(index))
	var multimesh := MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.use_custom_data = true
	multimesh.mesh = _get_flash_mesh()
	multimesh.instance_count = places.size()
	for index in places.size():
		multimesh.set_instance_transform(index, places[index])
		multimesh.set_instance_custom_data(index, marks[index])
	var flashes := MultiMeshInstance3D.new()
	flashes.name = FLASHES
	flashes.multimesh = multimesh
	flashes.extra_cull_margin = cull_margin
	flashes.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	block.add_child(flashes)


func end_work(block: Node3D) -> void:
	if not block.has_node(FLASHES):
		return
	block.get_node(FLASHES).free()
	for piece: MultiMeshInstance3D in block.get_children():
		piece.multimesh.mesh = _finished[piece.multimesh.mesh]
		piece.extra_cull_margin = 0.0


func _get_building_mesh(mesh: Mesh, part: String) -> Mesh:
	if not _building.has(mesh):
		var kind := KINDS.find_custom(func(start: String) -> bool: return part.begins_with(start))
		var arrays := mesh.surface_get_arrays(0)
		arrays[Mesh.ARRAY_CUSTOM0] = _mark_loose_parts(arrays, KINDS[kind])
		var copy := ArrayMesh.new()
		copy.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, [], {}, Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
		var material := mesh.surface_get_material(0).duplicate() as ShaderMaterial
		material.shader = _get_building_shader(material.shader)
		material.set_shader_parameter("nt_part", kind)
		_materials.append(material)
		copy.surface_set_material(0, material)
		_building[mesh] = copy
		_finished[copy] = mesh
	return _building[mesh]


## Adds the moves to the end of the vertex and fragment functions of a shader.
func _get_building_shader(paint: Shader) -> Shader:
	if not _shaders.has(paint):
		var code := paint.code
		# The new shader has no folder of its own to look for these files in.
		code = code.replace("#include \"", "#include \"%s/" % paint.resource_path.get_base_dir()).replace("%s/res://" % paint.resource_path.get_base_dir(), "res://")
		code = _add_to_function(code, "vertex", "NT_BUILD_VERTEX")
		code = _add_to_function(code, "fragment", "NT_BUILD_FRAGMENT")
		var start := code.find(";", code.find("shader_type")) + 1
		# render_mode has to stay in front of everything else.
		if code.contains("render_mode"):
			start = code.find(";", code.find("render_mode")) + 1
		var shader := Shader.new()
		shader.code = code.insert(start, "\n#include \"%s\"\n" % MOVES)
		_shaders[paint] = shader
	return _shaders[paint]


static func _add_to_function(code: String, function: String, line: String) -> String:
	var header := RegEx.create_from_string("void\\s+%s\\s*\\(\\s*\\)\\s*\\{" % function).search(code)
	if header == null:
		return code + "\nvoid %s() {\n\t%s\n}\n" % [function, line]
	var depth := 1
	var at := header.get_end()
	while depth > 0 and at < code.length():
		depth += int(code[at] == "{") - int(code[at] == "}")
		at += 1
	return code.insert(at - 1, "\n\t%s\n" % line)


## Returns four numbers for every point: the kind of loose part (0 none, 1 spike, 2 stone), a number to tell them apart, and its middle in X and Z.
## Spikes and stones are part of a larger mesh, but none of their points touch the rest of it.
func _mark_loose_parts(arrays: Array, kind: String) -> PackedFloat32Array:
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var marks := PackedFloat32Array()
	marks.resize(points.size() * 4)
	if kind != "Track_Sleeper" and kind != "Track_Bed":
		return marks
	var boxes := _find_loose_parts(points, arrays[Mesh.ARRAY_INDEX])
	var bed := AABB()
	for box: AABB in (boxes[1] as Dictionary).values():
		bed = box if box.size.x > bed.size.x else bed
	for index in points.size():
		var box: AABB = boxes[1][boxes[0][index]]
		var middle := box.get_center()
		if kind == "Track_Sleeper":
			if box.get_longest_axis_size() > SPIKE_SIZE:
				continue
			# The neck and the head are two parts, but they are on the same side of the same rail.
			var rail := signf(middle.x)
			var side := signf(absf(middle.x) - 0.5 * NTTrack.RAIL_GAUGE)
			marks[index * 4] = 1.0
			marks[index * 4 + 1] = float(rail > 0.0) * 2.0 + float(side > 0.0)
		elif box == bed:
			continue
		else:
			marks[index * 4] = 2.0
			marks[index * 4 + 1] = fposmod(middle.x * 7.31 + middle.z * 3.77, 1.0)
		marks[index * 4 + 2] = middle.x
		marks[index * 4 + 3] = middle.z
	return marks


## Returns the loose part each point belongs to, and the box around each loose part.
static func _find_loose_parts(points: PackedVector3Array, indices: PackedInt32Array) -> Array:
	# Points in the same place are the same corner, also where the paint has a seam.
	var corners: Dictionary[Vector3i, int] = {}
	var corner_of := PackedInt32Array()
	for point in points:
		var key := Vector3i((point * 2000.0).round())
		if not corners.has(key):
			corners[key] = corners.size()
		corner_of.append(corners[key])
	var group := PackedInt32Array(range(corners.size()))
	for index in range(0, indices.size(), 3):
		var first := _find_group(group, corner_of[indices[index]])
		for other in [1, 2]:
			group[_find_group(group, corner_of[indices[index + other]])] = first
	var part_of := PackedInt32Array()
	var boxes: Dictionary[int, AABB] = {}
	for index in points.size():
		var part := _find_group(group, corner_of[index])
		part_of.append(part)
		boxes[part] = boxes[part].expand(points[index]) if boxes.has(part) else AABB(points[index], Vector3.ZERO)
	return [part_of, boxes]


static func _find_group(group: PackedInt32Array, corner: int) -> int:
	while group[corner] != corner:
		corner = group[corner]
	return corner


## A flash and four sparks for each spike of a sleeper, and a puff of dust. The shader places them.
func _get_flash_mesh() -> ArrayMesh:
	if _flash_mesh != null:
		return _flash_mesh
	var points := PackedVector3Array()
	var pictures := PackedVector2Array()
	var marks := PackedFloat32Array()
	var add_square := func(kind: float, number: float, at: Vector2) -> void:
		for corner: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, -1), Vector2(1, 1), Vector2(-1, 1)]:
			points.append(Vector3(at.x, -0.06, at.y))
			pictures.append(corner)
			marks.append_array([kind, number, 0.0, 0.0])
	for spike in 4:
		var rail := 1.0 if spike >= 2 else -1.0
		var side := 1.0 if spike % 2 == 1 else -1.0
		var at := Vector2(rail * (0.5 * NTTrack.RAIL_GAUGE + side * 0.16), 0.0)
		add_square.call(0.0, spike, at)
		for spark in 4:
			add_square.call(1.0 + spark, spike, at)
	add_square.call(5.0, 0.0, Vector2(-0.8, 0.0))
	add_square.call(5.0, 1.0, Vector2(0.8, 0.0))
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_TEX_UV] = pictures
	arrays[Mesh.ARRAY_CUSTOM0] = marks
	_flash_mesh = ArrayMesh.new()
	_flash_mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, [], {}, Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
	var material := ShaderMaterial.new()
	material.shader = FLASH
	_materials.append(material)
	_flash_mesh.surface_set_material(0, material)
	return _flash_mesh
