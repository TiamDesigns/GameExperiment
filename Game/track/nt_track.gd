@tool
class_name NTTrack
extends Node3D
## A line of track that a train can follow, drawn with plain blocks.
## The curve is the truth. The rails and sleepers are only a picture of it.

# These only change how the placeholder track looks, so they aren't settings.
const RAIL_GAUGE := 2.8
const RAIL_SIZE := 0.12
const SLEEPER_SPACING := 1.0
const SLEEPER_HEIGHT := 0.12
const RAIL_COLOR := Color(0.42, 0.42, 0.47)
const SLEEPER_COLOR := Color(0.36, 0.24, 0.15)

## Points on top of the rails, in meters. With fewer than two, a loop that bends both ways is used.
@export var points: PackedVector3Array:
	set(value):
		points = value
		if is_node_ready():
			_rebuild()

## Joins the end of the line to its start.
@export var closed := true:
	set(value):
		closed = value
		if is_node_ready():
			_rebuild()

var _curve := Curve3D.new()
## True when another feature owns the curve and makes it longer while the train runs.
var _is_shared := false
var _rails := MultiMeshInstance3D.new()
var _sleepers := MultiMeshInstance3D.new()


func _init() -> void:
	add_child(_rails)
	add_child(_sleepers)
	_rebuild()


func _ready() -> void:
	_rebuild()


## Replaces the line and redraws the track. Needs at least two points.
func set_track_points(new_points: PackedVector3Array, is_closed: bool) -> void:
	if _is_shared:
		_curve = Curve3D.new()
		_is_shared = false
	points = new_points
	closed = is_closed
	_rebuild()


## Follows a curve that something else owns, such as the track a player lays. The line is open, in this node's space.
## Call refresh() after the curve changes. Only change the part that is still ahead of the train.
func use_curve(curve: Curve3D) -> void:
	_curve = curve
	_is_shared = true
	closed = false
	refresh()


## Redraws the track after a shared curve got longer or shorter.
func refresh() -> void:
	_draw_track()


## Returns the length of the line in meters.
func get_length() -> float:
	return _curve.get_baked_length()


## Returns a point on top of the rails, in world space.
## Distances wrap on a closed line and stop at the ends of an open one.
func get_point_at(distance: float) -> Vector3:
	if closed:
		distance = fposmod(distance, get_length())
	return _to_world(_curve.sample_baked(distance, true))


## A three-lobed loop, because it bends both left and right. Its sharpest bend has a radius of about 20 meters.
## Much less makes the wide cars touch each other.
static func make_test_loop() -> PackedVector3Array:
	var loop := PackedVector3Array()
	for index in 36:
		var angle := TAU * index / 36.0
		var radius := 45.0 + 10.5 * cos(3.0 * angle)
		loop.append(Vector3(radius * cos(angle), 0.0, radius * sin(angle)))
	return loop


func _to_world(point: Vector3) -> Vector3:
	return global_transform * point if is_inside_tree() else transform * point


func _rebuild() -> void:
	if _is_shared:
		return
	var line := points if points.size() >= 2 else make_test_loop()
	_curve.clear_points()
	_curve.bake_interval = 0.1
	var count := line.size()
	for index in count + 1 if closed else count:
		var here := line[index % count]
		var before := line[posmod(index - 1, count)] if closed else line[maxi(index - 1, 0)]
		var after := line[(index + 1) % count] if closed else line[mini(index + 1, count - 1)]
		# A sixth of the way between the neighbors gives a smooth line through every point.
		var handle := (after - before) / 6.0
		_curve.add_point(here, -handle, handle)
	_draw_track()


func _draw_track() -> void:
	var length := get_length()
	if length <= 0.0:
		_rails.multimesh = null
		_sleepers.multimesh = null
		return
	var count := maxi(1, roundi(length / SLEEPER_SPACING))
	var step := length / count
	var rails: Array[Transform3D] = []
	var sleepers: Array[Transform3D] = []
	for index in count:
		var start := _curve.sample_baked(index * step, true)
		var end := _curve.sample_baked((index + 1) * step, true)
		var frame := Transform3D(basis_along(end - start), (start + end) * 0.5)
		sleepers.append(frame.translated_local(Vector3.DOWN * (RAIL_SIZE + SLEEPER_HEIGHT * 0.5)))
		for side: float in [-0.5, 0.5]:
			rails.append(frame.translated_local(Vector3(0.0, -RAIL_SIZE * 0.5, side * RAIL_GAUGE)))
	# The small overlap hides gaps on the outside of a curve.
	_fill(_rails, rails, Vector3(step * 1.08, RAIL_SIZE, RAIL_SIZE), RAIL_COLOR)
	_fill(_sleepers, sleepers, Vector3(0.35, SLEEPER_HEIGHT, RAIL_GAUGE + 0.9), SLEEPER_COLOR)


func _fill(target: MultiMeshInstance3D, transforms: Array[Transform3D], size: Vector3, color: Color) -> void:
	var box := BoxMesh.new()
	box.size = size
	var multimesh := MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.mesh = box
	multimesh.instance_count = transforms.size()
	for index in transforms.size():
		multimesh.set_instance_transform(index, transforms[index])
	target.multimesh = multimesh
	target.material_override = NTLook.material(color, 0.0)


## Returns a rotation with X along a direction and Y as close to up as possible. Z is then the right side.
static func basis_along(direction: Vector3) -> Basis:
	var forward := direction.normalized()
	var right := forward.cross(Vector3.UP).normalized()
	return Basis(forward, right.cross(forward), right)
