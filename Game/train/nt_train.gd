@tool
class_name NTTrain
extends Node3D
## An engine and its carriages, made of plain blocks, that follow a track.
##
## Every car has a platform on top that heroes can stand, walk and fight on, and a ladder on each side.
## Bridges join the platforms. Every car rests on two points of the line, as real wheel sets do, so it turns with the curve.
## A car's X points to the front of the train and its Z to the right side.

## Wheels sit this far from the middle of a car, as a share of its length.
const WHEEL_OFFSET_SHARE := 0.35
## The rails lie this far above the ground.
const RAIL_ABOVE_GROUND := 0.24
const TRAIN_LAYER := 2

# These shape the placeholder blocks, so they aren't settings.
const PLATFORM_THICKNESS := 0.2
const BRIDGE_WIDTH := 1.7
const BRIDGE_OVERLAP := 0.4
const BRIDGE_THICKNESS := 0.06
const END_RAIL_HEIGHT := 0.6
const LADDER_WIDTH := 0.7
const LADDER_FROM_REAR := 1.7
const BODY_INSET := 0.1
const BASE_TOP := 0.7

const DARK := Color(0.2, 0.2, 0.24)
const RED := Color(0.72, 0.22, 0.18)
const RED_NOSE := Color(0.58, 0.17, 0.15)
const BLUE := Color(0.24, 0.42, 0.6)
const WINDOW := Color(0.96, 0.82, 0.52)
const PLATFORM := Color(0.5, 0.37, 0.27)
const TRIM := Color(0.74, 0.62, 0.36)
const LADDER := Color(0.98, 0.83, 0.25)

## The track to follow. Without one, the train stands still.
@export var track: NTTrack:
	set(value):
		track = value
		if is_node_ready():
			move_to_start()

@export var settings: NTTrainSettings

## Decides how far the train moves on every step. Replace it to run on coal.
var drive: NTTrainDrive

## How far the nose of the engine is along the track, in meters.
var front_distance := 0.0

var _cars: Array[StaticBody3D] = []
## The bridge behind each car, except the last one.
var _bridges: Array[StaticBody3D] = []
## How each car and bridge moved in the last step, in world space.
var _motions: Dictionary[StaticBody3D, Transform3D] = {}
var _step_seconds := 1.0 / 60.0


func _ready() -> void:
	# Heroes read where the cars are, so the train has to move first.
	process_physics_priority = -10
	add_to_group("train")
	if settings == null:
		settings = NTTrainSettings.new()
	if drive == null:
		drive = NTTrainDrive.new(settings.speed)
	rebuild()


func _physics_process(delta: float) -> void:
	if not Engine.is_editor_hint():
		advance(delta)


## Builds the cars again from the settings and puts the train at the start of its track.
func rebuild() -> void:
	for part: StaticBody3D in _cars + _bridges:
		remove_child(part)
		part.queue_free()
	_cars.clear()
	_bridges.clear()
	_motions.clear()

	for index in settings.carriage_count + 1:
		var car := _add_part()
		_cars.append(car)
		# The dark base shows where the wheels are until the real models are used.
		_add_block(car, Vector3(0.0, BASE_TOP * 0.5, 0.0), Vector3(get_car_length(index) * 0.95, BASE_TOP, settings.width * 0.8), DARK)
		if index == 0:
			_build_engine(car)
		else:
			_build_carriage(car)
		_build_platform(car, index)
		if index < settings.carriage_count:
			var bridge := _add_part()
			_bridges.append(bridge)
			_add_block(bridge, Vector3.ZERO, Vector3(settings.gap + BRIDGE_OVERLAP * 2.0, BRIDGE_THICKNESS, BRIDGE_WIDTH), TRIM)
	move_to_start()


## Puts the whole train on the start of its track. Its nose then starts one train length in.
func move_to_start() -> void:
	if track == null or _cars.is_empty():
		return
	front_distance = get_train_length()
	if front_distance > track.get_length():
		push_warning("%s is longer than its track, so some cars will overlap." % name)
		front_distance = track.get_length()
	_place_cars()
	for part: StaticBody3D in _cars + _bridges:
		_motions[part] = Transform3D.IDENTITY
		if part.is_inside_tree():
			part.reset_physics_interpolation()


