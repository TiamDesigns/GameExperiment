@tool
class_name NTTrack
extends Node3D
## The line a train follows, drawn as two sets of tracks side by side.
## The curve is the truth. It runs in the middle between the two sets of tracks, on top of the rails, and it can go up and down.
## The rails, sleepers and stones are only a picture of it, made from the pieces in Art/Train/Godot/SM_Track_Parts.glb.

## The middle of each set of tracks lies this far to the side of the line, so the two middles are 8.4 meters apart.
const TRACK_OFFSET := 4.2
## Between the middles of the two rails in one set of tracks.
const RAIL_GAUGE := 1.5
## The cars of the train touch each other in bends that are sharper than this.
const SMALLEST_RADIUS := 42.0

const PARTS: PackedScene = preload("res://train_look/train/Godot/SM_Track_Parts.glb")
const PAINT: Shader = preload("res://train_look/shaders/nt_paint.gdshader")
## The model's front is -Z, and here the line runs along +X.
const PART_TO_LINE := Basis(Vector3.BACK, Vector3.UP, Vector3.LEFT)

# The sizes below are those of the model. They aren't settings, because changing one doesn't change the model.
const SLEEPER_SPACING := 0.84
const SLEEPERS: Array[String] = ["Track_Sleeper_A", "Track_Sleeper_C", "Track_Sleeper_B", "Track_Sleeper_D", "Track_Sleeper_A", "Track_Sleeper_B", "Track_Sleeper_D", "Track_Sleeper_C"]
const BEDS: Array[String] = ["Track_Bed_A", "Track_Bed_B"]
## Rails are bolted together after every tenth sleeper, and a rod holds them apart after every fifth.
const JOINT_EVERY := 10
const ROD_EVERY := 5
## Sleepers in one block of track. Godot skips blocks the camera can't see. It has to be an even number.
const BLOCK_SLEEPERS := 40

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
var _blocks: Array[Node3D] = []
## The frames each block was last drawn with, so only blocks that changed are drawn again.
var _drawn: Array[Array] = []
## Where the pieces of each block are, by the name of the piece.
var _places: Array[Dictionary] = []

static var _meshes: Dictionary[String, Mesh] = {}


func _init() -> void:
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
	# The stones lie under two sleepers at a time, so the number of sleepers is even.
	var count := 0
	var step := SLEEPER_SPACING
	if closed and length > 0.0:
		count = 2 * maxi(1, roundi(length / SLEEPER_SPACING * 0.5))
		step = length / count
	elif length > 0.0:
		# On an open line only the last sleepers move closer together, so the others stay where they are when the line grows.
		count = 2 * ceili(length / SLEEPER_SPACING * 0.5 - 0.01)
	var block_count := ceili(float(count) / BLOCK_SLEEPERS)
	while _blocks.size() > block_count:
		_blocks.pop_back().free()
		_drawn.pop_back()
		_places.pop_back()
	while _blocks.size() < block_count:
		_blocks.append(Node3D.new())
		add_child(_blocks.back())
		_drawn.append([])
		_places.append({})
	var frames: Array[Transform3D] = []
	for index in count + 1 if count > 0 else 0:
		var at := minf(index * step, length)
		# Looking a little to both sides gives the direction, also at the ends of the line and where a loop closes.
		var along := _sample(at + 0.1) - _sample(at - 0.1)
		frames.append(Transform3D(basis_along(along), _sample(at)))
	for block in block_count:
		var from := block * BLOCK_SLEEPERS
		var to := mini(from + BLOCK_SLEEPERS, count)
		var needed := frames.slice(from, to + 1)
		if needed != _drawn[block]:
			_drawn[block] = needed
			_places[block] = _plan_block(frames, from, to)
			_draw_block(_blocks[block], _places[block])


