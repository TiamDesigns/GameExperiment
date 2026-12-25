@tool
class_name NTTrack
extends Node3D
## The line a train follows, drawn with plain blocks as two sets of tracks side by side.
## The curve is the truth. It runs in the middle between the two sets of tracks, on top of the rails, and it can go up and down.
## The rails and sleepers are only a picture of it.

## The middle of each set of tracks lies this far to the side of the line, so the two middles are 8.4 meters apart.
const TRACK_OFFSET := 4.2
## Between the middles of the two rails in one set of tracks.
const RAIL_GAUGE := 1.5
## The cars of the train touch each other in bends that are sharper than this.
const SMALLEST_RADIUS := 42.0

# These only change how the placeholder track looks, so they aren't settings.
const RAIL_SIZE := 0.12
const SLEEPER_SPACING := 0.8
const SLEEPER_SIZE := Vector3(0.35, 0.12, 2.5)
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
	return _to_world(_sample(distance))


## A three-lobed loop, because it bends both left and right. Its sharpest bend has a radius of about 48 meters.
static func make_test_loop() -> PackedVector3Array:
	var loop := PackedVector3Array()
	for index in 72:
		var angle := TAU * index / 72.0
		var radius := 100.0 + 20.0 * cos(3.0 * angle)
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
	var frames: Array[Transform3D] = []
	for index in count + 1:
		var at := index * step
		# Looking a little to both sides gives the direction, also at the ends of the line and where a loop closes.
		var along := _sample(at + 0.1) - _sample(at - 0.1)
		frames.append(Transform3D(basis_along(along), _sample(at)))
	var rails: Array[Transform3D] = []
	var sleepers: Array[Transform3D] = []
	for index in count:
		for side: float in [-1.0, 1.0]:
			var middle := frames[index].translated_local(Vector3(0.0, -RAIL_SIZE - SLEEPER_SIZE.y * 0.5, side * TRACK_OFFSET))
			sleepers.append(Transform3D(middle.basis * Basis.from_scale(SLEEPER_SIZE), middle.origin))
			for rail: float in [-0.5, 0.5]:
				# Rails on the outside of a bend are longer than the line, so every piece reaches to the next frame.
				var place := Vector3(0.0, -RAIL_SIZE * 0.5, side * TRACK_OFFSET + rail * RAIL_GAUGE)
				var start := frames[index] * place
				var end := frames[index + 1] * place
				var size := Vector3(start.distance_to(end) * 1.03, RAIL_SIZE, RAIL_SIZE)
				rails.append(Transform3D(basis_along(end - start) * Basis.from_scale(size), (start + end) * 0.5))
	_fill(_rails, rails, RAIL_COLOR)
	_fill(_sleepers, sleepers, SLEEPER_COLOR)


## Returns a point on the line in this node's space.
func _sample(distance: float) -> Vector3:
	if closed:
		distance = fposmod(distance, get_length())
	return _curve.sample_baked(distance, true)


func _fill(target: MultiMeshInstance3D, transforms: Array[Transform3D], color: Color) -> void:
	var multimesh := MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.mesh = BoxMesh.new()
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