## Moves the train as far as its drive says. On an open line it stops with its nose at the end.
func advance(delta: float) -> void:
	_step_seconds = delta
	drive.track_left = get_track_left()
	var distance := drive.advance(delta)
	if is_stopped():
		drive.stop_moving()
		distance = 0.0
	if distance == 0.0:
		for part in _motions:
			_motions[part] = Transform3D.IDENTITY
		return
	front_distance += distance
	# Wrapping keeps the number small, so a long run doesn't lose precision.
	front_distance = fposmod(front_distance, track.get_length()) if track.closed else minf(front_distance, track.get_length())
	_place_cars()


## Returns true if the train can't move, because it has no track or has reached the end of it.
func is_stopped() -> bool:
	return track == null or track.get_length() <= 0.0 or (not track.closed and front_distance >= track.get_length())


## Returns how much track is left in front of the train, in meters. A closed line never ends.
func get_track_left() -> float:
	if track == null:
		return 0.0
	return INF if track.closed else maxf(track.get_length() - front_distance, 0.0)


## Returns the speed now, in meters per second.
func get_speed() -> float:
	return 0.0 if is_stopped() else drive.get_speed()


## Returns the length from the nose of the engine to the tail of the last carriage, in meters.
func get_train_length() -> float:
	return settings.engine_length + settings.carriage_count * (settings.carriage_length + settings.gap)


## Returns the number of cars, counting the engine.
func get_car_count() -> int:
	return _cars.size()


## Returns a car. Car 0 is the engine. Its origin is in the middle of the car, on top of the rails.
## Add a child to it to make something ride along.
func get_car(index: int) -> StaticBody3D:
	return _cars[index]


## Returns the length of a car in meters.
func get_car_length(index: int) -> float:
	return settings.engine_length if index == 0 else settings.carriage_length


## Returns the distance along the track of a car's front or rear wheels, in meters.
func get_wheel_distance(index: int, front_wheels: bool) -> float:
	var middle := front_distance - settings.engine_length * 0.5
	if index > 0:
		middle = front_distance - settings.engine_length - index * (settings.carriage_length + settings.gap) + settings.carriage_length * 0.5
	return middle + (1.0 if front_wheels else -1.0) * get_car_length(index) * WHEEL_OFFSET_SHARE


## Returns the middle of a car's platform, on its surface, in world space.
func get_platform_transform(index: int) -> Transform3D:
	return _cars[index].global_transform.translated_local(Vector3(_get_platform_middle(index), settings.platform_height, 0.0))


## Returns the length (X) and width (Y) of a car's platform in meters.
func get_platform_size(index: int) -> Vector2:
	return Vector2(get_car_length(index) - (settings.engine_nose if index == 0 else 0.0), settings.width)


## Returns the car whose platform is under a pair of feet, or -1. Someone in the air above it counts.
func find_platform_under(feet: Vector3) -> int:
	for index in _cars.size():
		var local := get_platform_transform(index).affine_inverse() * feet
		var half := get_platform_size(index) * 0.5
		if absf(local.x) <= half.x and absf(local.z) <= half.y and local.y > -PLATFORM_THICKNESS:
			return index
	return -1


## Returns the place on the engine's platform where someone stands to feed the fire.
func get_fire_place() -> Vector3:
	return get_platform_transform(0) * Vector3(get_platform_size(0).x * 0.5 - 0.7, 0.0, 0.0)


## Returns a point on a ladder in world space. The height is above the rails, and out is how far from the side of the car.
func get_ladder_point(ladder: NTLadder, height: float, out: float) -> Vector3:
	return _cars[ladder.car_index].global_transform * Vector3(
		LADDER_FROM_REAR - get_car_length(ladder.car_index) * 0.5,
		height,
		ladder.get_side() * (settings.width * 0.5 + out))


