class_name NTIntroPlace
extends Node3D
## The place where every run starts: a wall as high as a mountain, black fog behind it, and a hangar cut into its foot.
##
## The wall stands along Z at X = 0. The train stands in the hangar behind it and leaves along +X, the way it does everywhere in the game.
## The heroes gather in the den, on the dock beside the train.
## Everything here is made by script and by the shaders in intro/shaders, except for the lamps, shrines and rocks of the town.

const WALL_HEIGHT := 230.0
const WALL_HALF_WIDTH := 960.0
## How far the wall leans back at its top.
const WALL_LEAN := 26.0
const BEACON_GAP := 80.0
const BUTTRESS_HALF_WIDTH := 12.0
const WHEEL_HEIGHT := 128.0
const WHEEL_RADIUS := 33.0

## The opening in the wall: half its width, the height of its straight sides, and its top.
const MOUTH := Vector3(24.0, 34.0, 60.0)
## The hangar behind it, measured the same way.
const HALL := Vector3(38.0, 40.0, 80.0)
## The hangar starts behind the thick front of the wall and ends deep inside it.
const HALL_FRONT := -6.0
const HALL_BACK := -126.0
const RIB_GAP := 20.0
## The dock beside the train starts this far from the middle of the line. Its top is as high as the rails.
const DOCK_EDGE := 8.6
const TRACK_START := -83.5
## The middle of the row of heroes. Its Z points to the camera, and its X to the right of the picture.
const DEN_PLACE := Vector3(-13.25, 0.0, 21.6)
const DEN_TURN_DEGREES := 15.0

const GROUND := -NTTrain.RAIL_ABOVE_GROUND
const TRACK_END := 420.0
const LAMP_LIGHT := Color(1.0, 0.62, 0.27)

const SHADERS := "res://intro/shaders/"
const LAMP: PackedScene = preload("res://train_look/models/Town_StreetLamp.tscn")
const SHRINE: PackedScene = preload("res://train_look/models/Shrine_SacredFlame.tscn")
const CRATES: PackedScene = preload("res://train_look/models/Prop_CrateStack.tscn")
const ROCKS: PackedScene = preload("res://train_look/models/Rock_Cluster.tscn")
const TREE: PackedScene = preload("res://train_look/models/Tree_Dead.tscn")

var train: NTTrain

var _iron := _make_solid(Color(0.045, 0.05, 0.068), Color(0.105, 0.12, 0.155), Color(0.20, 0.225, 0.275), 0.32)
var _iron_inside := _make_solid(Color(0.045, 0.045, 0.055), Color(0.11, 0.11, 0.13), Color(0.22, 0.22, 0.25), 0.0)
var _brass := _make_solid(Color(0.13, 0.075, 0.035), Color(0.33, 0.20, 0.085), Color(0.62, 0.42, 0.18), 0.0)
var _timber := _make_solid(Color(0.13, 0.095, 0.08), Color(0.28, 0.205, 0.165), Color(0.42, 0.33, 0.27), 0.0)
var _random := RandomNumberGenerator.new()


func _ready() -> void:
	_random.seed = 7
	_add_sky_and_light()
	_add_ground()
	_add_wall()
	_add_wall_iron()
	_add_wheel()
	_add_beacons()
	_add_fog()
	_add_mouth()
	_add_hall()
	_add_den()
	_add_lamps()
	_add_train()
	_add_snowfall()


func _add_sky_and_light() -> void:
	var sky_paint := _make_paint("res://train_look/shaders/nt_night_sky.gdshader")
	sky_paint.set_shader_parameter("zenith", Color(0.13, 0.19, 0.30))
	sky_paint.set_shader_parameter("horizon", Color(0.30, 0.40, 0.53))
	sky_paint.set_shader_parameter("cloud", Color(0.25, 0.34, 0.46))
	var sky := Sky.new()
	sky.sky_material = sky_paint
	var look := Environment.new()
	look.background_mode = Environment.BG_SKY
	look.sky = sky
	look.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	look.ambient_light_color = Color(0.46, 0.53, 0.70)
	look.ambient_light_energy = 0.42
	look.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	look.ssao_enabled = true
	look.ssao_radius = 1.6
	look.ssao_intensity = 2.0
	look.glow_enabled = true
	look.glow_intensity = 0.7
	look.fog_enabled = true
	look.fog_mode = Environment.FOG_MODE_DEPTH
	look.fog_light_color = Color(0.115, 0.165, 0.25)
	look.fog_density = 0.85
	look.fog_sky_affect = 0.0
	look.fog_depth_begin = 90.0
	look.fog_depth_end = 900.0
	var world := WorldEnvironment.new()
	world.environment = look
	add_child(world)

	# The moon stands beside the camera, so buttresses and ice throw long shadows across the wall.
	var moon := DirectionalLight3D.new()
	moon.light_color = Color(0.76, 0.84, 1.0)
	moon.light_energy = 0.85
	moon.shadow_enabled = true
	moon.shadow_bias = 0.08
	moon.shadow_normal_bias = 1.6
	moon.directional_shadow_max_distance = 460.0
	moon.directional_shadow_split_1 = 0.06
	moon.directional_shadow_split_2 = 0.18
	moon.directional_shadow_split_3 = 0.45
	add_child(moon)
	moon.look_at_from_position(Vector3(120.0, 130.0, 190.0), Vector3.ZERO)


