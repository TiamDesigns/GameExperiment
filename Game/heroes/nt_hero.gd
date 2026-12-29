class_name NTHero
extends CharacterBody3D
## A hero who runs, jumps and climbs the train. The origin is between their feet.
##
## This holds the rules only. What the hero looks like is the child node called Looks, so a finished model can replace
## the block figure. Things a hero can use are nodes in the group "usable" that have can_use(hero), use(hero) and get_use_text().

enum Action { NONE, CLIMB_UP, CLIMB_DOWN, USE_THING }

const RADIUS := 0.34
const HEIGHT := 1.8
## The hero hangs this far out, so the body doesn't touch the car.
const HANG_OUT := 0.6
## The climb ends this far in from the edge of the platform.
const STEP_IN := 0.8
const OFFSET_FADE_SPEED := 12.0

@export var settings: NTHeroSettings

## False while something else uses the keys, such as a free camera. The hero then stands still and still rides the train.
@export var controls_enabled := true

## The train to work on. Without one, the first train in the level is used.
var train: NTTrain
var carried_coal := 0

## Where the hero looks, in world space.
var facing := Vector3.RIGHT

var _wish := Vector3.ZERO
## The car or gangway under the feet, or null. On it, velocity is measured against it.
var _ridden: StaticBody3D
var _grounded := false
var _ladder: NTLadder
var _climb_up := false
var _climb_height := 0.0
var _climb_out := 0.0
var _climb_bottom := 0.0
## The distance from the ladder when a climb starts, in the car's space. It fades out, so the hero doesn't snap.
var _climb_offset := Vector3.ZERO


func _ready() -> void:
	add_to_group("hero")
	# The houses in the look scenes open their doors for this group.
	add_to_group("heroes")
	if settings == null:
		settings = NTHeroSettings.new()
	# The rules below carry the hero with the train, so Godot must not do it a second time.
	platform_floor_layers = 0
	platform_on_leave = PLATFORM_ON_LEAVE_DO_NOTHING
	if train == null:
		train = get_tree().get_first_node_in_group("train") as NTTrain


func _unhandled_input(event: InputEvent) -> void:
	if not controls_enabled:
		return
	if event.is_action_pressed("jump"):
		jump_or_let_go()
	elif event.is_action_pressed("use"):
		use_action()
	elif event.is_action_pressed("return_to_train"):
		return_to_train()


func _physics_process(delta: float) -> void:
	if controls_enabled:
		_read_move_keys()
	if is_climbing():
		_climb(delta)
	else:
		_move(delta)
	_wish = Vector3.ZERO


## Runs in a direction on the ground for this step. Longer than 1 is the same as 1. Call it on every physics step.
func run_toward(direction: Vector3) -> void:
	_wish = Vector3(direction.x, 0.0, direction.z).limit_length(1.0)


## Returns what the use button would do now. Things to use come before ladders.
func get_available_action() -> Action:
	if not _grounded or is_climbing():
		return Action.NONE
	if get_usable() != null:
		return Action.USE_THING
	if train == null or train.find_ladder(global_position, settings.reach) == null:
		return Action.NONE
	return Action.CLIMB_UP if train.find_platform_under(global_position) < 0 else Action.CLIMB_DOWN


## Returns the text key for what the use button would do now, or an empty string.
func get_action_text() -> String:
	match get_available_action():
		Action.USE_THING:
			return get_usable().call("get_use_text")
		Action.CLIMB_UP:
			return "Hero.Use.ClimbUp"
		Action.CLIMB_DOWN:
			return "Hero.Use.ClimbDown"
	return ""


## Returns the thing the hero could use now, or null.
func get_usable() -> Node:
	for thing in get_tree().get_nodes_in_group("usable"):
		if thing.call("can_use", self):
			return thing
	return null


## Presses the use button. Does nothing if there is nothing to do.
func use_action() -> void:
	match get_available_action():
		Action.USE_THING:
			get_usable().call("use", self)
		Action.CLIMB_UP, Action.CLIMB_DOWN:
			_start_climb(train.find_ladder(global_position, settings.reach))


## Jumps, or lets go of the ladder.
func jump_or_let_go() -> void:
	if is_climbing():
		var car := train.get_car(_ladder.car_index)
		velocity = train.get_velocity_at(car, global_position) + car.global_basis.z * _ladder.get_side() * 1.5
		_ladder = null
	elif _grounded:
		_leave_floor()
		velocity.y += settings.jump_speed


## Moves the hero to the platform of the last carriage. It is for testing, in case the train is far away.
func return_to_train() -> void:
	if train == null or train.get_car_count() == 0:
		return
	var last := train.get_car_count() - 1
	_ladder = null
	_leave_floor()
	global_position = train.get_platform_transform(last) * Vector3(0.0, 0.05, 0.0)
	velocity = train.get_velocity_at(train.get_car(last), global_position)
	reset_physics_interpolation()


## Puts one coal in the arms. Returns false if they are full.
func take_coal() -> bool:
	if carried_coal >= settings.max_carried_coal:
		return false
	carried_coal += 1
	return true


## Takes one coal out of the arms. Returns false if they are empty.
func drop_coal() -> bool:
	if carried_coal <= 0:
		return false
	carried_coal -= 1
	return true


func is_climbing() -> bool:
	return _ladder != null