## Returns the closest ladder that feet can reach from the ground or from a platform, or null.
func find_ladder(feet: Vector3, reach: float) -> NTLadder:
	var closest := reach
	var found: NTLadder = null
	for index in _cars.size():
		var local := _cars[index].global_transform.affine_inverse() * feet
		# Someone falling past the middle of a ladder can't grab it.
		var on_platform := absf(local.y - settings.platform_height) < 0.3
		var on_ground := local.y < 0.6
		if not on_platform and not on_ground:
			continue
		# The body of the car is between the ground and the ladder on the other side.
		var ladder := NTLadder.new(index, local.z > 0.0)
		var offset := get_ladder_point(ladder, 0.0, 0.0) - feet
		var distance := Vector2(offset.x, offset.z).length()
		if distance < closest:
			closest = distance
			found = ladder
	return found


## Returns true if a physics body is a car or bridge of this train.
func is_part(body: Object) -> bool:
	return body is StaticBody3D and _motions.has(body as StaticBody3D)


## Returns how a car or bridge moved in the last step. Multiply a world position by it to ride along.
func get_motion(part: StaticBody3D) -> Transform3D:
	return _motions.get(part, Transform3D.IDENTITY)


## Returns how fast a point on a car or bridge moves, in meters per second.
func get_velocity_at(part: StaticBody3D, point: Vector3) -> Vector3:
	return (point - get_motion(part).affine_inverse() * point) / _step_seconds


## Returns the move that takes someone out of the way of the train, or zero if they aren't in its way.
## The train doesn't push anyone by itself, because it is placed on the track and not moved by physics.
func get_move_out_of_the_way(feet: Vector3, radius: float, delta: float) -> Vector3:
	const NOSE_DEPTH := 0.6
	const SIDE_SPEED := 4.0
	for index in _cars.size():
		var car := _cars[index].global_transform
		var local := car.affine_inverse() * feet
		var in_front := get_car_length(index) * 0.5 + radius - absf(local.x)
		var in_side := settings.width * 0.5 - BODY_INSET + radius - absf(local.z)
		if in_front <= 0.0 or in_side <= 0.0 or local.y > settings.platform_height - PLATFORM_THICKNESS:
			continue
		var side := -1.0 if local.z < 0.0 else 1.0
		if local.x > 0.0 and in_front < NOSE_DEPTH and in_side > in_front:
			# Carried along by the nose, someone also slides to the side, so they aren't stuck in front of it forever.
			return car.basis * Vector3(in_front, 0.0, side * SIDE_SPEED * delta)
		return car.basis * Vector3(0.0, 0.0, side * in_side)
	return Vector3.ZERO


func _get_platform_middle(index: int) -> float:
	return settings.engine_nose * -0.5 if index == 0 else 0.0


func _place_cars() -> void:
	for index in _cars.size():
		var front := track.get_point_at(get_wheel_distance(index, true))
		var rear := track.get_point_at(get_wheel_distance(index, false))
		_move_part(_cars[index], Transform3D(NTTrack.basis_along(front - rear), (front + rear) * 0.5))
	for index in _bridges.size():
		var ahead := _cars[index].global_transform * Vector3(get_car_length(index) * -0.5, settings.platform_height, 0.0)
		var behind := _cars[index + 1].global_transform * Vector3(get_car_length(index + 1) * 0.5, settings.platform_height, 0.0)
		_move_part(_bridges[index], Transform3D(NTTrack.basis_along(ahead - behind), (ahead + behind) * 0.5))


func _move_part(part: StaticBody3D, now: Transform3D) -> void:
	_motions[part] = now * part.global_transform.affine_inverse()
	part.global_transform = now


## Cars are static bodies on purpose. Godot moves those at once, but it moves animatable bodies one step later,
## and then heroes would stand on where the car was.
func _add_part() -> StaticBody3D:
	var part := StaticBody3D.new()
	part.collision_layer = TRAIN_LAYER
	part.collision_mask = 0
	add_child(part)
	_motions[part] = Transform3D.IDENTITY
	return part


func _add_block(part: StaticBody3D, center: Vector3, size: Vector3, color: Color, solid := true) -> void:
	NTLook.add_box(part, center, size, color)
	if solid:
		var box := BoxShape3D.new()
		box.size = size
		var shape := CollisionShape3D.new()
		shape.shape = box
		shape.position = center
		part.add_child(shape)