func _add_ground() -> void:
	var noise := FastNoiseLite.new()
	noise.frequency = 0.011
	var maker := NTShapeMaker.new()
	const CELL := 14.0
	const COLUMNS := 46
	const ROWS := 137
	var heights: Array[PackedVector3Array] = []
	for column in COLUMNS + 1:
		var line := PackedVector3Array()
		for row in ROWS + 1:
			var x := column * CELL - 20.0
			var z := (row - ROWS * 0.5) * CELL
			# Drifts pile up away from the railway and against the foot of the wall.
			var away := smoothstep(14.0, 90.0, absf(z))
			var drift := (noise.get_noise_2d(x, z * 0.7) * 0.5 + 0.5) * 9.0 * away
			drift += maxf(0.0, 22.0 - x) * 0.12 * smoothstep(30.0, 50.0, absf(z))
			# Inside the hangar there is a floor instead.
			if x < 4.0 and absf(z) < 60.0:
				drift = -3.0
			line.append(Vector3(x, GROUND + drift, z))
		heights.append(line)
	for column in COLUMNS:
		for row in ROWS:
			var corners: Array[Vector3] = [heights[column][row], heights[column + 1][row], heights[column + 1][row + 1], heights[column][row + 1]]
			var normals: Array[Vector3] = []
			for corner in corners:
				normals.append(Vector3(_get_drift(noise, corner, -2.0, 0.0) - _get_drift(noise, corner, 2.0, 0.0), 4.0,
					_get_drift(noise, corner, 0.0, -2.0) - _get_drift(noise, corner, 0.0, 2.0)).normalized())
			maker.smooth_quad(corners, normals, [Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO])
	maker.add_to(self, _make_paint(SHADERS + "intro_snow.gdshader"), false)

	for index in 34:
		var side := -1.0 if index % 2 == 0 else 1.0
		var at := Vector3(_random.randf_range(60.0, 300.0), GROUND, side * _random.randf_range(20.0, 75.0))
		var thing := (TREE if index % 3 != 0 else ROCKS).instantiate() as Node3D
		at.y += (noise.get_noise_2d(at.x, at.z * 0.7) * 0.5 + 0.5) * 9.0 * smoothstep(14.0, 90.0, absf(at.z)) - 0.3
		thing.position = at
		thing.rotation.y = _random.randf() * TAU
		thing.scale = Vector3.ONE * _random.randf_range(1.3, 2.6)
		add_child(thing)


static func _get_drift(noise: FastNoiseLite, at: Vector3, x: float, z: float) -> float:
	return (noise.get_noise_2d(at.x + x, (at.z + z) * 0.7) * 0.5 + 0.5) * 9.0 * smoothstep(14.0, 90.0, absf(at.z + z))


## One face of the wall, bent into buttresses and broken into flat pieces of stone and ice.
func _add_wall() -> void:
	const ROWS := 40
	var rough := FastNoiseLite.new()
	rough.frequency = 0.028
	var sheets := FastNoiseLite.new()
	sheets.frequency = 0.0095
	sheets.seed = 5
	var columns: Array[float] = []
	var bays := ceili(WALL_HALF_WIDTH / BEACON_GAP)
	for bay in range(-bays, bays + 1):
		# The sides of a buttress need their own lines, or its edges would look torn.
		for offset: float in [-40.0, -33.0, -26.0, -19.0, -14.5, -BUTTRESS_HALF_WIDTH, -6.0, 0.0, 6.0, BUTTRESS_HALF_WIDTH, 14.5, 19.0, 26.0, 33.0]:
			columns.append(bay * BEACON_GAP + BEACON_GAP * 0.5 + offset)
	var points: Array[PackedVector3Array] = []
	var ice: Array[PackedFloat32Array] = []
	for z in columns:
		var line := PackedVector3Array()
		var cover := PackedFloat32Array()
		for row in ROWS + 1:
			var y := WALL_HEIGHT * row / ROWS
			var frozen := clampf(sheets.get_noise_2d(z, y * 0.35) * 1.5 + 0.42, 0.0, 1.0)
			# The stone around the opening is bare, so the ice must end before it.
			frozen *= smoothstep(0.0, 1.0, maxf((absf(z) - 34.0) / 14.0, (y - 69.0) / 18.0))
			var out := rough.get_noise_2d(z, y * 0.6)
			var x := _get_wall_x(z, y) + out * lerpf(0.5, 5.5, frozen) * (1.0 if y > 90.0 else smoothstep(34.0, 60.0, absf(z)))
			line.append(Vector3(x, y + GROUND - (4.0 if row == 0 else 0.0), z))
			cover.append(frozen)
		points.append(line)
		ice.append(cover)
	var maker := NTShapeMaker.new()
	for column in columns.size() - 1:
		for row in ROWS:
			var corners: Array[Vector3] = [points[column][row], points[column + 1][row], points[column + 1][row + 1], points[column][row + 1]]
			var frozen: Array[Color] = []
			for cover: float in [ice[column][row], ice[column + 1][row], ice[column + 1][row + 1], ice[column][row + 1]]:
				frozen.append(Color(cover, 1.0, 1.0))
			if not _is_in_mouth(corners):
				maker.quad(corners, Vector3.RIGHT, Vector2.ONE, frozen)
	# The walkway on top, with a broken row of merlons in front of it.
	maker.color = Color(0.0, 1.0, 1.0)
	maker.box_at(Vector3(-WALL_LEAN - 13.0, WALL_HEIGHT - 3.0, 0.0), Vector3(30.0, 6.0, WALL_HALF_WIDTH * 2.0))
	var merlon := -WALL_HALF_WIDTH
	while merlon < WALL_HALF_WIDTH:
		var height := _random.randf_range(3.2, 4.4)
		maker.box_at(Vector3(-WALL_LEAN - 1.0, WALL_HEIGHT + height * 0.5 - 0.5, merlon), Vector3(3.0, height, 4.2), 0.94)
		merlon += 6.6667
	maker.add_to(self, _make_paint(SHADERS + "intro_wall.gdshader"))


