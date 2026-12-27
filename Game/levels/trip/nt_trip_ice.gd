class_name NTTripIce
extends Node3D
## Stands TiamDesigns's breaking ice on the track of a trip, and breaks it when the train arrives.

## Ice starts getting ready this many seconds before the hit.
const PREPARE_SECONDS := 3.0
const FIRST_AT := 235.0
## Meters between two blocks.
const APART := Vector2(190.0, 290.0)
## No ice stands on the last stretch, where the train brakes for the station.
const STATION_CLEARING := 260.0
## Weight of the whole train in kilograms, as in the ice test. A higher value makes ice cost less speed.
const TRAIN_KG := 1_500_000.0
## Only broken ice touches this layer. It holds a copy of the engine that the physics engine sees moving.
const HULL_LAYER := 1 << 8
## The effect was drawn for ice of this weight.
const EFFECT_KG := 51_600.0
const STYLE := "blend"

signal broken(speed_lost: float)

var train: NTTrain
var track: NTTrack
var run: NTTripRun
var drive: NTCoalDrive

## Block and its distance along the track.
var _blocks: Array[Array] = []
var _next_at := FIRST_AT
var _random := RandomNumberGenerator.new()
var _style: Dictionary = {}
var _effect: Resource
var _hull := AnimatableBody3D.new()
## Bursts that still roll along with the train, each with its direction, speed and drag.
var _bursts: Array[Dictionary] = []


func _ready() -> void:
	_style = (JSON.parse_string(FileAccess.get_file_as_string("res://smash_test/smash_styles.json")) as Dictionary)[STYLE]
	if ClassDB.class_exists("EffekseerEmitter3D"):
		_effect = load("res://smash_test/effects/%s.efkefc" % _style.effect)
	_hull.sync_to_physics = false
	_hull.collision_layer = HULL_LAYER
	_hull.collision_mask = 0
	add_child(_hull)
	for shape: CollisionShape3D in train.get_car(0).find_children("*", "CollisionShape3D", false, false):
		var copy := CollisionShape3D.new()
		copy.shape = shape.shape
		copy.transform = shape.transform
		_hull.add_child(copy)


func start_trip(new_run: NTTripRun) -> void:
	run = new_run
	for block in _blocks:
		(block[0] as Node).queue_free()
	_blocks.clear()
	_next_at = FIRST_AT
	_random.seed = run.region.map_seed
	add_ice()


## Puts ice on track that was just laid.
func add_ice() -> void:
	while _next_at < run.plan.get_length() - 10.0:
		var at := run.plan.get_point_at(_next_at)
		if at.distance_to(run.region.town) > STATION_CLEARING:
			_add_block(_next_at)
		_next_at += _random.randf_range(APART.x, APART.y)


## Removes ice that stood on track that was taken back.
func remove_ice_beyond(length: float) -> void:
	for block: Array in _blocks.duplicate():
		if block[1] > length - 10.0 and not (block[0] as NTIceBlock).is_smashed():
			_next_at = minf(_next_at, block[1])
			(block[0] as Node).queue_free()
			_blocks.erase(block)


## Returns how far the next whole block is in front of the train, in meters, or INF.
func get_next_distance() -> float:
	for block in _blocks:
		if not (block[0] as NTIceBlock).is_smashed():
			return block[1] - train.front_distance
	return INF


func _add_block(distance: float) -> void:
	var kinds: Array = (NTIceBlock.rules().shapes as Dictionary).keys()
	var block := NTIceBlock.new()
	block.style = _style
	block.shape_seed = _random.randi() % 1_000_000
	block.kind = kinds[_random.randi() % kinds.size()]
	var along := track.get_point_at(distance + 0.5) - track.get_point_at(distance - 0.5)
	# The ice is made for a train that faces -Z.
	block.transform = Transform3D(NTTrack.basis_along(along) * NTModel.GLB_TO_GAME, track.get_point_at(distance) + Vector3.DOWN * NTTrain.RAIL_ABOVE_GROUND)
	add_child(block)
	_blocks.append([block, distance])


func _physics_process(delta: float) -> void:
	if run == null:
		return
	_hull.global_transform = train.get_car(0).global_transform
	_move_bursts(delta)
	var speed := maxf(train.get_speed(), 0.0)
	for entry: Array in _blocks.duplicate():
		var block: NTIceBlock = entry[0]
		if block.is_smashed():
			if entry[1] < train.front_distance - 160.0:
				block.queue_free()
				_blocks.erase(entry)
			continue
		var gap: float = entry[1] - block.near_side() - train.front_distance
		if gap < PREPARE_SECONDS * maxf(speed, 3.0):
			block.prepare(maxf(speed, 3.0))
		if gap <= 0.0:
			_break(block, speed)


func _break(block: NTIceBlock, speed: float) -> void:
	var share := block.mass_kg / (TRAIN_KG + block.mass_kg)
	drive.lose_speed(share)
	var after := speed * (1.0 - share)
	block.smash(after)
	for piece in block.pieces:
		piece.collision_mask |= HULL_LAYER
		# The block throws its pieces toward the world's -Z, and here the train can go anywhere.
		piece.linear_velocity = block.global_basis * piece.linear_velocity
		piece.angular_velocity = block.global_basis * piece.angular_velocity
	broken.emit(speed * share)
	if _effect == null:
		return
	var burst: Node3D = ClassDB.instantiate("EffekseerEmitter3D")
	burst.set("effect", _effect)
	burst.set("autoplay", true)
	var size := pow(block.mass_kg / EFFECT_KG, 1.0 / 3.0) * NTIceBlock.at_speed("powder", speed)
	burst.transform = block.transform * Transform3D(Basis.from_scale(Vector3(size * (-1.0 if block.shape_seed % 2 else 1.0), size, size)), Vector3(block.hit.x * 0.6, NTTrain.RAIL_ABOVE_GROUND, 0.0))
	add_child(burst)
	burst.reset_physics_interpolation()
	_bursts.append({"node": burst, "way": -block.global_basis.z, "speed": after, "age": 0.0})


## A burst starts with the speed of the train and then stays behind, as real powder does.
func _move_bursts(delta: float) -> void:
	for burst: Dictionary in _bursts.duplicate():
		burst.age += delta
		(burst.node as Node3D).position += burst.way * burst.speed * delta
		burst.speed *= exp(-_style.drag * delta)
		if burst.age > 8.0:
			(burst.node as Node).queue_free()
			_bursts.erase(burst)