## Returns true if the hero stands on anything. Climbing and jumping don't count.
func is_standing() -> bool:
	return _grounded and not is_climbing()


## Returns the car this hero stands on, or -1. Gangways belong to no car.
func get_car_stood_on() -> int:
	return train.find_platform_under(global_position) if train != null and is_standing() and _ridden != null else -1


## Returns true if the hero stands on the ground beside the train.
func is_on_ground() -> bool:
	return is_standing() and _ridden == null


## Returns how fast the hero runs over what they stand on, in meters per second.
func get_run_speed() -> float:
	return Vector2(velocity.x, velocity.z).length() if is_standing() else 0.0


func _read_move_keys() -> void:
	var keys := Input.get_vector("move_left", "move_right", "move_up", "move_down")
	var camera := get_viewport().get_camera_3d()
	if keys == Vector2.ZERO or camera == null:
		return
	# "Up" is away from the camera, whichever way the train goes.
	run_toward(Basis(Vector3.UP, camera.global_rotation.y) * Vector3(keys.x, 0.0, keys.y))


func _move(delta: float) -> void:
	if _ridden != null:
		var motion := train.get_motion(_ridden)
		global_position = motion * global_position
		facing = motion.basis * facing
		velocity = motion.basis * velocity
	elif train != null:
		global_position += train.get_move_out_of_the_way(global_position, RADIUS, delta)

	var steering := settings.acceleration * (1.0 if _grounded else settings.air_control)
	var target := _wish * settings.run_speed
	# Without input, someone in the air keeps their speed, so a jump on the train lands where it started.
	if _grounded or _wish != Vector3.ZERO:
		var flat := Vector3(velocity.x, 0.0, velocity.z).move_toward(target, steering * delta)
		velocity = Vector3(flat.x, velocity.y, flat.z)
	if _wish.length() > 0.05:
		_turn_to(_wish, delta)

	velocity.y -= settings.gravity * delta
	move_and_slide()
	_update_floor()


func _update_floor() -> void:
	var was_grounded := _grounded
	var floor_part: StaticBody3D = null
	_grounded = is_on_floor()
	if _grounded and train != null:
		# Standing still doesn't count as touching anything, so feel for the floor below.
		var touch := move_and_collide(Vector3.DOWN * 0.1, true)
		if touch != null and train.is_part(touch.get_collider()):
			floor_part = touch.get_collider() as StaticBody3D
	if not _grounded and was_grounded:
		_grounded = true
		_leave_floor()
	elif floor_part != _ridden:
		# In the air and on the ground, speed is measured against the world. On a car it is measured against the car.
		var change := _get_floor_velocity(_ridden) - _get_floor_velocity(floor_part)
		velocity += Vector3(change.x, 0.0, change.z)
		_ridden = floor_part


## Lets the hero keep the speed of the car they leave.
func _leave_floor() -> void:
	velocity += _get_floor_velocity(_ridden)
	_ridden = null
	_grounded = false


func _get_floor_velocity(part: StaticBody3D) -> Vector3:
	return train.get_velocity_at(part, global_position) if part != null else Vector3.ZERO


func _turn_to(direction: Vector3, delta: float) -> void:
	var angle := facing.signed_angle_to(direction, Vector3.UP)
	var step := deg_to_rad(settings.turn_speed) * delta
	facing = facing.rotated(Vector3.UP, clampf(angle, -step, step)).normalized()


func _start_climb(ladder: NTLadder) -> void:
	var car := train.get_car(ladder.car_index).global_transform
	var feet := (car.affine_inverse() * global_position).y
	var top := train.settings.platform_height
	_ladder = ladder
	_climb_up = feet < top * 0.5
	_climb_height = feet if _climb_up else top
	_climb_out = HANG_OUT if _climb_up else -STEP_IN
	_climb_bottom = feet if _climb_up else -NTTrain.RAIL_ABOVE_GROUND
	_climb_offset = car.basis.inverse() * (global_position - train.get_ladder_point(ladder, _climb_height, _climb_out))
	_ridden = null
	_grounded = false
	velocity = Vector3.ZERO


func _climb(delta: float) -> void:
	# Going up, the feet reach the top first and then the body steps in. Going down is the reverse.
	var top := train.settings.platform_height + 0.02
	var left := settings.climb_speed * delta
	if _climb_up:
		var up := minf(left, top - _climb_height)
		_climb_height += up
		_climb_out = maxf(_climb_out - (left - up), -STEP_IN)
	else:
		var side := minf(left, HANG_OUT - _climb_out)
		_climb_out += side
		_climb_height = maxf(_climb_height - (left - side), _climb_bottom)

	_climb_offset = _climb_offset.lerp(Vector3.ZERO, minf(1.0, OFFSET_FADE_SPEED * delta))
	var car := train.get_car(_ladder.car_index)
	global_position = train.get_ladder_point(_ladder, _climb_height, _climb_out) + car.global_basis * _climb_offset
	facing = car.global_basis.z * -_ladder.get_side()

	if _climb_up and _climb_out <= -STEP_IN:
		_ladder = null
		_ridden = car
		_grounded = true
	elif not _climb_up and _climb_height <= _climb_bottom:
		velocity = train.get_velocity_at(car, global_position)
		_ladder = null
