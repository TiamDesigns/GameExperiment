class_name NTTripScenery
extends NTRegionScenery
## The land of the whole-trip level: the same map as NTRegionScenery, with real hills, finished models, solid ground, monsters and the arrival town.

const LAND: Shader = preload("res://levels/trip/trip_land.gdshader")
const YURT: PackedScene = preload("res://train_look/models/House_Yurt.tscn")
const FOG: Shader = preload("res://levels/trip/trip_fog.gdshader")
const FOG_BANK := "res://effects/fx/fog_rolling_bank.efkefc"
const WATER_BELOW := 1.1
const POND_DEPTH := 2.2
## The land blends into the town's ground over this many meters.
const TOWN_BLEND := 45.0
## The ground is level this close to a place, and as wild as elsewhere from the second distance on.
const SITE_LEVEL_TO := 12.0
const SITE_BLEND_TO := 28.0
## Grass further from the camera than this isn't drawn.
const GRASS_SEEN_FROM := 85.0
const GRASS_PER_CHUNK := 1500
## Fog banks stand side by side along the front of the fog, this far apart in meters.
const FOG_BANKS := 5
const FOG_BANK_WIDTH := 24.0

## The colors of the ground by kind, at night, in the order of NTRegionMap.Ground.
const NIGHT: Array[Color] = [Color("425639"), Color("8a7c62"), Color("5e6169"), Color("4c3f3b"), Color("33474c"), Color("3a5a34"), Color("4a6240")]

## What grows and lies on each kind of ground: a model, how many tries in one square of 100 meters, and the smallest and biggest size.
const PLANTS: Dictionary[NTRegionMap.Ground, Array] = {
	NTRegionMap.Ground.FLATS: [["Tree_Oak", 3, 0.8, 1.2], ["Tree_Birch", 2, 0.8, 1.2], ["Plant_Bush", 6, 0.7, 1.3], ["Plant_Wildflowers", 14, 0.8, 1.4], ["Plant_Tussock", 14, 0.8, 1.4], ["Rock_BoulderGroup", 2, 0.5, 0.9]],
	NTRegionMap.Ground.HILLS: [["Tree_Spruce", 9, 0.7, 1.2], ["Tree_SpruceYoung", 6, 0.8, 1.3], ["Rock_BoulderMossy", 4, 0.6, 1.2], ["Plant_Fern", 10, 0.8, 1.4]],
	NTRegionMap.Ground.DUNES: [["Rock_Pebbles", 6, 0.8, 1.5], ["Tree_Dead", 2, 0.8, 1.2], ["Plant_EmberBush", 5, 0.8, 1.4]],
	NTRegionMap.Ground.ROCK: [["Rock_Field", 5, 0.8, 1.4], ["Rock_Boulder_B", 5, 0.8, 1.8], ["Rock_Tall", 2, 0.7, 1.1]],
	NTRegionMap.Ground.OASIS: [["Tree_SpikeWillow", 6, 0.8, 1.2], ["Plant_JungleUndergrowth", 8, 0.8, 1.3], ["Plant_CurlFern", 10, 0.8, 1.4]],
}

var town: NTTripTown
var kit: NTTripKit
var colors: Array[Color] = NIGHT.duplicate()
## Shows the monsters of a site. The level fills it in, because it knows the battles.
var add_monsters := Callable()

var _land := ShaderMaterial.new()
var _sea := StandardMaterial3D.new()
var _short_tuft: Mesh
var _tall_tuft: Mesh
var _backdrop := MeshInstance3D.new()
var _backdrop_paint := StandardMaterial3D.new()
var _banks: Array[Node3D] = []


func _ready() -> void:
	super()
	_land.shader = LAND
	var fog := ShaderMaterial.new()
	fog.shader = FOG
	_fog.material_override = fog
	_sea.albedo_color = Color(0.10, 0.22, 0.28)
	_sea.metallic_specular = 0.6
	_sea.roughness = 0.12
	var random := RandomNumberGenerator.new()
	random.seed = 11
	_short_tuft = _make_tuft(random, 9, 0.22, 0.50, 0.24, 0.05)
	_tall_tuft = _make_tuft(random, 11, 0.50, 0.95, 0.26, 0.06)
	_build_backdrop()
	if ClassDB.class_exists("EffekseerEmitter3D"):
		for index in FOG_BANKS:
			var bank: Node3D = ClassDB.instantiate("EffekseerEmitter3D")
			bank.set("effect", load(FOG_BANK))
			bank.set("autoplay", true)
			bank.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
			bank.visible = false
			add_child(bank)
			_banks.append(bank)