static func _get_wall_x(z: float, y: float) -> float:
	var up := y / WALL_HEIGHT
	var beside := absf(fposmod(z, BEACON_GAP) - BEACON_GAP * 0.5)
	# The two beside the hangar are left out, so they don't hide the view from inside.
	var buttress := 1.0 - smoothstep(BUTTRESS_HALF_WIDTH, 14.5, beside) if absf(z) > BEACON_GAP else 0.0
	return -WALL_LEAN * up + buttress * lerpf(17.0, 6.0, up)


## Iron bands that hold the wall together. Each one bends around the buttresses.
func _add_wall_iron() -> void:
	var paint := _make_solid(Color(0.035, 0.04, 0.055), Color(0.085, 0.095, 0.12), Color(0.17, 0.185, 0.225), 0.3)
	paint.set_shader_parameter("rivet_gap", 3.2)
	paint.set_shader_parameter("rivet_width", 7.0)
	paint.set_shader_parameter("stroke", Vector2(0.05, 0.5))
	var maker := NTShapeMaker.new()
	for height: float in [52.0, 118.0, 184.0]:
		var corners: Array[Vector2] = []
		for bay in range(-6, 6):
			var middle := bay * BEACON_GAP + BEACON_GAP * 0.5
			var wall := _get_wall_x(middle - 30.0, height) + 4.4
			var rib := _get_wall_x(middle, height) + 3.6
			corners.append_array([Vector2(wall, middle - 15.5), Vector2(rib, middle - 12.8), Vector2(rib, middle + 12.8), Vector2(wall, middle + 15.5)])
		for index in corners.size() - 1:
			var from := corners[index]
			var to := corners[index + 1]
			# The lowest band ends at the frame of the opening.
			if height < MOUTH.z and absf(from.y + to.y) < 60.0:
				continue
			var length := from.distance_to(to)
			var along := Vector3(to.x - from.x, 0.0, to.y - from.y).normalized()
			var out := Vector3(along.z, 0.0, -along.x)
			maker.color = Color(_random.randf(), 1.0, 1.0)
			var low := Vector3(from.x, height, from.y)
			var far := Vector3(to.x, height, to.y)
			var up := Vector3.UP * 7.0
			maker.quad([low, far, far + up, low + up], out, Vector2(length, 7.0))
			var deep := out * -7.0
			maker.quad([low + up, far + up, far + up + deep, low + up + deep], Vector3.UP, Vector2(length, 1.0))
	maker.add_to(self, paint)


## The holy wheel of the railway, as wide as a street of houses, hung on the wall above the opening.
func _add_wheel() -> void:
	var center := Vector3(_get_wall_x(0.0, WHEEL_HEIGHT) + 8.0, WHEEL_HEIGHT, 0.0)
	var place := Node3D.new()
	place.position = center
	# It leans back with the wall.
	place.rotation.z = atan(WALL_LEAN / WALL_HEIGHT)
	add_child(place)
	var iron := NTShapeMaker.new()
	var brass := NTShapeMaker.new()
	iron.color = Color(0.5, 1.0, 1.0)
	brass.color = Color(0.5, 0.75, 1.0)
	_add_ring(iron, WHEEL_RADIUS, 2.1, 5.0)
	_add_ring(brass, WHEEL_RADIUS - 3.4, 0.6, 6.0)
	_add_ring(iron, 8.5, 2.2, 6.5)
	_add_ring(brass, 5.2, 1.0, 7.4)
	for spoke in 24:
		var turn := Basis(Vector3.RIGHT, TAU * spoke / 24.0)
		iron.color = Color(_random.randf(), 1.0, 1.0)
		iron.box(Transform3D(turn, turn * Vector3(0.0, WHEEL_RADIUS * 0.56, 0.0)), Vector3(2.4, WHEEL_RADIUS * 0.72, 1.15), 0.8)
	iron.add_to(place, _make_solid(Color(0.05, 0.055, 0.075), Color(0.12, 0.135, 0.17), Color(0.235, 0.26, 0.31), 0.35))
	brass.add_to(place, _brass)


func _add_ring(maker: NTShapeMaker, radius: float, width: float, depth: float) -> void:
	const PARTS := 72
	for part in PARTS:
		var turn := Basis(Vector3.RIGHT, TAU * (part + 0.5) / PARTS)
		maker.box(Transform3D(turn, turn * Vector3(0.0, radius, 0.0)), Vector3(depth, width * 2.0, TAU * (radius + width) / PARTS * 1.01))


func _add_beacons() -> void:
	var flame := _make_paint(SHADERS + "intro_flame.gdshader")
	flame.set_shader_parameter("energy", 1.7)
	flame.set_shader_parameter("speed", 0.55)
	var bowls := NTShapeMaker.new()
	for bay in range(-11, 11):
		var z := bay * BEACON_GAP + BEACON_GAP * 0.5
		var foot := Vector3(-WALL_LEAN + 1.0, WALL_HEIGHT - 2.0, z)
		bowls.color = Color(_random.randf(), 1.0, 1.0)
		bowls.box_at(foot + Vector3.UP * 4.0, Vector3(8.0, 8.0, 9.0), 0.85)
		bowls.lathe(Transform3D(Basis.IDENTITY, foot + Vector3.UP * 8.0), [Vector2(1.2, 0.0), Vector2(0.9, 2.0), Vector2(2.6, 3.4), Vector2(3.1, 4.6), Vector2(2.8, 4.6), Vector2(0.1, 4.0)], 12)
		_add_flame(self, foot + Vector3.UP * 11.4, Vector2(7.5, 11.0), flame)
		_add_halo(self, foot + Vector3.UP * 15.0, 58.0, 0.24)
	bowls.add_to(self, _iron)


