@tool
class_name NTTrain
extends Node3D
## The train: an engine and its carriages, which follow a track. The model, its paint and its smoke are TiamDesigns's, from Art/Train and Art/GodotLook.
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
## The middle of the hole in the engine's deck, over the fire.
const FIRE_HOLE := Vector3(-0.3, 4.4, 0.0)
## Length (X) and width (Y) of that hole with the fence around it, and how high the fence is.
const FIRE_HOLE_SIZE := Vector2(6.6, 3.4)
const FENCE_HEIGHT := 1.0
## The top of the coal bed lies this far below the deck, and the flames stand on it.
const FIRE_DEPTH := 1.6
## Heroes fall through a deck that is lower than this under their feet.
const DECK_THICKNESS := 0.2

const ENGINE: PackedScene = preload("res://train_look/train/Godot/SM_Engine_Hull.glb")
const CARRIAGE: PackedScene = preload("res://train_look/train/Godot/SM_Carriage_Hull.glb")
const DOOR: PackedScene = preload("res://train_look/train/Godot/SM_Carriage_Door.glb")
const RAMP: PackedScene = preload("res://train_look/train/Godot/SM_Carriage_Ramp.glb")
const END_RAIL: PackedScene = preload("res://train_look/train/Godot/SM_Train_EndRail.glb")
const GANGWAY: PackedScene = preload("res://train_look/train/Godot/SM_Train_Gangway.glb")
const BOGIE: PackedScene = preload("res://train_look/train/Godot/SM_Train_Bogie.glb")
const WHEELSET: PackedScene = preload("res://train_look/train/Godot/SM_Train_Wheelset.glb")
const BALLISTA_BASE: PackedScene = preload("res://train_look/train/Godot/SM_Train_Ballista_Base.glb")
const BALLISTA_HEAD: PackedScene = preload("res://train_look/train/Godot/SM_Train_Ballista_Head.glb")
const DECK_BOILER: PackedScene = preload("res://train_look/train/Godot/SM_Train_DeckBoiler.glb")
const SIGNAL_LAMP: PackedScene = preload("res://train_look/train/Godot/SM_Train_SignalLamp.glb")
const CRATES: PackedScene = preload("res://train_look/train/Godot/SM_Train_Crates.glb")
const ENGINE_AURA: PackedScene = preload("res://train_look/train/Godot/SM_Aura_Engine.glb")
const CARRIAGE_AURA: PackedScene = preload("res://train_look/train/Godot/SM_Aura_Carriage.glb")

const AURA: Shader = preload("res://train_look/shaders/nt_aura.gdshader")
## The ribbons that rise from the spirit light, along the edge of the engine and of a carriage.
const WISP: Shader = preload("res://train_look/shaders/nt_wisp.gdshader")
const ENGINE_WISPS: Mesh = preload("res://train_look/meshes/Scene_night_town_Wisps0.res")
const CARRIAGE_WISPS: Mesh = preload("res://train_look/meshes/Scene_night_town_Wisps1.res")
const AURA_PICTURE: Texture2D = preload("res://train_look/train/Textures/T_Train_Aura.png")
## Paints every model below it. It has no class name here, because the game already has its own NTLook.
const PAINTED_LOOK: GDScript = preload("res://train_look/nt_look.gd")
const RAMP_FOLD_DEGREES := 82.0
## An open ramp hangs this far below level, so its end touches the ground.
const RAMP_OPEN_DEGREES := 36.0
## Each half of a door slides from the first to the second distance, in meters from the middle of the doorway.
const DOOR_SLIDE := Vector2(0.8, 2.08)

# How it paints the train, from TiamDesigns's day and night scenes (train_look/tools/build_scenes.gd).
const DAY_LOOK: Dictionary[String, Variant] = {
	"emission_energy": 1.4, "glass_glow": 2.0, "contrast": 1.12, "weather": 0.9, "glint": 0.5, "shine": 1.35, "shine_color": Color(1.0, 0.88, 0.66)}
const NIGHT_LOOK: Dictionary[String, Variant] = {
	"emission_energy": 1.9, "glass_glow": 3.0, "contrast": 1.12, "weather": 0.9, "glint": 0.4, "shine": 1.15, "shine_color": Color(1.0, 0.80, 0.52)}

## The track to follow. Without one, the train stands still.
@export var track: NTTrack:
	set(value):
		track = value
		if is_node_ready():
			move_to_start()

@export var settings: NTTrainSettings

