@tool
class_name NTTrain
extends Node3D
## The train: an engine and its carriages, which follow a track. The model is TiamDesigns's, from Art/Train.
##
## Every car has a flat deck on top that heroes can stand, walk and fight on, and four ladders on its sloped sides.
## Gangways join the decks. Every car rests on two points of the line, above its wheels, so it turns and tilts with the track.
## A car's X points to the front of the train and its Z to the right side. Car 0 is the engine.

## The wheels sit this far in front of and behind the middle of a car.
const WHEEL_OFFSET := 4.9
const WHEEL_RADIUS := 0.47
## The rails lie this far above the ground.
const RAIL_ABOVE_GROUND := 0.24
const TRAIN_LAYER := 2

# The shape of the hull, from Art/Train/build/nt_dims.py. The sides lean in from the waist up to the deck.
const WAIST_HEIGHT := 1.6
const WAIST_HALF_WIDTH := 6.6
## The doors and their folded ramps stick out this much further than the waist.
const DOOR_DEPTH := 0.7
## The engine gets narrower from here to the tip of its prow.
const PROW_START := 7.5
## The corners of a deck are cut back from this far off the middle, so the cars can turn.
const GANGWAY_HALF_WIDTH := 1.5
const CORNER_CUT := 0.268
## Ladders sit this far in front of and behind the middle of a car.
const LADDER_OFFSET := 5.1
## The hole in the engine's deck, over the fire.
const FIRE_HOLE := Vector3(3.4, 4.4, 0.0)
## Heroes fall through a deck that is lower than this under their feet.
const DECK_THICKNESS := 0.2

const ENGINE: PackedScene = preload("res://train/models/SM_Engine_Hull.fbx")
const HATCH_LID: PackedScene = preload("res://train/models/SM_Engine_HatchLid.fbx")
const CARRIAGE: PackedScene = preload("res://train/models/SM_Carriage_Hull.fbx")
const DOOR: PackedScene = preload("res://train/models/SM_Carriage_Door.fbx")
const RAMP: PackedScene = preload("res://train/models/SM_Carriage_Ramp.fbx")
const END_RAIL: PackedScene = preload("res://train/models/SM_Train_EndRail.fbx")
const GANGWAY: PackedScene = preload("res://train/models/SM_Train_Gangway.fbx")
const BOGIE: PackedScene = preload("res://train/models/SM_Train_Bogie.fbx")
const WHEELSET: PackedScene = preload("res://train/models/SM_Train_Wheelset.fbx")
const BALLISTA_BASE: PackedScene = preload("res://train/models/SM_Train_Ballista_Base.fbx")
const BALLISTA_HEAD: PackedScene = preload("res://train/models/SM_Train_Ballista_Head.fbx")

## The track to follow. Without one, the train stands still.
@export var track: NTTrack:
	set(value):
		track = value
		if is_node_ready():
			move_to_start()

@export var settings: NTTrainSettings

## Decides how far the train moves on every step. Replace it to run on coal.
var drive: NTTrainDrive

## How far the tip of the prow is along the track, in meters.
var front_distance := 0.0

var _cars: Array[StaticBody3D] = []
## The gangway behind each car, except the last one.
var _gangways: Array[StaticBody3D] = []
## How each car and gangway moved in the last step, in world space.
var _motions: Dictionary[StaticBody3D, Transform3D] = {}
var _step_seconds := 1.0 / 60.0
## The front and rear wheels of every car. They turn in bends.
var _bogies: Array[Node3D] = []
var _wheels: Array[Node3D] = []
var _wheel_angle := 0.0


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
	for part: StaticBody3D in _cars + _gangways:
		remove_child(part)
		part.queue_free()
	_cars.clear()
	_gangways.clear()
	_motions.clear()
	_bogies.clear()
	_wheels.clear()

	for index in settings.carriage_count + 1:
		var car := _add_part()
		_cars.append(car)
		if index == 0:
			_build_engine(car)
		else:
			_build_carriage(car, index)
		_build_wheels(car)
		if index < settings.carriage_count:
			var gangway := _add_part()
			_gangways.append(gangway)
			NTModel.add_to(gangway, GANGWAY)
	move_to_start()


## Puts the whole train on the start of its track. The tip of its prow then starts one train length in.
func move_to_start() -> void:
	if track == null or _cars.is_empty():
		return
	front_distance = get_train_length()
	if front_distance > track.get_length():
		push_warning("%s is longer than its track, so some cars will overlap." % name)
		front_distance = track.get_length()
	_place_cars()
	for part: StaticBody3D in _cars + _gangways:
		_motions[part] = Transform3D.IDENTITY
		if part.is_inside_tree():
			part.reset_physics_interpolation()