func _add_fog() -> void:
	# Each bank stands further back than the one before it, and higher.
	var banks: Array[Dictionary] = [
		{"x": -300.0, "top": 545.0, "towers": 75.0, "seed": 9.2, "speed": 0.55, "ember": 0.0, "edge": Color(0.15, 0.19, 0.26)},
		{"x": -180.0, "top": 410.0, "towers": 80.0, "seed": 4.6, "speed": 0.8, "ember": 0.05, "edge": Color(0.11, 0.145, 0.205)},
		{"x": -85.0, "top": 285.0, "towers": 55.0, "seed": 1.3, "speed": 1.15, "ember": 0.20, "edge": Color(0.07, 0.10, 0.165)},
	]
	for index in banks.size():
		var bank := banks[index]
		var paint := _make_paint(SHADERS + "intro_fog.gdshader")
		for value: String in ["top", "towers", "seed", "speed", "ember", "edge"]:
			paint.set_shader_parameter(value, bank[value])
		paint.render_priority = index - 20
		var sheet := _add_sheet(Vector3(bank["x"] as float, 440.0, 0.0), Vector2(2600.0, 720.0), paint)
		sheet.name = "FogBank%d" % index
	for index in 2:
		var paint := _make_paint(SHADERS + "intro_wisps.gdshader")
		paint.set_shader_parameter("reach", 0.75 - index * 0.25)
		paint.render_priority = index - 10
		var height := 150.0
		var wisps := _add_sheet(Vector3.ZERO, Vector2(WALL_HALF_WIDTH * 2.0, height), paint)
		wisps.name = "Wisps%d" % index
		# They follow the lean of the wall, from just above the merlons.
		wisps.rotation = Vector3(0.0, PI * 0.5, 0.0)
		wisps.basis = Basis(Vector3.BACK, atan(WALL_LEAN / WALL_HEIGHT)) * wisps.basis
		wisps.position = Vector3(-WALL_LEAN + 17.0 + index * 6.0, WALL_HEIGHT + 14.0 - height * 0.5, 0.0) + Vector3(height * 0.5 * WALL_LEAN / WALL_HEIGHT, 0.0, 0.0)


func _add_sheet(center: Vector3, size: Vector2, paint: ShaderMaterial) -> MeshInstance3D:
	var mesh := QuadMesh.new()
	mesh.size = size
	var sheet := MeshInstance3D.new()
	sheet.mesh = mesh
	sheet.material_override = paint
	sheet.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	sheet.position = center
	sheet.rotation.y = PI * 0.5
	add_child(sheet)
	return sheet


## The iron-bound frame around the opening, and the thick stone you fly past on the way in.
func _add_mouth() -> void:
	var stone := NTShapeMaker.new()
	var iron := NTShapeMaker.new()
	var brass := NTShapeMaker.new()
	stone.color = Color(0.0, 1.0, 1.0)
	var arch := _get_arch(MOUTH, 28)
	var frame := _get_arch(MOUTH + Vector3(5.0, 0.0, 5.0), 28)
	for index in arch.size() - 1:
		var inner := arch[index]
		var next_inner := arch[index + 1]
		var outer := frame[index]
		var next_outer := frame[index + 1]
		var edge := _get_cut_edge(outer)
		var next_edge := _get_cut_edge(next_outer)
		var inward := Vector3(0.0, 30.0 - (inner.y + next_inner.y) * 0.5, -(inner.x + next_inner.x) * 0.5)
		var along := inner.distance_to(next_inner)
		# Plain stone fills the wall up to the frame.
		_add_stone(stone, [_on_wall(outer, 0.05), _on_wall(next_outer, 0.05), _on_wall(next_edge, 0.05), _on_wall(edge, 0.05)], Vector3.RIGHT)
		_add_stone(stone, [_on_wall(edge, 0.05), _on_wall(next_edge, 0.05), _on_wall(next_edge, -5.0), _on_wall(edge, -5.0)], -inward)
		# Where the edge turns a corner of the hole, a straight edge would leave a gap.
		if absf(edge.x - next_edge.x) > 0.01 and absf(edge.y - next_edge.y) > 0.01:
			var corner := _on_wall(Vector2(signf(edge.x + next_edge.x) * 34.0, 69.0 + GROUND), 0.05)
			_add_stone(stone, [_on_wall(edge, 0.05), corner, corner, _on_wall(next_edge, 0.05)], Vector3.RIGHT)
		# The way in: from the frame through the whole front of the wall.
		_add_stone(stone, [_on_wall(inner, 3.0), _on_wall(next_inner, 3.0), _at(HALL_FRONT, next_inner), _at(HALL_FRONT, inner)], inward)
		iron.color = Color(0.3 + 0.4 * (index % 2), 1.0, 1.0)
		iron.quad([_on_wall(inner, 3.6), _on_wall(next_inner, 3.6), _on_wall(next_outer, 3.6), _on_wall(outer, 3.6)], Vector3.RIGHT, Vector2(along, 5.0))
		iron.quad([_on_wall(outer, 3.6), _on_wall(next_outer, 3.6), _on_wall(next_outer, -2.0), _on_wall(outer, -2.0)], -inward, Vector2(along, 5.0))
		iron.quad([_on_wall(inner, 3.6), _on_wall(next_inner, 3.6), _on_wall(next_inner, 0.0), _on_wall(inner, 0.0)], inward, Vector2(along, 5.0))
		brass.color = Color(0.5, 0.8, 1.0)
		_add_bar(brass, _on_wall(inner, 3.9), _on_wall(next_inner, 3.9), 0.8)
	stone.add_to(self, _make_paint(SHADERS + "intro_wall.gdshader"))
	var plates := _make_solid(Color(0.04, 0.045, 0.06), Color(0.10, 0.11, 0.14), Color(0.19, 0.21, 0.255), 0.3)
	plates.set_shader_parameter("rivet_gap", 1.6)
	plates.set_shader_parameter("rivet_width", 5.0)
	iron.add_to(self, plates)
	brass.add_to(self, _brass)
	_add_halo(self, Vector3(-30.0, 9.0, 0.0), 110.0, 0.20, 110.0)