## Returns the places of all pieces between two frames of the line, by the name of the piece.
func _plan_block(frames: Array[Transform3D], from: int, to: int) -> Dictionary[String, Array]:
	var places: Dictionary[String, Array] = {}
	for index in range(from, to):
		var here := frames[index]
		var next := frames[index + 1]
		# The last sleepers of an open line can end up on top of each other.
		if here.origin.distance_to(next.origin) < SLEEPER_SPACING * 0.45:
			continue
		for side: float in [-TRACK_OFFSET, TRACK_OFFSET]:
			# Turning every other pair around makes the same few sleepers look less alike.
			var turn := -1.0 if (index / 2 + int(side > 0.0)) % 2 == 0 else 1.0
			_place(places, SLEEPERS[(index + 3 * int(side > 0.0)) % SLEEPERS.size()], here, next, side, 0.0, turn)
			for rail: float in [-0.5 * RAIL_GAUGE, 0.5 * RAIL_GAUGE]:
				# Rails on the outside of a bend are longer than the line, so every piece reaches to the next frame.
				_place(places, "Track_Rail", here, next, side + rail, SLEEPER_SPACING)
				if index % JOINT_EVERY == JOINT_EVERY / 2:
					_place(places, "Track_Joint", here, here, side + rail)
			if index % ROD_EVERY == 3:
				_place(places, "Track_Rod", here, here, side)
			if index % 2 == 0:
				_place(places, BEDS[(index / 2 + int(side > 0.0)) % 2], here, frames[index + 2], side, 2.0 * SLEEPER_SPACING, turn)
	return places


func _draw_block(block: Node3D, places: Dictionary) -> void:
	for old in block.get_children():
		old.free()
	for part in places:
		var multimesh := MultiMesh.new()
		multimesh.transform_format = MultiMesh.TRANSFORM_3D
		multimesh.mesh = _get_mesh(part)
		multimesh.instance_count = places[part].size()
		for index in places[part].size():
			multimesh.set_instance_transform(index, places[part][index])
		var instance := MultiMeshInstance3D.new()
		instance.multimesh = multimesh
		# The stones are almost flat, so their shadow can't be seen.
		if part in BEDS:
			instance.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		block.add_child(instance)


## Puts a part halfway between two frames, off to the side of the line. A part with a length is stretched to reach from one to the other.
func _place(places: Dictionary[String, Array], part: String, here: Transform3D, next: Transform3D, side: float, length := 0.0, turn := 1.0) -> void:
	var start := here * Vector3(0.0, 0.0, side)
	var end := next * Vector3(0.0, 0.0, side)
	var basis_here := here.basis if here == next else basis_along(end - start)
	# The small overlap closes the gaps that open up between straight pieces on the outside of a bend.
	var stretch := start.distance_to(end) / length * 1.02 if length > 0.0 else 1.0
	var place := Transform3D(basis_here * Basis.from_scale(Vector3(stretch * turn, 1.0, turn)) * PART_TO_LINE, (start + end) * 0.5)
	if not places.has(part):
		places[part] = []
	places[part].append(place)


## Reads the pieces of the model once, and gives them the paint that the train has.
static func _get_mesh(part: String) -> Mesh:
	if _meshes.is_empty():
		var model := PARTS.instantiate()
		for piece: MeshInstance3D in model.find_children("*", "MeshInstance3D"):
			var mesh := piece.mesh.duplicate() as Mesh
			var old := mesh.surface_get_material(0) as BaseMaterial3D
			var paint := ShaderMaterial.new()
			paint.shader = PAINT
			paint.set_shader_parameter("albedo_tex", old.albedo_texture)
			paint.set_shader_parameter("metal_tex", old.metallic_texture)
			paint.set_shader_parameter("has_metal_map", true)
			# Small parts would drown in ink, so they only get lines around the outside, the way leaves do.
			paint.set_shader_parameter("leaves", true)
			mesh.surface_set_material(0, paint)
			_meshes[String(piece.name)] = mesh
		model.free()
	return _meshes[part]


## Returns a point on the line in this node's space.
func _sample(distance: float) -> Vector3:
	if closed:
		distance = fposmod(distance, get_length())
	return _curve.sample_baked(distance, true)


## Returns a rotation with X along a direction and Y as close to up as possible. Z is then the right side.
static func basis_along(direction: Vector3) -> Basis:
	var forward := direction.normalized()
	var right := forward.cross(Vector3.UP).normalized()
	return Basis(forward, right.cross(forward), right)