## Moves the train as far as its drive says, forward or back. On an open line it stops at the ends.
func advance(delta: float) -> void:
	_step_seconds = delta
	drive.track_left = get_track_left()
	drive.track_behind = get_track_behind()
	drive.slope = get_slope()
	var wanted := drive.advance(delta)
	var distance := clampf(wanted, -get_track_behind(), get_track_left())
	if distance == 0.0:
		if wanted != 0.0 or is_stopped():
			drive.stop_moving()
		for part in _motions:
			_motions[part] = Transform3D.IDENTITY
		return
	front_distance += distance
	# Wrapping keeps the number small, so a long run doesn't lose precision.
	if track.closed:
		front_distance = fposmod(front_distance, track.get_length())
	_wheel_angle = fposmod(_wheel_angle + distance / WHEEL_RADIUS, TAU)
	_place_cars()


## Returns true if the train can't go forward, because it has no track or has reached the end of it.
func is_stopped() -> bool:
	return get_track_left() <= 0.0


## Returns how much track is left in front of the train, in meters. A closed line never ends.
func get_track_left() -> float:
	if track == null or track.get_length() <= 0.0:
		return 0.0
	return INF if track.closed else maxf(track.get_length() - front_distance, 0.0)


## Returns how far the train can roll back before its last car leaves the track, in meters. A closed line never ends.
func get_track_behind() -> float:
	if track == null or track.get_length() <= 0.0:
		return 0.0
	return INF if track.closed else maxf(front_distance - get_train_length(), 0.0)


## Returns how steep the track under the whole train is, in meters up for every meter forward. Below zero is downhill.
func get_slope() -> float:
	if track == null or track.get_length() <= 0.0:
		return 0.0
	var front := get_wheel_distance(0, true)
	var rear := get_wheel_distance(settings.carriage_count, false)
	return (track.get_point_at(front).y - track.get_point_at(rear).y) / (front - rear)


## Returns the speed now, in meters per second. Below zero, the train rolls back.
func get_speed() -> float:
	var speed := drive.get_speed()
	return 0.0 if (speed > 0.0 and get_track_left() <= 0.0) or (speed < 0.0 and get_track_behind() <= 0.0) else speed


## Returns the length from the tip of the prow to the tail of the last carriage, in meters.
func get_train_length() -> float:
	return settings.engine_length + settings.carriage_count * (settings.carriage_length + settings.gap)


## Returns the number of cars, counting the engine.
func get_car_count() -> int:
	return _cars.size()


## Returns a car. Car 0 is the engine. Its origin is in the middle of the car, on top of the rails.
## Add a child to it to make something ride along.
func get_car(index: int) -> StaticBody3D:
	return _cars[index]


## Returns the length of a car in meters, without the prow of the engine.
func get_car_length(_index: int) -> float:
	return settings.carriage_length


## Returns the distance along the track of a car's front or rear wheels, in meters.
func get_wheel_distance(index: int, front_wheels: bool) -> float:
	var middle := front_distance - settings.engine_nose - settings.carriage_length * 0.5 - index * (settings.carriage_length + settings.gap)
	return middle + (WHEEL_OFFSET if front_wheels else -WHEEL_OFFSET)


## Returns the middle of a car's deck, on its surface, in world space.
func get_platform_transform(index: int) -> Transform3D:
	return _cars[index].global_transform.translated_local(Vector3.UP * settings.platform_height)


## Returns the length (X) and width (Y) of a car's deck in meters. Its corners are cut off.
func get_platform_size(index: int) -> Vector2:
	return Vector2(get_car_length(index), settings.width)


## Returns the car whose deck is under a pair of feet, or -1. Someone in the air above it counts.
func find_platform_under(feet: Vector3) -> int:
	for index in _cars.size():
		var local := get_platform_transform(index).affine_inverse() * feet
		var half_length := settings.carriage_length * 0.5 - maxf(absf(local.z) - GANGWAY_HALF_WIDTH, 0.0) * CORNER_CUT
		if absf(local.x) <= half_length and absf(local.z) <= settings.width * 0.5 and local.y > -DECK_THICKNESS:
			return index
	return -1


## Returns the place on the engine's deck where someone stands to feed the fire, on the right side of the hole.
func get_fire_place() -> Vector3:
	return _cars[0].global_transform * (FIRE_HOLE + Vector3(0.0, 0.0, 2.0))


## Returns the middle of the coal fire, at the bottom of the hole in the engine's deck.
func get_fire_position() -> Vector3:
	return _cars[0].global_transform * (FIRE_HOLE + Vector3.DOWN * 1.3)