## The hangar: a stone vault on iron ribs, a dock on both sides of the line, chains and a lift.
func _add_hall() -> void:
	var stone := NTShapeMaker.new()
	var iron := NTShapeMaker.new()
	var brass := NTShapeMaker.new()
	stone.color = Color(0.0, 1.0, 1.0)
	var vault := _get_arch(HALL, 20)
	var mouth := _get_arch(MOUTH, 20)
	var length := HALL_FRONT - HALL_BACK
	var around := 0.0
	for index in vault.size() - 1:
		var from := vault[index]
		var to := vault[index + 1]
		var middle := (from + to) * 0.5
		var inward := Vector3(0.0, HALL.y - maxf(middle.y, HALL.y), -middle.x)
		var next_around := around + from.distance_to(to)
		var normal := Vector3(0.0, -(to.x - from.x), to.y - from.y).normalized()
		if normal.dot(inward) < 0.0:
			normal = -normal
		stone.smooth_quad([_at_front(from), _at_front(to), _at(HALL_BACK, to), _at(HALL_BACK, from)], [normal, normal, normal, normal],
			[Vector2(0.0, around), Vector2(0.0, next_around), Vector2(length, next_around), Vector2(length, around)])
		around = next_around
		# The inside of the front wall, around the opening, and the end of the hangar.
		_add_stone(stone, [_at(HALL_FRONT, mouth[index]), _at(HALL_FRONT, mouth[index + 1]), _at_front(to), _at_front(from)], Vector3.LEFT)
		_add_stone(stone, [_at(HALL_BACK, Vector2(from.x * 0.01, GROUND)), _at(HALL_BACK, Vector2(to.x * 0.01, GROUND)), _at(HALL_BACK, to), _at(HALL_BACK, from)], Vector3.RIGHT)
		# Ribs as thick as a carriage is high.
		for rib in int(length / RIB_GAP) + 1:
			var way := (to - from).normalized()
			var turn := Basis(Vector3.RIGHT, Vector3(0.0, -way.x, way.y), Vector3(0.0, way.y, way.x)).orthonormalized()
			iron.color = Color(0.3 + 0.07 * rib, 1.0, 1.0)
			iron.box(Transform3D(turn, _at(HALL_FRONT - 5.0 - rib * RIB_GAP, middle)), Vector3(2.6, 4.4, from.distance_to(to) + 0.5))
	var inside := _make_paint(SHADERS + "intro_wall.gdshader")
	inside.set_shader_parameter("is_inside", true)
	stone.add_to(self, inside)
	for index in 6:
		var x := HALL_FRONT - 5.0 - index * RIB_GAP
		for side: float in [-1.0, 1.0]:
			iron.color = Color(0.7, 1.0, 1.0)
			iron.box_at(Vector3(x, 2.4, side * (HALL.x - 2.0)), Vector3(4.6, 5.4, 5.0), 0.86)
	# Chains hang from the vault. One carries a hook, and four carry the lift.
	for place: Vector3 in [Vector3(-34.0, 20.0, -15.0), Vector3(-50.0, 26.0, 16.0), Vector3(-26.0, 30.0, 17.0)]:
		_add_chain(iron, place, HALL.z - 8.0)
		iron.tube(NTShapeMaker.bend([place, place + Vector3(0.0, -1.6, 0.0), place + Vector3(0.0, -2.8, 0.9), place + Vector3(0.0, -2.2, 2.0), place + Vector3(0.0, -1.3, 1.8)]), NTShapeMaker.spread([0.32, 0.36, 0.10], 25), 8)
	var lift := Vector3(-19.0, 15.0, -27.0)
	iron.box_at(lift, Vector3(8.0, 0.5, 8.0))
	brass.color = Color(0.5, 0.9, 1.0)
	for x: float in [-3.8, 3.8]:
		brass.box_at(lift + Vector3(x, 1.4, 0.0), Vector3(0.18, 0.18, 7.8))
		brass.box_at(lift + Vector3(0.0, 1.4, x), Vector3(7.8, 0.18, 0.18))
		for z: float in [-3.8, 3.8]:
			_add_chain(iron, lift + Vector3(x, 0.0, z), HALL.z - 14.0)
	iron.add_to(self, _make_solid(Color(0.045, 0.045, 0.06), Color(0.11, 0.11, 0.14), Color(0.21, 0.21, 0.25), 0.0))
	brass.add_to(self, _brass)

	var floor_stone := NTShapeMaker.new()
	floor_stone.color = Color(0.5, 0.8, 1.0)
	floor_stone.box_at(Vector3((HALL_BACK + 9.0) * 0.5, GROUND - 0.5, 0.0), Vector3(9.0 - HALL_BACK, 0.98, 54.0))
	for side: float in [-1.0, 1.0]:
		var depth := HALL.x - DOCK_EDGE
		for index in 40:
			floor_stone.color = Color(_random.randf(), _random.randf_range(0.88, 1.0), 1.0)
			floor_stone.box_at(Vector3(HALL_FRONT - 1.5 - index * 3.0, -0.35, side * (DOCK_EDGE + depth * 0.5)), Vector3(2.97, 0.7, depth))
	floor_stone.add_to(self, _make_solid(Color(0.075, 0.075, 0.095), Color(0.155, 0.15, 0.175), Color(0.25, 0.24, 0.265), 0.0))

	# Lamps on the ribs and by the engine. They leave the high vault half in the dark.
	for index in 5:
		for side: float in [-1.0, 1.0]:
			var at := Vector3(HALL_FRONT - 5.0 - index * RIB_GAP, 11.0, side * (HALL.x - 5.2))
			_add_hanging_lamp(at)
			_add_light(at + Vector3(0.0, 0.0, -side * 2.0), 36.0, 6.5)
	_add_light(Vector3(-45.0, 38.0, 0.0), 85.0, 18.0)
	# Warm light on the far end and the vault, so the opening glows when seen from the snow.
	_add_light(Vector3(HALL_BACK + 26.0, 14.0, 0.0), 80.0, 40.0)
	_add_light(Vector3(-14.0, 10.0, 2.0), 30.0, 3.4)
	var shrine := SHRINE.instantiate() as Node3D
	shrine.position = Vector3(-24.0, 0.0, -12.5)
	shrine.rotation.y = PI * 0.25
	add_child(shrine)
	_add_light(shrine.position + Vector3(1.4, 2.6, 1.4), 13.0, 2.6)