## Uses new ground colors, in the order of NTRegionMap.Ground, and builds the land again.
func paint_land(new_colors: Array[Color]) -> void:
	colors = new_colors
	_land.set_shader_parameter("cliff", colors[NTRegionMap.Ground.ROCK].darkened(0.1))
	_backdrop_paint.albedo_color = colors[NTRegionMap.Ground.FLATS]
	town.meet_land(colors[NTRegionMap.Ground.FLATS])
	_dirty.assign(_chunks.keys())


func show_around(center: Vector3, reach: float, everything := false) -> void:
	super(center, reach, everything)
	if run != null:
		_backdrop.position = Vector3(center.x, _get_lift(Vector2(center.x, center.z)) - 3.0, center.z)


func _get_lift(at: Vector2) -> float:
	return (run as NTTripRun).climb.get_height(at)


func _get_height(at: Vector2) -> float:
	var ground := run.region.get_ground(at)
	var lift := _get_lift(at)
	if ground == NTRegionMap.Ground.CANYON:
		return lift - CANYON_DEPTH + 1.5 * sin(at.x * 0.31 + at.y * 0.17)
	var wet := _get_wet_share(at)
	if wet > 0.8:
		return lift - POND_DEPTH
	var height := 0.45 * sin(at.x * 0.13) * sin(at.y * 0.11)
	if ground == NTRegionMap.Ground.ROCK:
		height = 2.5 + floorf(run.region.get_height(at) * 5.0) / 5.0 * ROCK_HEIGHT
	elif ground == NTRegionMap.Ground.DUNES:
		height = 1.1 + 1.1 * sin(at.x * 0.09 + 2.0 * sin(at.y * 0.021))
	height *= smoothstep(LEVEL_TO, BLEND_TO, _get_track_distance(at))
	# Places stand on level ground, so no house or ramp sinks into a slope.
	for site in run.region.sites:
		height *= smoothstep(SITE_LEVEL_TO, SITE_BLEND_TO, at.distance_to(site.at))
	height += GROUND_Y + lift
	height = lerpf(height, lift - POND_DEPTH, smoothstep(0.2, 0.8, wet))
	var from_town := at - run.region.town
	var distance := NTTripTown.get_distance(from_town)
	if distance < TOWN_BLEND:
		height = lerpf(town.get_height(from_town), height, smoothstep(0.0, TOWN_BLEND, distance))
		if distance < 0.0:
			# The last strip under the town's own ground hides the seam.
			height -= 0.4
	return height


## Returns how much of the ground around a place is water, from 0 to 1. The map is made of squares, and this gives a pond a round shore.
func _get_wet_share(at: Vector2) -> float:
	var bent := at + 3.0 * Vector2(sin(at.y * 0.23), sin(at.x * 0.19))
	var cell := bent / NTRegionMap.CELL - Vector2.ONE * 0.5
	var low := cell.floor()
	var part := cell - low
	var share := 0.0
	for corner: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(0, 1), Vector2(1, 1)]:
		if run.region.get_ground((low + corner + Vector2.ONE * 0.5) * NTRegionMap.CELL) == NTRegionMap.Ground.WATER:
			share += lerpf(1.0 - part.x, part.x, corner.x) * lerpf(1.0 - part.y, part.y, corner.y)
	return share


## Whether the land at a place is there to be seen.
func has_land(at: Vector2) -> bool:
	return _chunks.has(Vector2i((at / CHUNK).floor()))