## Returns the point above the hole in the engine's deck where fuel drops in.
func get_fuel_drop() -> Vector3:
	return _cars[0].global_transform * NTModel.get_socket(ENGINE, "FuelDrop").origin


## Returns the middle of a free spot for a table on a carriage's deck, on its surface, in world space.
## It has room for 2 meters along the car and 1 meter across, beside the right railing and off the walking lane.
## On the last carriage the station is in the middle, so the spot is further to the front.
func get_table_place(index: int) -> Transform3D:
	return get_platform_transform(index).translated_local(Vector3(3.6 if index == settings.carriage_count else 1.5, 0.0, 3.9))


## Returns a point on a ladder in world space. The height is above the rails, and out is how far from the side of the car.
func get_ladder_point(ladder: NTLadder, height: float, out: float) -> Vector3:
	return _cars[ladder.car_index].global_transform * Vector3(
		LADDER_OFFSET if ladder.near_front else -LADDER_OFFSET,
		height,
		ladder.get_side() * (get_half_width_at(height) + out))


## Returns false for a ladder that ends behind a station, where nobody can step onto the deck.
func is_ladder_free(ladder: NTLadder) -> bool:
	return ladder.near_front or not _has_station_at_rear(ladder.car_index)


## Returns how far the side of the hull is from the middle of the car at a height above the rails, in meters.
static func get_half_width_at(height: float) -> float:
	const DECK_HEIGHT := 4.4
	const DECK_HALF_WIDTH := 5.0
	return lerpf(WAIST_HALF_WIDTH, DECK_HALF_WIDTH, clampf(inverse_lerp(WAIST_HEIGHT, DECK_HEIGHT, height), 0.0, 1.0))


## Returns the closest ladder that feet can reach from the ground or from a deck, or null.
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
		# The body of the car is between the ground and the ladders on the other side.
		var ladder := NTLadder.new(index, local.z > 0.0, local.x > 0.0)
		if not is_ladder_free(ladder):
			continue
		var offset := get_ladder_point(ladder, local.y, 0.0) - feet
		var distance := offset.length()
		if distance < closest:
			closest = distance
			found = ladder
	return found


## Returns true if a physics body is a car or gangway of this train.
func is_part(body: Object) -> bool:
	return body is StaticBody3D and _motions.has(body as StaticBody3D)


## Returns how a car or gangway moved in the last step. Multiply a world position by it to ride along.
func get_motion(part: StaticBody3D) -> Transform3D:
	return _motions.get(part, Transform3D.IDENTITY)


## Returns how fast a point on a car or gangway moves, in meters per second.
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
		if local.y > settings.platform_height - DECK_THICKNESS:
			continue
		var in_front := settings.carriage_length * 0.5 + radius - absf(local.x)
		var in_side := _get_half_width_beside(index, local) + radius - absf(local.z)
		var is_beside_prow := index == 0 and local.x > 0.0 and local.x < settings.carriage_length * 0.5 + settings.engine_nose
		if in_side <= 0.0 or (in_front <= 0.0 and not is_beside_prow):
			continue
		var side := -1.0 if local.z < 0.0 else 1.0
		if not is_beside_prow and local.x > 0.0 and in_front < NOSE_DEPTH and in_side > in_front:
			# Carried along by the front of a car, someone also slides to the side, so they aren't stuck there forever.
			return car.basis * Vector3(in_front, 0.0, side * SIDE_SPEED * delta)
		# The prow is a plow. It gets wider, so it moves people to the side bit by bit.
		return car.basis * Vector3(0.0, 0.0, side * in_side)
	return Vector3.ZERO


## Returns how far the outside of a car is from its middle, next to a point in the car's space.
func _get_half_width_beside(index: int, local: Vector3) -> float:
	if index == 0 and local.x > PROW_START:
		return WAIST_HALF_WIDTH * clampf(inverse_lerp(settings.carriage_length * 0.5 + settings.engine_nose, PROW_START, local.x), 0.0, 1.0)
	var doors := 0.0
	if index > 0 and local.y < WAIST_HEIGHT:
		doors = DOOR_DEPTH * clampf(4.6 - absf(local.x), 0.0, 1.0)
	return get_half_width_at(local.y) + doors


func _place_cars() -> void:
	for index in _cars.size():
		var front := track.get_point_at(get_wheel_distance(index, true))
		var rear := track.get_point_at(get_wheel_distance(index, false))
		var car := Transform3D(NTTrack.basis_along(front - rear), (front + rear) * 0.5)
		_move_part(_cars[index], car)
		for end in 2:
			var at := get_wheel_distance(index, end == 0)
			var along := track.get_point_at(at + 0.5) - track.get_point_at(at - 0.5)
			_bogies[index * 2 + end].basis = car.basis.inverse() * NTTrack.basis_along(along)
	for wheels in _wheels:
		wheels.rotation.z = -_wheel_angle
	for index in _gangways.size():
		var end := Vector3(settings.carriage_length * 0.5, settings.platform_height + 0.02, 0.0)
		var ahead := _cars[index].global_transform * (end * Vector3(-1.0, 1.0, 1.0))
		var behind := _cars[index + 1].global_transform * end
		_move_part(_gangways[index], Transform3D(NTTrack.basis_along(ahead - behind), (ahead + behind) * 0.5))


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