## Decides how far the train moves on every step. Replace it to run on coal.
var drive: NTTrainDrive
## The fire in the engine. It burns orange until something changes it, and also lights the windows and the spirit light.
var furnace: NTFurnaceFire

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
var _effects: Array[NTTrainEffects] = []
## One material for every car, so the wisps are swept back together.
var _wisps := ShaderMaterial.new()
## Every half door and every ramp, with the place it has while closed.
var _doors: Array[Array] = []
var _ramps: Array[Array] = []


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
	_effects.clear()
	_cars.clear()
	_gangways.clear()
	_motions.clear()
	_bogies.clear()
	_wheels.clear()
	_doors.clear()
	_ramps.clear()
	_wisps.shader = WISP
	furnace = NTFurnaceFire.new()
	furnace.transform = Transform3D(NTModel.GLB_TO_GAME, FIRE_HOLE + Vector3.DOWN * FIRE_DEPTH)

	for index in settings.carriage_count + 1:
		var car := _add_part()
		_cars.append(car)
		var looks := _make_looks()
		if index == 0:
			_build_engine(car, looks)
		else:
			_build_carriage(car, looks, index)
		_build_wheels(car, looks)
		_add_effects(car, looks, index)
		# The look paints everything below it when it enters the tree, so it comes last.
		car.add_child(looks)
		furnace.painters.append(looks)
		if index < settings.carriage_count:
			var gangway := _add_part()
			_gangways.append(gangway)
			var gangway_looks := _make_looks()
			NTModel.add_to(gangway, GANGWAY, Transform3D.IDENTITY, true, gangway_looks)
			gangway.add_child(gangway_looks)
	_cars[0].add_child(furnace)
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
	for effects in _effects:
		effects.set_moving(absf(get_speed()) > 0.5)
	_wisps.set_shader_parameter("drag", clampf(absf(get_speed()) / maxf(settings.speed, 0.1), 0.0, 1.0))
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


## Slides the doors apart and lets the ramps down. 0 is closed for the ride, and 1 is open. The ramp left out stays up, such as beside a platform.
func set_doors_open(share: float, closed_car := -1, closed_side := "") -> void:
	for door: Array in _doors:
		(door[0] as Node3D).transform = (door[1] as Transform3D).translated_local(Vector3(door[2] * lerpf(DOOR_SLIDE.x, DOOR_SLIDE.y, share), 0.0, 0.0))
	for ramp: Array in _ramps:
		var open := 0.0 if ramp[3] == closed_car and ramp[2] == closed_side else share
		(ramp[0] as Node3D).transform = (ramp[1] as Transform3D).rotated_local(Vector3.RIGHT, deg_to_rad(lerpf(-RAMP_FOLD_DEGREES, RAMP_OPEN_DEGREES, open)))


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


## Returns the place on the engine's deck where someone stands to feed the fire, outside the fence on the right side of the hole.
func get_fire_place() -> Vector3:
	return _cars[0].global_transform * (FIRE_HOLE + Vector3(0.0, 0.0, FIRE_HOLE_SIZE.y * 0.5 + 0.5))


## Returns the middle of the coal fire, at the bottom of the hole in the engine's deck.
func get_fire_position() -> Vector3:
	return _cars[0].global_transform * (FIRE_HOLE + Vector3.DOWN * 1.9)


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


func _make_looks() -> Node3D:
	var looks: Node3D = PAINTED_LOOK.new()
	var values := NIGHT_LOOK if settings.is_night else DAY_LOOK
	for value in values:
		looks.set(value, values[value])
	looks.set("aura_strength", settings.aura_strength)
	return looks


func _build_engine(car: StaticBody3D, looks: Node3D) -> void:
	NTModel.add_to(car, ENGINE, Transform3D.IDENTITY, true, looks)
	_add_aura(looks, ENGINE_AURA, ENGINE_WISPS)
	# The fence is higher than a jump, so someone inside it would be stuck. An unseen lid keeps everybody out.
	var lid := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(FIRE_HOLE_SIZE.x, FENCE_HEIGHT, FIRE_HOLE_SIZE.y)
	lid.shape = box
	lid.position = FIRE_HOLE + Vector3.UP * FENCE_HEIGHT * 0.5
	car.add_child(lid)