func _build_land(chunk: Node3D, key: Vector2i) -> void:
	var count := roundi(CHUNK / DETAIL)
	var corner := Vector2(key) * CHUNK
	# One more row on every side gives the corners at the edge the same light as in the next square.
	var wide := count + 3
	var heights := PackedFloat32Array()
	heights.resize(wide * wide)
	for row in wide:
		for column in wide:
			heights[row * wide + column] = _get_height(corner + Vector2(column - 1, row - 1) * DETAIL)
	var points := PackedVector3Array()
	var normals := PackedVector3Array()
	var tints := PackedColorArray()
	var has_water := false
	for row in count + 1:
		for column in count + 1:
			var at := (row + 1) * wide + column + 1
			points.append(Vector3(column * DETAIL, heights[at], row * DETAIL))
			normals.append(Vector3(heights[at - 1] - heights[at + 1], 2.0 * DETAIL, heights[at - wide] - heights[at + wide]).normalized())
			var place := corner + Vector2(column, row) * DETAIL
			var tint := Color.BLACK
			for side: Vector2 in [Vector2(-3, -3), Vector2(3, -3), Vector2(-3, 3), Vector2(3, 3)]:
				var ground := run.region.get_ground(place + side)
				has_water = has_water or ground == NTRegionMap.Ground.WATER
				tint += colors[ground].srgb_to_linear() * 0.25
			tints.append(tint)
	var corners := PackedInt32Array()
	for row in count:
		for column in count:
			var a := row * (count + 1) + column
			var middle := corner + (Vector2(column, row) + Vector2.ONE * 0.5) * DETAIL
			if NTTripTown.get_distance(middle - run.region.town) < -DETAIL * 1.5:
				continue
			corners.append_array([a, a + 1, a + count + 1, a + 1, a + count + 2, a + count + 1])
	if corners.is_empty():
		return
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_COLOR] = tints
	arrays[Mesh.ARRAY_INDEX] = corners
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var land := MeshInstance3D.new()
	land.mesh = mesh
	land.material_override = _land
	chunk.add_child(land)
	# Heroes run on it, and broken ice lands on it.
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	shape.shape = mesh.create_trimesh_shape()
	body.add_child(shape)
	chunk.add_child(body)
	if has_water:
		_build_water(chunk, corner)


## The water follows the lift of the land, so a pond in the hills isn't at the height of the plain.
func _build_water(chunk: Node3D, corner: Vector2) -> void:
	const STEP := 20.0
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for row in 5:
		for column in 5:
			for offset: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(0, 1), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)]:
				var local := (Vector2(column, row) + offset) * STEP
				tool.set_normal(Vector3.UP)
				tool.add_vertex(Vector3(local.x, _get_lift(corner + local) - WATER_BELOW, local.y))
	var water := MeshInstance3D.new()
	water.mesh = tool.commit()
	water.material_override = _sea
	water.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	chunk.add_child(water)


func _build_bridges(chunk: Node3D, key: Vector2i) -> void:
	var posts: Array[Transform3D] = []
	var beams: Array[Transform3D] = []
	for index in range(1, run.plan.points.size()):
		var at := run.plan.points[index]
		var ground := run.region.get_ground(at)
		if Vector2i((at / CHUNK).floor()) != key or (ground != NTRegionMap.Ground.CANYON and ground != NTRegionMap.Ground.WATER):
			continue
		var before := run.plan.points[index - 1]
		var along := Vector3(at.x - before.x, _get_lift(at) - _get_lift(before), at.y - before.y)
		var frame := Transform3D(NTTrack.basis_along(along), Vector3(at.x, _get_lift(at), at.y) - chunk.position)
		for side: float in [-TRACK_FROM_MIDDLE, TRACK_FROM_MIDDLE]:
			beams.append(frame.translated_local(Vector3(-2.5, -0.55, side)))
			if index % 2 == 0:
				posts.append(frame.translated_local(Vector3(0.0, -CANYON_DEPTH * 0.5 - 0.8, side)))
	_add_many(chunk, _box(Vector3(5.6, 0.6, 4.2)), beams, TIMBER.darkened(0.3))
	_add_many(chunk, _box(Vector3(0.9, CANYON_DEPTH, 1.6)), posts, TIMBER.darkened(0.4))


func _scatter(chunk: Node3D, key: Vector2i) -> void:
	var random := RandomNumberGenerator.new()
	random.seed = hash([run.region.map_seed, key])
	var places: Dictionary[String, Array] = {}
	for kind in PLANTS:
		for plant: Array in PLANTS[kind]:
			for index: int in plant[1]:
				var local := Vector2(random.randf(), random.randf()) * CHUNK
				var turn := random.randf_range(0.0, TAU)
				var size := random.randf_range(plant[2], plant[3])
				var at := Vector2(key) * CHUNK + local
				var is_tall := (plant[0] as String).begins_with("Tree") or (plant[0] as String).begins_with("Rock")
				if run.region.get_ground(at) != kind or not _is_free(at, 21.0 if is_tall else LEVEL_TO):
					continue
				if not places.has(plant[0]):
					places[plant[0]] = []
				# A little deeper than the ground, so nothing floats on a slope.
				places[plant[0]].append(Transform3D(Basis(Vector3.UP, turn).scaled(Vector3.ONE * size), Vector3(local.x, _get_height(at) - 0.12, local.y)))
	for model in places:
		var typed: Array[Transform3D] = []
		typed.assign(places[model])
		var is_small := model.begins_with("Plant") or model == "Rock_Pebbles"
		kit.add_many(chunk, model, typed, GRASS_SEEN_FROM * 1.4 if is_small else 0.0, not is_small)
	_grow_grass(chunk, key, random)


