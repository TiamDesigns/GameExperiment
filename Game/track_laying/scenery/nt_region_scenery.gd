class_name NTRegionScenery
extends Node3D
## The land in 3D, made from the same map the player lays track on. Only the part around the train exists.
## Plain shapes stand in until the finished environment models are used.

const CHUNK := 100.0
const DETAIL := 5.0
const GROUND_Y := -0.24
## The land is level this close to the track, and back to its own height a little further out.
const LEVEL_TO := 13.0
const BLEND_TO := 27.0
const CANYON_DEPTH := 13.0
const ROCK_HEIGHT := 15.0
const FOG_PUFFS := 220

const COLORS: Array[Color] = [Color(0.60, 0.47, 0.33), Color(0.69, 0.55, 0.35), Color(0.47, 0.30, 0.25), Color(0.36, 0.22, 0.21), Color(0.22, 0.36, 0.40), Color(0.40, 0.43, 0.26), Color(0.56, 0.41, 0.27), Color(0.38, 0.24, 0.21)]
## The last color, for steep faces of any kind.
const CLIFF := 7
const WATER := Color(0.18, 0.43, 0.48)
## The train rides on two tracks beside each other, so each has its own line of beams and posts.
const TRACK_FROM_MIDDLE := 4.2
const TIMBER := Color(0.36, 0.24, 0.15)
const LAMP := Color(1.0, 0.82, 0.45)

var run: NTTrackRun

var _chunks: Dictionary[Vector2i, Node3D] = {}
var _dirty: Array[Vector2i] = []
## The number of track points the land is already level for.
var _last_leveled := 0
var _track_distance: Dictionary[Vector2i, float] = {}
var _land_material := ShaderMaterial.new()
var _fog := MultiMeshInstance3D.new()


func _ready() -> void:
	_land_material.shader = preload("res://track_laying/scenery/ground.gdshader")
	_land_material.set_shader_parameter("colors", PackedColorArray(COLORS))
	var puff := SphereMesh.new()
	puff.radius = 1.0
	puff.height = 2.0
	puff.radial_segments = 10
	puff.rings = 5
	var dark := StandardMaterial3D.new()
	dark.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	dark.vertex_color_use_as_albedo = true
	var puffs := MultiMesh.new()
	puffs.transform_format = MultiMesh.TRANSFORM_3D
	puffs.use_colors = true
	puffs.mesh = puff
	puffs.instance_count = FOG_PUFFS
	_fog.multimesh = puffs
	_fog.material_override = dark
	_fog.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_fog.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	add_child(_fog)


func start_trip(new_run: NTTrackRun) -> void:
	run = new_run
	for chunk in _chunks.values():
		chunk.queue_free()
	_chunks.clear()
	_dirty.clear()
	_track_distance.clear()
	_level_track(0)
	run.plan.extended.connect(func(_length: float) -> void: _level_track(_last_leveled))
	run.plan.shortened.connect(_on_shortened)


## Builds what is near a place and removes what is far. Call it on every frame; it does one piece of land at a time.
func show_around(center: Vector3, reach: float, everything := false) -> void:
	if run == null:
		return
	var at := Vector2(center.x, center.z)
	var low := Vector2i(((at - Vector2.ONE * reach) / CHUNK).floor())
	var high := Vector2i(((at + Vector2.ONE * reach) / CHUNK).floor())
	var wanted := _dirty.duplicate()
	for row in range(low.y, high.y + 1):
		for column in range(low.x, high.x + 1):
			if not _chunks.has(Vector2i(column, row)):
				wanted.append(Vector2i(column, row))
	wanted.sort_custom(func(a: Vector2i, b: Vector2i) -> bool: return _get_middle(a).distance_to(at) < _get_middle(b).distance_to(at))
	for index in wanted.size() if everything else mini(1, wanted.size()):
		_build(wanted[index])
	for key: Vector2i in _chunks.keys():
		if _get_middle(key).distance_to(at) > reach + CHUNK * 2.0:
			_chunks[key].queue_free()
			_chunks.erase(key)
	_place_fog(at)