func _build_carriage(car: StaticBody3D, looks: Node3D, index: int) -> void:
	NTModel.add_to(car, CARRIAGE, Transform3D.IDENTITY, true, looks)
	_add_aura(looks, CARRIAGE_AURA, CARRIAGE_WISPS)
	NTModel.add_to(car, SIGNAL_LAMP, NTModel.get_socket(CARRIAGE, "SignalLamp"), true, looks)
	for side: String in ["L", "R"]:
		# The doors are closed and the ramps folded up, because the train is moving. Neither is solid.
		var door := NTModel.get_socket(CARRIAGE, "Door_" + side)
		for half: float in [-0.8, 0.8]:
			_doors.append([NTModel.add_to(car, DOOR, door.translated_local(Vector3(half, 0.0, 0.0)), false, looks), door, signf(half)])
		var ramp := NTModel.get_socket(CARRIAGE, "Ramp_" + side)
		_ramps.append([NTModel.add_to(car, RAMP, ramp.rotated_local(Vector3.RIGHT, deg_to_rad(-RAMP_FOLD_DEGREES)), false, looks), ramp, side, index])

	var is_last := index == settings.carriage_count
	var station_place := NTModel.get_socket(CARRIAGE, "Station")
	if is_last:
		NTModel.add_to(car, END_RAIL, NTModel.get_socket(CARRIAGE, "EndRail"), true, looks)
		for side: String in ["L", "R"]:
			_add_ballista(car, looks, NTModel.get_socket(CARRIAGE, "RearBallista_" + side))
		# The ballistas need the station's usual place, so it moves to the middle.
		station_place.origin.x = 0.0
	if _has_boiler(index):
		NTModel.add_to(car, DECK_BOILER, NTModel.get_socket(CARRIAGE, "DeckBoiler"), true, looks)
	elif _has_station(index):
		NTModel.add_to(car, settings.stations[index - 1], station_place, true, looks)
		if not is_last and settings.has_crates_beside(index):
			NTModel.add_to(car, CRATES, NTModel.get_socket(CARRIAGE, "Crates"), true, looks)


## The spirit light of a car: a sheet on the ground and wisps that rise from it. The look hides both until a perfect burn.
func _add_aura(looks: Node3D, model: PackedScene, wisps: Mesh) -> void:
	var glow := ShaderMaterial.new()
	glow.shader = AURA
	glow.set_shader_parameter("aura_texture", AURA_PICTURE)
	for mesh: MeshInstance3D in NTModel.add_to(looks, model, Transform3D.IDENTITY, false).get_children():
		mesh.set_surface_override_material(0, glow)
		# The sheet is flat, and Godot's automatic simplifying would tear it.
		mesh.lod_bias = 128.0
		mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var ribbons := MeshInstance3D.new()
	ribbons.mesh = wisps
	ribbons.material_override = _wisps
	ribbons.basis = NTModel.GLB_TO_GAME
	ribbons.extra_cull_margin = 6.0
	ribbons.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	looks.add_child(ribbons)


func _add_effects(car: StaticBody3D, looks: Node3D, index: int) -> void:
	# The smoke's script doesn't run in the editor.
	if not settings.has_effects or Engine.is_editor_hint():
		return
	var effects := NTTrainEffects.new(settings.is_night)
	if index == 0:
		effects.add_engine(NTModel.get_socket(ENGINE, "MainSmoke"), NTModel.get_socket(ENGINE, "Steam"))
	else:
		effects.add_carriage()
	if _has_boiler(index):
		var boiler := NTModel.get_socket(CARRIAGE, "DeckBoiler")
		effects.add_boiler(boiler * NTModel.get_socket(DECK_BOILER, "Smoke"),
			[boiler * NTModel.get_socket(DECK_BOILER, "Steam_F"), boiler * NTModel.get_socket(DECK_BOILER, "Steam_R")])
	looks.add_child(effects)
	_effects.append(effects)


func _has_boiler(index: int) -> bool:
	return _has_station(index) and settings.stations[index - 1] == DECK_BOILER


func _has_station(index: int) -> bool:
	return index > 0 and index <= settings.stations.size() and settings.stations[index - 1] != null


## The last carriage has its station in the middle and the boiler is narrow, so their ladders are all free.
func _has_station_at_rear(index: int) -> bool:
	return index < settings.carriage_count and _has_station(index) and not _has_boiler(index)


func _add_ballista(car: StaticBody3D, looks: Node3D, place: Transform3D) -> void:
	NTModel.add_to(car, BALLISTA_BASE, place, true, looks)
	NTModel.add_to(car, BALLISTA_HEAD, place * NTModel.get_socket(BALLISTA_BASE, "BallistaHead"), true, looks)


func _build_wheels(car: StaticBody3D, looks: Node3D) -> void:
	for end: float in [1.0, -1.0]:
		# Both sides turn around the line in the middle, so the wheels stay on the rails in a bend.
		var bogies := Node3D.new()
		bogies.position.x = end * WHEEL_OFFSET
		looks.add_child(bogies)
		_bogies.append(bogies)
		for side: float in [-1.0, 1.0]:
			var bogie := NTModel.add_to(bogies, BOGIE, Transform3D(Basis.IDENTITY, Vector3(0.0, 0.0, side * NTTrack.TRACK_OFFSET)))
			for axle: String in ["Axle_F", "Axle_R"]:
				_wheels.append(NTModel.add_to(bogie, WHEELSET, NTModel.get_socket(BOGIE, axle)))