## Where the crew lives between two runs: a fire, benches, bedrolls and tools.
func _add_den() -> void:
	var den := Node3D.new()
	den.name = "Den"
	den.transform = get_den()
	add_child(den)
	var iron := NTShapeMaker.new()
	var timber := NTShapeMaker.new()
	var cloth := NTShapeMaker.new()
	var fire := Vector3(0.35, 0.0, -3.4)
	iron.color = Color(0.5, 1.0, 1.0)
	iron.lathe(Transform3D(Basis.IDENTITY, fire), [Vector2(0.55, 0.0), Vector2(0.30, 0.10), Vector2(0.22, 0.38), Vector2(0.62, 0.62), Vector2(0.80, 0.90), Vector2(0.72, 0.90), Vector2(0.05, 0.74)], 16)
	var flame := _make_paint(SHADERS + "intro_flame.gdshader")
	flame.set_shader_parameter("energy", 1.6)
	flame.set_shader_parameter("speed", 0.8)
	_add_flame(den, fire + Vector3.UP * 0.74, Vector2(1.25, 1.7), flame)
	_add_halo(den, fire + Vector3.UP * 1.4, 6.5, 0.30)
	for side: float in [-1.0, 1.0]:
		# Benches made of old sleepers, turned to the fire.
		var bench := Transform3D(Basis(Vector3.UP, side * -0.5), Vector3(side * 2.5, 0.0, -4.3))
		timber.color = Color(0.4 + side * 0.2, 1.0, 1.0)
		timber.box(bench.translated_local(Vector3(0.0, 0.46, 0.0)), Vector3(2.1, 0.13, 0.46))
		for foot: float in [-0.8, 0.8]:
			timber.box(bench.translated_local(Vector3(foot, 0.2, 0.0)), Vector3(0.16, 0.42, 0.40))
	# Three bedrolls: two rolled up on a crate and one still open.
	var wools: Array[Color] = [Color(0.32, 0.12, 0.10), Color(0.12, 0.20, 0.25), Color(0.30, 0.24, 0.14)]
	for index in 3:
		cloth.paint(wools[index])
		var at := Vector3(-6.6 + index * 0.62, 0.24, -2.9 - index * 0.2)
		var lying := Transform3D(Basis(Vector3.UP, 0.25) * Basis(Vector3.RIGHT, PI * 0.5), at)
		cloth.lathe(lying, [Vector2(0.0, -0.55), Vector2(0.22, -0.53), Vector2(0.25, 0.0), Vector2(0.22, 0.53), Vector2(0.0, 0.55)], 14)
	# A rack with the crew's long tools.
	timber.color = Color(0.7, 1.0, 1.0)
	for x: float in [5.6, 7.6]:
		timber.box_at(Vector3(x, 0.95, -4.2), Vector3(0.14, 1.9, 0.14))
	timber.box_at(Vector3(6.6, 1.6, -4.2), Vector3(2.3, 0.14, 0.12))
	for index in 4:
		var foot := Vector3(5.95 + index * 0.43, 0.0, -3.75)
		timber.color = Color(0.2 + index * 0.2, 1.0, 1.0)
		timber.tube([foot, foot + Vector3(0.0, 2.0, -0.38)], [0.035, 0.035], 6)
		iron.color = Color(0.3 + index * 0.15, 1.25, 1.0)
		if index % 2 == 0:
			iron.box(Transform3D(Basis(Vector3.RIGHT, -0.19), foot + Vector3(0.0, 2.02, -0.38)), Vector3(0.42, 0.15, 0.15))
		else:
			iron.box(Transform3D(Basis(Vector3.RIGHT, -0.19), foot + Vector3(0.0, 0.2, 0.0)), Vector3(0.30, 0.42, 0.05), 0.85)
	iron.add_to(den, _iron_inside)
	timber.add_to(den, _timber)
	var wool := _make_paint(SHADERS + "intro_figure.gdshader")
	cloth.add_to(den, wool)
	for place: Vector3 in [Vector3(-7.0, 0.0, -5.0), Vector3(9.4, 0.0, -5.2)]:
		var crates := CRATES.instantiate() as Node3D
		crates.position = place
		crates.rotation.y = place.x * 0.05
		den.add_child(crates)
	_add_light(fire + Vector3(0.0, 1.5, 0.0), 9.0, 2.4, den)
	# A lamp behind the camera lights the faces.
	_add_light(Vector3(-3.0, 4.2, 5.5), 14.0, 2.0, den)