func _get_middle(key: Vector2i) -> Vector2:
	return (Vector2(key) + Vector2.ONE * 0.5) * CHUNK



func _level_track(first: int) -> void:
	var reach := ceili(BLEND_TO / DETAIL)
	for index in range(first, run.plan.points.size()):
		var at := run.plan.points[index]
		var middle := Vector2i((at / DETAIL).round())
		for row in range(-reach, reach + 1):
			for column in range(-reach, reach + 1):
				var key := middle + Vector2i(column, row)
				_track_distance[key] = minf(_track_distance.get(key, INF), (Vector2(key) * DETAIL).distance_to(at))
		for corner: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(-1, 1), Vector2(1, 1)]:
			var chunk := Vector2i(((at + corner * BLEND_TO) / CHUNK).floor())
			if _chunks.has(chunk) and chunk not in _dirty:
				_dirty.append(chunk)
	_last_leveled = run.plan.points.size()


func _on_shortened(_length: float) -> void:
	_track_distance.clear()
	_level_track(0)
	_dirty.assign(_chunks.keys())


func _get_track_distance(at: Vector2) -> float:
	return _track_distance.get(Vector2i((at / DETAIL).round()), INF)


func _get_height(at: Vector2) -> float:
	var height := 0.0
	match run.region.get_ground(at):
		NTRegionMap.Ground.ROCK:
			height = 2.5 + floorf(run.region.get_height(at) * 5.0) / 5.0 * ROCK_HEIGHT
		NTRegionMap.Ground.CANYON:
			return -CANYON_DEPTH + 1.5 * sin(at.x * 0.31 + at.y * 0.17)
		NTRegionMap.Ground.WATER:
			return -2.2
		NTRegionMap.Ground.HILLS:
			height = run.region.get_climb_height(at)
		NTRegionMap.Ground.DUNES:
			height = 1.1 + 1.1 * sin(at.x * 0.09 + 2.0 * sin(at.y * 0.021))
		_:
			height = 0.35 * sin(at.x * 0.13) * sin(at.y * 0.11)
	return GROUND_Y + height * smoothstep(LEVEL_TO, BLEND_TO, _get_track_distance(at))


func _build(key: Vector2i) -> void:
	_dirty.erase(key)
	if _chunks.has(key):
		_chunks[key].queue_free()
	var chunk := Node3D.new()
	chunk.position = Vector3(key.x * CHUNK, 0.0, key.y * CHUNK)
	add_child(chunk)
	_chunks[key] = chunk
	_build_land(chunk, key)
	_build_bridges(chunk, key)
	_scatter(chunk, key)
	for site in run.region.sites:
		if Vector2i((site.at / CHUNK).floor()) == key:
			_build_site(chunk, site)
	if Vector2i((run.region.town / CHUNK).floor()) == key:
		_build_town(chunk)


func _build_land(chunk: Node3D, key: Vector2i) -> void:
	var count := roundi(CHUNK / DETAIL)
	var corner := Vector2(key) * CHUNK
	var heights := PackedFloat32Array()
	for row in count + 1:
		for column in count + 1:
			heights.append(_get_height(corner + Vector2(column, row) * DETAIL))
	var vertices := PackedVector3Array()
	var normals := PackedVector3Array()
	var looks := PackedVector2Array()
	var has_water := false
	for row in count:
		for column in count:
			var a := Vector3(column * DETAIL, heights[row * (count + 1) + column], row * DETAIL)
			var b := Vector3((column + 1) * DETAIL, heights[row * (count + 1) + column + 1], row * DETAIL)
			var c := Vector3(column * DETAIL, heights[(row + 1) * (count + 1) + column], (row + 1) * DETAIL)
			var d := Vector3((column + 1) * DETAIL, heights[(row + 1) * (count + 1) + column + 1], (row + 1) * DETAIL)
			var at := corner + (Vector2(column, row) + Vector2.ONE * 0.5) * DETAIL
			var ground := run.region.get_ground(at)
			has_water = has_water or ground == NTRegionMap.Ground.WATER
			var shade := 1.0 - 0.025 * (hash(Vector2i(at)) % 3)
			for triangle: Array in [[a, b, c], [b, d, c]]:
				var normal: Vector3 = (triangle[2] - triangle[0]).cross(triangle[1] - triangle[0]).normalized()
				var steep := normal.y < 0.75
				for vertex: Vector3 in triangle:
					vertices.append(vertex)
					normals.append(normal)
					looks.append(Vector2(CLIFF if steep else ground, shade))
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = vertices
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_TEX_UV] = looks
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var land := MeshInstance3D.new()
	land.mesh = mesh
	land.material_override = _land_material
	chunk.add_child(land)
	if has_water:
		var plane := BoxMesh.new()
		plane.size = Vector3(CHUNK, 0.1, CHUNK)
		NTLook.add_mesh(chunk, plane, Vector3(CHUNK * 0.5, -1.3, CHUNK * 0.5), WATER, 0.0)