func _is_free(at: Vector2, from_track: float) -> bool:
	return _get_track_distance(at) >= from_track and NTTripTown.get_distance(at - run.region.town) > 2.0 and _get_wet_share(at) < 0.25


## Grows the same grass as TiamDesigns's meadow, thicker in patches.
func _grow_grass(chunk: Node3D, key: Vector2i, random: RandomNumberGenerator) -> void:
	const GREEN: Array[NTRegionMap.Ground] = [NTRegionMap.Ground.FLATS, NTRegionMap.Ground.HILLS, NTRegionMap.Ground.OASIS]
	var short: Array[Transform3D] = []
	var tall: Array[Transform3D] = []
	for index in GRASS_PER_CHUNK:
		var local := Vector2(random.randf(), random.randf()) * CHUNK
		var at := Vector2(key) * CHUNK + local
		var size := random.randf_range(0.8, 1.3)
		var turn := random.randf_range(0.0, TAU)
		var thick := 0.5 + 0.5 * sin(at.x * 0.11 + 1.7 * sin(at.y * 0.06)) * sin(at.y * 0.09 + 1.3 * sin(at.x * 0.05))
		# The grass gets as thick as the town's own, so its edge doesn't show.
		thick = maxf(thick, 1.0 - NTTripTown.get_distance(at - run.region.town) / TOWN_BLEND)
		if random.randf() > thick or run.region.get_ground(at) not in GREEN or not _is_free(at, 9.5):
			continue
		var place := Transform3D(Basis(Vector3.UP, turn).scaled(Vector3.ONE * size * 1.3), Vector3(local.x, _get_height(at) - 0.04, local.y))
		if thick > 0.72 and index % 2 == 0:
			tall.append(place)
		else:
			short.append(place)
	_add_grass(chunk, _short_tuft, short, town.short_grass)
	_add_grass(chunk, _tall_tuft, tall, town.tall_grass)


func _add_grass(chunk: Node3D, tuft: Mesh, places: Array[Transform3D], look: Material) -> void:
	if places.is_empty():
		return
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_colors = true
	many.mesh = tuft
	many.instance_count = places.size()
	for index in places.size():
		many.set_instance_transform(index, places[index])
		many.set_instance_color(index, Color(fposmod(index * 0.618034, 1.0), 0.0, 0.0))
	var grass := MultiMeshInstance3D.new()
	grass.multimesh = many
	grass.material_override = look
	grass.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	chunk.add_child(grass)


func _make_tuft(random: RandomNumberGenerator, blades: int, low: float, high: float, wide: float, blade: float) -> Mesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for index in blades:
		var angle := (index + random.randf()) * TAU / blades
		var out := Vector3(cos(angle), 0.0, sin(angle))
		var root := out * random.randf() * wide
		var side := Vector3(-sin(angle), 0.0, cos(angle)) * blade
		var tall := random.randf_range(low, high)
		var points: Array[Vector3] = [root - side, root + side, root + out * tall * 0.45 + Vector3.UP * tall]
		for corner in 3:
			tool.set_normal(Vector3.UP)
			tool.set_uv(Vector2(0.0, 1.0 if corner == 2 else 0.0))
			tool.add_vertex(points[corner])
	return tool.commit()


