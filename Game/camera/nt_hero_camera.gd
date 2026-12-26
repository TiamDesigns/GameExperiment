class_name NTHeroCamera
extends Camera3D
## The view during play. It follows the middle of the heroes and never turns by itself,
## so "up" on the controls keeps the same direction on every curve.

## Each step is a share of the distance, so zooming feels the same up close and far away.
const ZOOM_PER_STEP := 1.2
## The camera looks at the middle of a hero, not at their feet.
const LOOK_HEIGHT := 0.9

@export var settings: NTHeroCameraSettings

## The distance the camera is at or moving toward, in meters. Zooming changes it.
var wanted_distance := 0.0

var _targets: Array[Node3D] = []
var _look_at := Vector3.ZERO
var _distance := 0.0


func _ready() -> void:
	# Moving after the train and the heroes keeps the picture from shaking.
	process_physics_priority = 10
	if settings == null:
		settings = NTHeroCameraSettings.new()
	keep_aspect = Camera3D.KEEP_WIDTH
	far = 400.0
	wanted_distance = settings.distance
	_distance = wanted_distance
	if _targets.is_empty():
		var heroes: Array[Node3D] = []
		heroes.assign(get_tree().get_nodes_in_group("hero"))
		set_targets(heroes)


func _unhandled_input(event: InputEvent) -> void:
	if not current:
		return
	if event.is_action_pressed("zoom_in"):
		add_zoom_steps(1.0)
	elif event.is_action_pressed("zoom_out"):
		add_zoom_steps(-1.0)


func _physics_process(delta: float) -> void:
	var share := minf(1.0, settings.follow_speed * delta)
	_distance = lerpf(_distance, wanted_distance, share)
	if _has_targets():
		_look_at = _look_at.lerp(_get_middle(), share)
	_place()


## Chooses who to follow and jumps to the middle of them. An empty list leaves the camera where it is.
func set_targets(new_targets: Array[Node3D]) -> void:
	_targets = new_targets
	jump_to_targets()


## Moves to the middle of the targets at once, such as after a teleport.
func jump_to_targets() -> void:
	if _has_targets():
		_look_at = _get_middle()
		_distance = wanted_distance
		_place()
		reset_physics_interpolation()


## Zooms in for positive steps and out for negative ones. It stops at the closest and furthest distance.
func add_zoom_steps(steps: float) -> void:
	wanted_distance = clampf(wanted_distance * pow(ZOOM_PER_STEP, -steps), settings.closest_distance, settings.furthest_distance)


func _has_targets() -> bool:
	_targets = _targets.filter(func(target: Node3D) -> bool: return is_instance_valid(target))
	return not _targets.is_empty()


func _get_middle() -> Vector3:
	var sum := Vector3.ZERO
	for target in _targets:
		sum += target.global_position
	return sum / _targets.size() + Vector3.UP * LOOK_HEIGHT


func _place() -> void:
	fov = settings.field_of_view_degrees
	global_rotation = Vector3(-deg_to_rad(settings.down_angle_degrees), global_rotation.y, 0.0)
	global_position = _look_at + global_basis.z * _distance