func _build_bridges(chunk: Node3D, key: Vector2i) -> void:
	var posts: Array[Transform3D] = []
	var beams: Array[Transform3D] = []
	for index in range(1, run.plan.points.size()):
		var at := run.plan.points[index]
		var ground := run.region.get_ground(at)
		if Vector2i((at / CHUNK).floor()) != key or (ground != NTRegionMap.Ground.CANYON and ground != NTRegionMap.Ground.WATER):
			continue
		var along := at - run.plan.points[index - 1]
		var frame := Transform3D(NTTrack.basis_along(Vector3(along.x, 0.0, along.y)), Vector3(at.x - key.x * CHUNK, 0.0, at.y - key.y * CHUNK))
		for side: float in [-TRACK_FROM_MIDDLE, TRACK_FROM_MIDDLE]:
			beams.append(frame.translated_local(Vector3(-2.5, -0.55, side)))
			if index % 2 == 0:
				posts.append(frame.translated_local(Vector3(0.0, -CANYON_DEPTH * 0.5 - 0.8, side)))
	_add_many(chunk, _box(Vector3(5.6, 0.6, 2.9)), beams, TIMBER)
	_add_many(chunk, _box(Vector3(0.9, CANYON_DEPTH, 1.6)), posts, TIMBER.darkened(0.15))


func _scatter(chunk: Node3D, key: Vector2i) -> void:
	var random := RandomNumberGenerator.new()
	random.seed = hash([run.region.map_seed, key])
	var stones: Array[Transform3D] = []
	var trunks: Array[Transform3D] = []
	var arms: Array[Transform3D] = []
	var palms: Array[Transform3D] = []
	var leaves: Array[Transform3D] = []
	var tufts: Array[Transform3D] = []
	for index in 34:
		var local := Vector2(random.randf(), random.randf()) * CHUNK
		var at := Vector2(key) * CHUNK + local
		var turn := random.randf_range(0.0, TAU)
		var size := random.randf_range(0.7, 1.4)
		if _get_track_distance(at) < LEVEL_TO or at.distance_to(run.region.town) < 80.0:
			continue
		var frame := Transform3D(Basis(Vector3.UP, turn).scaled(Vector3.ONE * size), Vector3(local.x, _get_height(at), local.y))
		match run.region.get_ground(at):
			NTRegionMap.Ground.FLATS, NTRegionMap.Ground.HILLS:
				if index % 3 == 0:
					trunks.append(frame.translated_local(Vector3(0.0, 1.5, 0.0)))
					arms.append(frame.translated_local(Vector3(0.75, 1.9, 0.0)))
				elif index % 3 == 1:
					tufts.append(frame.translated_local(Vector3(0.0, 0.3, 0.0)))
				else:
					stones.append(frame.translated_local(Vector3(0.0, 0.3, 0.0)))
			NTRegionMap.Ground.ROCK:
				stones.append(frame.scaled_local(Vector3.ONE * 1.9))
			NTRegionMap.Ground.OASIS:
				if index % 2 == 0:
					palms.append(frame.translated_local(Vector3(0.0, 2.2, 0.0)))
					leaves.append(frame.translated_local(Vector3(0.0, 4.6, 0.0)))
				else:
					tufts.append(frame.translated_local(Vector3(0.0, 0.3, 0.0)))
	var stone := SphereMesh.new()
	stone.radial_segments = 6
	stone.rings = 3
	stone.radius = 0.9
	stone.height = 1.3
	_add_many(chunk, stone, stones, Color(0.62, 0.42, 0.34))
	_add_many(chunk, _tube(0.34, 0.4, 3.2), trunks, Color(0.33, 0.50, 0.33))
	_add_many(chunk, _tube(0.22, 0.22, 1.5), arms, Color(0.33, 0.50, 0.33))
	_add_many(chunk, _tube(0.16, 0.26, 4.6), palms, TIMBER)
	_add_many(chunk, _tube(0.1, 2.1, 1.3), leaves, Color(0.30, 0.50, 0.28))
	_add_many(chunk, _tube(0.05, 0.45, 0.8), tufts, Color(0.60, 0.58, 0.30))