## Returns the place of the row of heroes. Z points to the camera, and X to the right of the picture.
static func get_den() -> Transform3D:
	return Transform3D(Basis(Vector3.UP, deg_to_rad(DEN_TURN_DEGREES)), DEN_PLACE)


## An arch as (Z, Y) points, from one foot over the top to the other. The size is half the width, the height of the sides, and the top.
static func _get_arch(size: Vector3, steps: int) -> Array[Vector2]:
	var arch: Array[Vector2] = [Vector2(size.x, GROUND)]
	for index in steps + 1:
		var angle := PI * index / steps
		arch.append(Vector2(cos(angle) * size.x, size.y + sin(angle) * (size.z - size.y)))
	arch.append(Vector2(-size.x, GROUND))
	return arch


## Returns true for a piece of the wall that the opening and its frame take the place of.
static func _is_in_mouth(corners: Array[Vector3]) -> bool:
	return corners.all(func(corner: Vector3) -> bool: return absf(corner.z) < 34.5 and corner.y < 69.0)


## Returns the point on the edge of the cut in the wall that lies outward from a point of the frame.
static func _get_cut_edge(point: Vector2) -> Vector2:
	if point.y <= MOUTH.y:
		return Vector2(signf(point.x) * 34.0, point.y)
	var way := point - Vector2(0.0, MOUTH.y)
	var top := 69.0 + GROUND - MOUTH.y
	return Vector2(0.0, MOUTH.y) + way * minf(34.0 / maxf(absf(way.x), 0.001), top / maxf(way.y, 0.001))


## Returns a (Z, Y) point on the leaning face of the wall, or in front of it.
static func _on_wall(point: Vector2, out: float) -> Vector3:
	return Vector3(_get_wall_x(point.x, maxf(point.y, 0.0)) + out, point.y, point.x)


## Returns a (Z, Y) point of the vault at the front. The wall leans back, so high up the vault must start further in.
static func _at_front(point: Vector2) -> Vector3:
	return _at(minf(HALL_FRONT, _get_wall_x(0.0, point.y) - 1.5), point)


static func _at(x: float, point: Vector2) -> Vector3:
	return Vector3(x, point.y, point.x)


## Adds a face of stone. Its blocks follow its place in the world.
static func _add_stone(maker: NTShapeMaker, corners: Array[Vector3], out: Vector3) -> void:
	var normal := (corners[2] - corners[0]).cross(corners[3] - corners[1]).normalized()
	if normal.dot(out) < 0.0:
		normal = -normal
	var uvs: Array[Vector2] = []
	for corner in corners:
		uvs.append(Vector2(corner.z if absf(normal.x) > 0.5 else corner.x, corner.y))
	maker.smooth_quad(corners, [normal, normal, normal, normal], uvs)


static func _add_bar(maker: NTShapeMaker, from: Vector3, to: Vector3, width: float) -> void:
	maker.tube([from, to], [width * 0.5, width * 0.5], 6)


## A chain of flat links, from a point up to a height.
static func _add_chain(maker: NTShapeMaker, from: Vector3, to_height: float) -> void:
	var count := int((to_height - from.y) / 1.1)
	for index in count:
		var link := Transform3D(Basis(Vector3.UP, PI * 0.5 * (index % 2)), from + Vector3.UP * (index * 1.1 + 0.5))
		for side: float in [-0.22, 0.22]:
			maker.box(link.translated_local(Vector3(side, 0.0, 0.0)), Vector3(0.13, 1.3, 0.13))


func _add_hanging_lamp(at: Vector3) -> void:
	var cage := NTShapeMaker.new()
	cage.color = Color(0.5, 1.0, 1.0)
	cage.lathe(Transform3D(Basis.IDENTITY, at), [Vector2(0.9, 0.9), Vector2(0.75, 1.3), Vector2(0.1, 1.9), Vector2(0.0, 2.0)], 8)
	cage.lathe(Transform3D(Basis.IDENTITY, at), [Vector2(0.0, -1.0), Vector2(0.6, -0.9), Vector2(0.7, -0.7)], 8)
	cage.add_to(self, _brass)
	var glass := NTShapeMaker.new()
	glass.lathe(Transform3D(Basis.IDENTITY, at), [Vector2(0.6, -0.7), Vector2(0.75, 0.1), Vector2(0.62, 0.9)], 8)
	var paint := _make_paint("res://train_look/shaders/nt_glow.gdshader")
	paint.set_shader_parameter("glow_color", Color(1.0, 0.55, 0.2))
	paint.set_shader_parameter("energy", 1.2)
	glass.add_to(self, paint, false)
	_add_halo(self, at, 9.0, 0.22)