## Places stand beside the track, never on it.
func _build_site(chunk: Node3D, site: NTRegionSite) -> void:
	var at := site.at
	for step in 8:
		if _get_track_distance(at) > 21.0:
			break
		at += Vector2(0.0, 7.0)
	var place := Node3D.new()
	place.position = Vector3(at.x, _get_height(at), at.y) - chunk.position
	chunk.add_child(place)
	var middle := Transform3D.IDENTITY
	match site.kind:
		NTRegionSite.Kind.NEST:
			for index in 5:
				kit.add_one(place, "Rock_ArcaneCrystals", _on_ground(at, Vector2.from_angle(index * TAU / 5.0) * 7.5, index * 2.0))
			add_monsters.call(place, site, at)
		NTRegionSite.Kind.AMBUSH:
			for index in 3:
				kit.add_one(place, "Rock_Boulder_B", _on_ground(at, Vector2(index * 5.0 - 5.0, 5.5), index * 1.3, 1.5))
			add_monsters.call(place, site, at)
		NTRegionSite.Kind.SURVIVORS:
			for spot: Array in [[Vector2(-5.0, 0.0), 0.4], [Vector2(5.5, 2.0), -0.5]]:
				var yurt := YURT.instantiate() as Node3D
				yurt.transform = _on_ground(at, spot[0], spot[1])
				place.add_child(yurt)
			NTTripTown.add_people(place, hash(site.at) % 1000)
			kit.add_one(place, "Town_Brazier", _on_ground(at, Vector2(0.0, -4.0), 0.0))
			_add_lamp(place, Vector3(0.0, 2.6, -4.0))
		NTRegionSite.Kind.COAL:
			for index in 3:
				kit.add_one(place, "Rock_CoalSeam", _on_ground(at, Vector2(index * 5.5 - 5.5, index % 2 * 3.0), index * 1.9))
		NTRegionSite.Kind.RAILS:
			kit.add_one(place, "Prop_CrateStack", _on_ground(at, Vector2(-3.0, 0.0), 0.5))
			for index in 6:
				@warning_ignore("integer_division")
				NTLook.add_box(place, Vector3(2.5, 0.3 + index / 3 * 0.35, index % 3 * 0.8 - 0.8), Vector3(7.0, 0.25, 0.3), Color(0.35, 0.36, 0.42))
		NTRegionSite.Kind.LOOKOUT:
			kit.add_one(place, "House_WatchTower", middle)
			_add_lamp(place, Vector3(0.0, 9.0, 0.0))
		NTRegionSite.Kind.RUIN:
			kit.add_one(place, "Ruin_SunkenEngine", middle)
			kit.add_one(place, "Ruin_TicketStone", _on_ground(at, Vector2(9.0, 3.0), 0.8))


## Returns a place near a site that stands on the ground there, in the site's space.
func _on_ground(at: Vector2, offset: Vector2, turn: float, size := 1.0) -> Transform3D:
	return Transform3D(Basis(Vector3.UP, turn).scaled(Vector3.ONE * size), Vector3(offset.x, _get_height(at + offset) - _get_height(at) - 0.1, offset.y))


func _add_lamp(place: Node3D, at: Vector3) -> void:
	var lamp := OmniLight3D.new()
	lamp.position = at
	lamp.light_color = Color(1.0, 0.72, 0.40)
	lamp.light_energy = 2.5
	lamp.omni_range = 14.0
	place.add_child(lamp)


## The town is a scene of its own.
func _build_town(_chunk: Node3D) -> void:
	pass


## A wide ring of plain ground far out, so a low camera never sees the edge of the land.
func _build_backdrop() -> void:
	const INNER := 215.0
	const OUTER := 900.0
	const SIDES := 48
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for index in SIDES:
		var a := Vector3(cos(index * TAU / SIDES), 0.0, sin(index * TAU / SIDES))
		var b := Vector3(cos((index + 1) * TAU / SIDES), 0.0, sin((index + 1) * TAU / SIDES))
		for point: Vector3 in [a * INNER, a * OUTER, b * INNER, a * OUTER, b * OUTER, b * INNER]:
			tool.set_normal(Vector3.UP)
			tool.add_vertex(point)
	_backdrop.mesh = tool.commit()
	_backdrop_paint.albedo_color = colors[NTRegionMap.Ground.FLATS]
	_backdrop_paint.roughness = 1.0
	_backdrop_paint.cull_mode = BaseMaterial3D.CULL_DISABLED
	_backdrop.material_override = _backdrop_paint
	_backdrop.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_backdrop.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	add_child(_backdrop)


## The puffs lie on the land, and the painted fog banks roll along their front.
func _place_fog(center: Vector2) -> void:
	super(center)
	_fog.position.y = _get_lift(center)
	for index in _banks.size():
		var at := Vector2(run.fog_x, (roundf(center.y / FOG_BANK_WIDTH) + index - (FOG_BANKS - 1) * 0.5) * FOG_BANK_WIDTH)
		_banks[index].visible = _fog.visible
		_banks[index].position = Vector3(at.x, _get_lift(at) + GROUND_Y, at.y)