func _build_engine(car: StaticBody3D) -> void:
	var front := settings.engine_length * 0.5
	var nose := settings.engine_nose
	var top := settings.platform_height
	var body_width := settings.width - BODY_INSET * 2.0
	var body_top := top - PLATFORM_THICKNESS
	_add_block(car, Vector3(nose * -0.5, (BASE_TOP + body_top) * 0.5, 0.0), Vector3(settings.engine_length - nose - 0.2, body_top - BASE_TOP, body_width), RED)
	_add_block(car, Vector3(front - nose * 0.5, (BASE_TOP + top) * 0.5, 0.0), Vector3(nose, top - BASE_TOP, body_width * 0.8), RED_NOSE)
	_add_block(car, Vector3(front - 0.35, top + 0.6, 0.0), Vector3(0.6, 1.2, 0.6), DARK)
	_add_block(car, Vector3(front + 0.1, 0.35, 0.0), Vector3(0.4, 0.4, body_width * 0.9), DARK, false)


func _build_carriage(car: StaticBody3D) -> void:
	var length := settings.carriage_length
	var body_width := settings.width - BODY_INSET * 2.0
	var body_top := settings.platform_height - PLATFORM_THICKNESS
	_add_block(car, Vector3(0.0, (BASE_TOP + body_top) * 0.5, 0.0), Vector3(length - 0.2, body_top - BASE_TOP, body_width), BLUE)

	# Lit windows and a door on both sides make it read as a passenger car.
	var first_window := LADDER_FROM_REAR - length * 0.5 + 1.3
	var door := length * 0.5 - 0.9
	var window_count := maxi(1, floori((door - 0.7 - first_window) / 1.1) + 1)
	for side: float in [-0.5, 0.5]:
		for index in window_count:
			_add_block(car, Vector3(first_window + index * 1.1, body_top - 0.7, side * body_width), Vector3(0.8, 0.8, 0.06), WINDOW, false)
		_add_block(car, Vector3(door, 1.65, side * body_width), Vector3(0.85, 1.8, 0.06), TRIM, false)


func _build_platform(car: StaticBody3D, index: int) -> void:
	var size := get_platform_size(index)
	var middle := _get_platform_middle(index)
	var top := settings.platform_height
	_add_block(car, Vector3(middle, top - PLATFORM_THICKNESS * 0.5, 0.0), Vector3(size.x, PLATFORM_THICKNESS, size.y), PLATFORM)

	# Low rails at the ends keep people out of the gap between two cars. The sides stay open, for ladders and quick exits.
	for end: float in [-0.5, 0.5]:
		var x := middle + end * (size.x - 0.1)
		var y := top + END_RAIL_HEIGHT * 0.5
		var has_bridge := index > 0 if end > 0.0 else index < settings.carriage_count
		if has_bridge:
			var rail := (size.y - BRIDGE_WIDTH - 0.2) * 0.5
			for side: float in [-0.5, 0.5]:
				_add_block(car, Vector3(x, y, side * (size.y - rail)), Vector3(0.1, END_RAIL_HEIGHT, rail), TRIM)
		else:
			_add_block(car, Vector3(x, y, 0.0), Vector3(0.1, END_RAIL_HEIGHT, size.y), TRIM)

	# The ladders aren't solid, so nobody gets caught on them while running past.
	var ladder_x := LADDER_FROM_REAR - get_car_length(index) * 0.5
	var ladder_height := top + RAIL_ABOVE_GROUND - 0.1
	for side: float in [-1.0, 1.0]:
		var z := side * (size.y * 0.5 + 0.06)
		for post: float in [-0.5, 0.5]:
			_add_block(car, Vector3(ladder_x + post * LADDER_WIDTH, top - ladder_height * 0.5 + 0.04, z), Vector3(0.08, ladder_height, 0.1), LADDER, false)
		var rung := top - 0.2
		while rung > 0.0:
			_add_block(car, Vector3(ladder_x, rung, z), Vector3(LADDER_WIDTH, 0.08, 0.08), LADDER, false)
			rung -= 0.4
		# A bright patch marks the top of the ladder for someone looking down from the camera.
		_add_block(car, Vector3(ladder_x, top + 0.01, side * (size.y * 0.5 - 0.3)), Vector3(LADDER_WIDTH, 0.03, 0.6), LADDER, false)