func _add_lamps() -> void:
	for index in 9:
		for side: float in [-1.0, 1.0]:
			var lamp := LAMP.instantiate() as Node3D
			lamp.position = Vector3(22.0 + index * 24.0, GROUND, side * 10.6)
			# Its arm hangs over the railway.
			lamp.rotation.y = PI * 0.5 * side
			lamp.scale = Vector3.ONE * 1.15
			add_child(lamp)
			var light := lamp.position + Vector3(0.0, 4.3, -side * 1.2)
			_add_halo(self, light, 5.0, 0.35)
			if index < 4:
				_add_light(light, 13.0, 2.2)


func _add_train() -> void:
	var track := (load("res://track/track.tscn") as PackedScene).instantiate() as NTTrack
	track.points = [Vector3(TRACK_START, 0.0, 0.0), Vector3(TRACK_END, 0.0, 0.0)]
	track.closed = false
	add_child(track)
	train = (load("res://train/train.tscn") as PackedScene).instantiate() as NTTrain
	train.settings = load("res://intro/intro_train_settings.tres") as NTTrainSettings
	train.track = track
	# The train moves in physics steps, so Godot has to smooth it. The camera and the heroes move on every picture.
	train.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_ON
	add_child(train)


func _add_snowfall() -> void:
	var flake := QuadMesh.new()
	flake.size = Vector2.ONE * 0.055
	var paint := StandardMaterial3D.new()
	paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	paint.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	paint.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	paint.albedo_color = Color(0.72, 0.82, 0.98, 0.8)
	var soft := Gradient.new()
	soft.colors = [Color.WHITE, Color(1.0, 1.0, 1.0, 0.0)]
	soft.offsets = [0.35, 1.0]
	var dot := GradientTexture2D.new()
	dot.gradient = soft
	dot.fill = GradientTexture2D.FILL_RADIAL
	dot.fill_from = Vector2(0.5, 0.5)
	dot.fill_to = Vector2(1.0, 0.5)
	dot.width = 32
	dot.height = 32
	paint.albedo_texture = dot
	# Flakes right in front of the camera would be big blurs over the words.
	paint.distance_fade_mode = BaseMaterial3D.DISTANCE_FADE_PIXEL_ALPHA
	paint.distance_fade_min_distance = 2.5
	paint.distance_fade_max_distance = 5.0
	flake.material = paint
	var fall := ParticleProcessMaterial.new()
	fall.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	fall.emission_box_extents = Vector3(16.0, 9.0, 18.0)
	fall.direction = Vector3(0.2, -1.0, 0.5)
	fall.spread = 14.0
	fall.initial_velocity_min = 0.8
	fall.initial_velocity_max = 1.7
	fall.gravity = Vector3.ZERO
	fall.scale_min = 0.4
	fall.scale_max = 1.1
	var snow := GPUParticles3D.new()
	snow.name = "Snowfall"
	snow.amount = 900
	snow.lifetime = 9.0
	snow.preprocess = 9.0
	snow.process_material = fall
	snow.draw_pass_1 = flake
	snow.visibility_aabb = AABB(Vector3(-40.0, -30.0, -40.0), Vector3(80.0, 60.0, 80.0))
	add_child(snow)

	# Bigger flakes drift past the opening, to be seen from inside.
	var flurry := snow.duplicate() as GPUParticles3D
	flurry.name = "Flurry"
	flurry.amount = 1200
	var wide := fall.duplicate() as ParticleProcessMaterial
	wide.emission_box_extents = Vector3(14.0, 22.0, 34.0)
	wide.scale_min = 3.0
	wide.scale_max = 6.5
	flurry.process_material = wide
	flurry.position = Vector3(20.0, 22.0, -8.0)
	add_child(flurry)


func _add_light(at: Vector3, reach: float, energy: float, parent: Node3D = self) -> void:
	var light := OmniLight3D.new()
	light.position = at
	light.omni_range = reach
	light.omni_attenuation = 1.2
	light.light_color = LAMP_LIGHT
	light.light_energy = energy
	parent.add_child(light)


static func _add_flame(parent: Node3D, foot: Vector3, size: Vector2, paint: ShaderMaterial) -> void:
	var mesh := QuadMesh.new()
	mesh.center_offset = Vector3(0.0, 0.5, 0.0)
	var flame := MeshInstance3D.new()
	flame.mesh = mesh
	flame.material_override = paint
	flame.position = foot
	flame.scale = Vector3(size.x, size.y, 1.0)
	flame.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	flame.custom_aabb = AABB(Vector3(-1.0, 0.0, -1.0), Vector3(2.0, 1.0, 2.0))
	parent.add_child(flame)


## A halo with a fade distance goes away when the camera comes that close, so it doesn't cover the view from inside.
static func _add_halo(parent: Node3D, at: Vector3, size: float, energy: float, fade_distance := 0.0) -> void:
	var paint := _make_paint(SHADERS + "intro_halo.gdshader")
	paint.set_shader_parameter("energy", energy)
	paint.set_shader_parameter("fade_distance", fade_distance)
	var halo := MeshInstance3D.new()
	halo.mesh = QuadMesh.new()
	halo.material_override = paint
	halo.position = at
	halo.scale = Vector3.ONE * size
	halo.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(halo)


static func _make_paint(shader: String) -> ShaderMaterial:
	var paint := ShaderMaterial.new()
	paint.shader = load(shader) as Shader
	return paint


static func _make_solid(dark: Color, mid: Color, pale: Color, snow: float) -> ShaderMaterial:
	var paint := _make_paint(SHADERS + "intro_solid.gdshader")
	paint.set_shader_parameter("dark", dark)
	paint.set_shader_parameter("mid", mid)
	paint.set_shader_parameter("pale", pale)
	paint.set_shader_parameter("snow", snow)
	return paint