func _build_engine(car: StaticBody3D) -> void:
	NTModel.add_to(car, ENGINE)
	for lid: String in ["FuelLid_F", "FuelLid_R"]:
		_add_lid(car, NTModel.get_socket(ENGINE, lid))
	for side: String in ["L", "R"]:
		_add_ballista(car, NTModel.get_socket(ENGINE, "Ballista_" + side))
	# The hole is deeper than a jump. An unseen lid keeps heroes from falling in and getting stuck.
	var lid := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(2.4, 0.2, 2.4)
	lid.shape = box
	lid.position = FIRE_HOLE + Vector3.UP * 0.1
	car.add_child(lid)


## The open lids lie 32 cm above the deck. That is too high to step on, so their collision has sloped edges to run up.
func _add_lid(car: StaticBody3D, place: Transform3D) -> void:
	const SLOPE := 0.4
	NTModel.add_to(car, HATCH_LID, place, false)
	var shape := ConvexPolygonShape3D.new()
	var points := PackedVector3Array()
	for side: float in [-1.0, 1.0]:
		points.append(Vector3(side * 1.3, 0.16, -1.25))
		points.append(Vector3(side * 1.3, 0.16, 0.0))
		points.append(Vector3(side * (1.3 + SLOPE), -0.16, -1.25 - SLOPE))
		points.append(Vector3(side * (1.3 + SLOPE), -0.16, 0.0))
	shape.points = points
	var solid := CollisionShape3D.new()
	solid.shape = shape
	solid.transform = place
	car.add_child(solid)


func _build_carriage(car: StaticBody3D, index: int) -> void:
	NTModel.add_to(car, CARRIAGE)
	for side: String in ["L", "R"]:
		# The doors are closed and the ramps folded up, because the train is moving. Neither is solid.
		var door := NTModel.get_socket(CARRIAGE, "Door_" + side)
		for half: float in [-0.8, 0.8]:
			NTModel.add_to(car, DOOR, door.translated_local(Vector3(half, 0.0, 0.0)), false)
		NTModel.add_to(car, RAMP, NTModel.get_socket(CARRIAGE, "Ramp_" + side).rotated_local(Vector3.RIGHT, deg_to_rad(83.0)), false)

	var is_last := index == settings.carriage_count
	var station_place := NTModel.get_socket(CARRIAGE, "Station")
	if is_last:
		NTModel.add_to(car, END_RAIL, NTModel.get_socket(CARRIAGE, "EndRail"))
		for side: String in ["L", "R"]:
			_add_ballista(car, NTModel.get_socket(CARRIAGE, "RearBallista_" + side))
		# The ballistas need the station's usual place, so it moves to the middle.
		station_place.origin.x = 0.0
	if _has_station(index):
		NTModel.add_to(car, settings.stations[index - 1], station_place)


func _has_station(index: int) -> bool:
	return index > 0 and index <= settings.stations.size() and settings.stations[index - 1] != null


## The last carriage has its station in the middle, so its ladders are all free.
func _has_station_at_rear(index: int) -> bool:
	return index < settings.carriage_count and _has_station(index)


func _add_ballista(car: StaticBody3D, place: Transform3D) -> void:
	NTModel.add_to(car, BALLISTA_BASE, place)
	NTModel.add_to(car, BALLISTA_HEAD, place * NTModel.get_socket(BALLISTA_BASE, "BallistaHead"))


func _build_wheels(car: StaticBody3D) -> void:
	for end: float in [1.0, -1.0]:
		# Both sides turn around the line in the middle, so the wheels stay on the rails in a bend.
		var bogies := Node3D.new()
		bogies.position.x = end * WHEEL_OFFSET
		car.add_child(bogies)
		_bogies.append(bogies)
		for side: float in [-1.0, 1.0]:
			var bogie := NTModel.add_to(bogies, BOGIE, Transform3D(Basis.IDENTITY, Vector3(0.0, 0.0, side * NTTrack.TRACK_OFFSET)))
			for axle: String in ["Axle_F", "Axle_R"]:
				_wheels.append(NTModel.add_to(bogie, WHEELSET, NTModel.get_socket(BOGIE, axle)))