## Places stand beside the track, never on it.
func _build_site(chunk: Node3D, site: NTRegionSite) -> void:
	var at := site.at
	for try in 8:
		if _get_track_distance(at) > 18.0:
			break
		at += Vector2(0.0, 7.0)
	var place := Node3D.new()
	place.position = Vector3(at.x, _get_height(at), at.y) - chunk.position
	chunk.add_child(place)
	match site.kind:
		NTRegionSite.Kind.NEST:
			for index in 9:
				var spike := NTLook.add_mesh(place, _tube(0.0, 0.8, 4.0 + index % 3 * 1.5), Vector3(cos(index * 0.7), 0.0, sin(index * 0.7)) * 3.6 + Vector3.UP * 1.6, Color(0.24, 0.13, 0.28))
				spike.rotation = Vector3(sin(index * 0.7) * 0.4, 0.0, -cos(index * 0.7) * 0.4)
			NTLook.add_mesh(place, _ball(1.7), Vector3.UP * 0.8, Color(0.74, 0.20, 0.24))
		NTRegionSite.Kind.AMBUSH:
			for index in 4:
				NTLook.add_box(place, Vector3(index * 2.4 - 3.6, 0.8, index % 2 * 1.5), Vector3(1.9, 1.6, 1.0), Color(0.40, 0.26, 0.22))
				NTLook.add_box(place, Vector3(index * 2.4 - 3.6, 2.2, index % 2 * 1.5), Vector3(0.12, 2.6, 0.12), Color(0.6, 0.15, 0.13))
		NTRegionSite.Kind.SURVIVORS:
			for index in 3:
				NTLook.add_mesh(place, _tube(0.1, 1.9, 2.4), Vector3(index * 4.4 - 4.4, 1.2, index % 2 * 2.5), Color(0.80, 0.70, 0.52))
			NTLook.add_mesh(place, _ball(0.55), Vector3(-2.0, 0.4, 4.0), LAMP)
		NTRegionSite.Kind.COAL:
			for index in 6:
				NTLook.add_mesh(place, _ball(1.0 + index % 3 * 0.5), Vector3(cos(index * 1.1) * 2.4, 0.5, sin(index * 1.1) * 2.0), Color(0.12, 0.11, 0.15))
		NTRegionSite.Kind.RAILS:
			for index in 6:
				@warning_ignore("integer_division")
				NTLook.add_box(place, Vector3(0.0, 0.3 + index / 3 * 0.35, index % 3 * 0.8 - 0.8), Vector3(7.0, 0.25, 0.3), Color(0.55, 0.57, 0.63))
		NTRegionSite.Kind.LOOKOUT:
			NTLook.add_box(place, Vector3(0.0, 4.5, 0.0), Vector3(2.4, 9.0, 2.4), Color(0.58, 0.50, 0.44))
			NTLook.add_box(place, Vector3(0.0, 9.6, 0.0), Vector3(3.8, 1.2, 3.8), TIMBER)
			NTLook.add_mesh(place, _ball(0.8), Vector3(0.0, 11.0, 0.0), LAMP)
		NTRegionSite.Kind.RUIN:
			for index in 5:
				var height := 2.0 + index * 7 % 5
				NTLook.add_mesh(place, _tube(0.55, 0.65, height), Vector3(index * 2.4 - 4.8, height * 0.5, index % 2 * 3.0), Color(0.72, 0.66, 0.58))


func _build_town(chunk: Node3D) -> void:
	var middle := Vector3(run.region.town.x, 0.0, run.region.town.y) - chunk.position
	for index in 24:
		var angle := index * TAU / 7.0 + (0.4 if index > 6 else 0.0) if index < 14 else index * TAU / 10.0
		var out := 26.0 if index < 7 else (46.0 if index < 14 else 70.0)
		var at := run.region.town + Vector2.from_angle(angle) * out
		if _get_track_distance(at) < 16.0:
			continue
		var house := Node3D.new()
		house.position = middle + Vector3(cos(angle) * out, GROUND_Y, sin(angle) * out)
		house.rotation.y = -angle
		chunk.add_child(house)
		NTLook.add_box(house, Vector3(0.0, 2.4, 0.0), Vector3(6.0, 4.8, 7.0), Color(0.74, 0.62, 0.50))
		NTLook.add_box(house, Vector3(0.0, 5.3, 0.0), Vector3(7.0, 1.2, 8.0), Color(0.34, 0.42, 0.52))
		for side: float in [-1.0, 1.0]:
			NTLook.add_box(house, Vector3(-3.05, 2.6, side * 1.8), Vector3(0.1, 1.4, 1.2), LAMP, 0.0)
	if _get_track_distance(run.region.town) > 14.0:
		NTLook.add_box(chunk, middle + Vector3.UP * 7.0, Vector3(4.0, 14.0, 4.0), Color(0.64, 0.56, 0.50))
		NTLook.add_mesh(chunk, _ball(2.2), middle + Vector3.UP * 16.0, LAMP)


## Heaps of dark puffs along the edge of the fog, near the camera only.
func _place_fog(center: Vector2) -> void:
	_fog.visible = run.fog_x > center.x - 170.0
	if not _fog.visible:
		return
	var time := Time.get_ticks_msec() / 1000.0
	for index in FOG_PUFFS:
		var seed_1 := fposmod(index * 0.6180, 1.0)
		var seed_2 := fposmod(index * 0.7549, 1.0)
		var z := snappedf(center.y, 1.0) + (seed_1 - 0.5) * 230.0
		var x := run.fog_x - 4.0 - seed_2 * seed_2 * 95.0 + 3.0 * sin(time * 0.6 + index)
		var size := 6.0 + 9.0 * fposmod(index * 0.417, 1.0) + sin(time * 0.8 + index * 2.0)
		var y := 2.0 + (run.fog_x - x) * 0.12 * fposmod(index * 0.291, 1.0)
		_fog.multimesh.set_instance_transform(index, Transform3D(Basis().scaled(Vector3(size, size * 0.75, size)), Vector3(x, y, z)))
		_fog.multimesh.set_instance_color(index, Color(0.07, 0.05, 0.10).lerp(Color(0.20, 0.13, 0.27), fposmod(index * 0.533, 1.0) * (1.0 - seed_2)))


func _add_many(parent: Node3D, mesh: Mesh, places: Array[Transform3D], color: Color) -> void:
	if places.is_empty():
		return
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.mesh = mesh
	many.instance_count = places.size()
	for index in places.size():
		many.set_instance_transform(index, places[index])
	var instance := MultiMeshInstance3D.new()
	instance.multimesh = many
	instance.material_override = NTLook.material(color)
	parent.add_child(instance)


func _box(size: Vector3) -> BoxMesh:
	var mesh := BoxMesh.new()
	mesh.size = size
	return mesh


func _tube(top: float, bottom: float, height: float) -> CylinderMesh:
	var mesh := CylinderMesh.new()
	mesh.top_radius = top
	mesh.bottom_radius = bottom
	mesh.height = height
	mesh.radial_segments = 8
	mesh.rings = 1
	return mesh


func _ball(radius: float) -> SphereMesh:
	var mesh := SphereMesh.new()
	mesh.radius = radius
	mesh.height = radius * 2.0
	mesh.radial_segments = 10
	mesh.rings = 6
	return mesh
