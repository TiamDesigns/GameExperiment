class_name NTIceBlock
extends Node3D
## Ice standing on the track. smash() replaces it with loose pieces that the physics engine moves.
## Its shape, its weight and the way it breaks all come from shape_seed, so the same seed at the same speed repeats exactly.
## Call prepare() a few seconds before the hit. It cuts the pieces in the background, and they wait hidden, so nothing slow happens at the hit.

signal smashed(mass_kg: float)

const ICE := preload("res://smash_test/shaders/nt_ice.gdshader")
const LAYER_WORLD := 1
const LAYER_PIECES := 1 << 5
## Splinters beside big pieces. They hit the train and the ground, but don't get in the way of the big ones.
const LAYER_SPLINTERS := 1 << 6
const WHOLE_BLOCK := preload("res://smash_test/model/Godot/SM_Ice_Block.glb")
## Time in one frame for making pieces ready, in microseconds. Higher gets ready sooner but can cause a stutter.
const FRAME_BUDGET_USEC := 1200
## Weight of one cubic metre in kilograms. Ice is 917, sandstone about 2300 and dry pine about 500.
@export var density_kg_m3 := 917.0
## Higher makes the ice bigger in every direction. Twice the scale weighs eight times as much.
@export_range(0.4, 2.0) var size_scale := 1.0
@export var shape_seed := 11
## A name from "shapes" in smash_rules.json.
@export var kind := "block"
## One entry of smash_styles.json. With a "big" entry inside it, the ice breaks in two ways at once:
## the ice near the hit is cut into splinters, and the rest stays in big pieces that use the numbers in "big".
var style: Dictionary = {}

var mass_kg := 0.0
var pieces: Array[RigidBody3D] = []
## Where the nose strikes, in metres from the foot of the ice. The near side is +Z, because the train runs towards -Z.
var hit := Vector3.ZERO
var _shape: Array = []
var _parts: Array = []
var _solid := MeshInstance3D.new()
var _assembled := Node3D.new()
var _paint := ShaderMaterial.new()
var _solid_paint := ShaderMaterial.new()
var _age := -1.0
var _cracking := false
var _near_side := 0.0
## The background job that cuts the ice, or -1.
var _job := -1
var _cut_done := false
var _stop_cutting := false
static var _rules: Dictionary = {}


## The numbers in smash_rules.json, read once.
static func rules() -> Dictionary:
	if _rules.is_empty(): _rules = JSON.parse_string(FileAccess.get_file_as_string("res://smash_test/smash_rules.json"))
	return _rules


## One number from the "speed" part of the rules, at this train speed.
static func at_speed(what: String, speed_mps: float) -> float:
	var speeds: Array = rules().speed.at_mps
	var row: Array = rules().speed[what]
	for i in range(1, speeds.size()):
		if speed_mps <= speeds[i]: return lerpf(row[i - 1], row[i], clampf(inverse_lerp(speeds[i - 1], speeds[i], speed_mps), 0.0, 1.0))
	return row[-1]


func _ready() -> void:
	for m: ShaderMaterial in [_paint, _solid_paint]: m.shader = ICE
	_solid_paint.set_shader_parameter("worn_edges", 0.55)
	add_child(_assembled)
	_assembled.visible = false
	var rng := RandomNumberGenerator.new()
	rng.seed = shape_seed
	var chance: Dictionary = rules().chance
	var made := NTIceShapes.make(kind, rng)
	var volume := 0.0
	for part: Array in made: volume += NTIceFracture.volume(part)[0]
	# The random shapes differ a lot in volume, so the ones outside the allowed range are shrunk or grown into it.
	var room: Array = rules().chance.volume_m3
	var wanted := clampf(volume, lerpf(room[0], room[1], rng.randf() * 0.25), lerpf(room[1], room[0], rng.randf() * 0.25))
	size_scale *= pow(wanted / volume, 1.0 / 3.0)
	var place := Transform3D(Basis(Vector3.UP, (PI if rng.randf() < 0.5 else 0.0) + rng.randf_range(-0.3, 0.3)).scaled(Vector3.ONE * size_scale), Vector3.ZERO)
	var box := AABB()
	for part: Array in made:
		_shape.append(NTIceFracture.moved(part, place))
		mass_kg += NTIceFracture.volume(_shape[-1])[0] * density_kg_m3
		box = box.merge(NTIceFracture.bounds(_shape[-1]))
	_near_side = box.end.z
	var aside: float = minf(chance.hit_side, box.size.x * 0.25)
	hit = Vector3(box.get_center().x + rng.randf_range(-aside, aside), rng.randf_range(chance.hit_height[0], chance.hit_height[1]), _near_side * 0.6)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	if kind == "block":
		var model: Node3D = WHOLE_BLOCK.instantiate()
		for m: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false): NTIceFracture.add_mesh(st, place * m.transform * m.mesh.get_faces())
		model.free()
	else:
		for part: Array in _shape: NTIceFracture.add_to(st, part, Vector3.ZERO, 0.5)
	_solid.mesh = st.commit()
	_solid.material_override = _solid_paint
	add_child(_solid)


func _exit_tree() -> void:
	_stop_cutting = true
	if _job >= 0: WorkerThreadPool.wait_for_task_completion(_job)
	_job = -1


## Starts cutting the ice for a hit at this speed. Fast hits give many small pieces, and slow hits a few big ones.
## Later calls do nothing. Without this call, smash() cuts the ice itself and the game stops for up to a third of a second.
func prepare(speed_mps: float) -> void:
	if _job >= 0 or _cut_done: return
	_job = WorkerThreadPool.add_task(_cut.bind(speed_mps))


## Runs in the background, so it only does sums and touches no node.
func _cut(speed_mps: float) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = shape_seed * 7919 + 1
	var chance: Dictionary = rules().chance
	var stray := func(name_: String) -> float: return 1.0 + rng.randf_range(-chance[name_], chance[name_])
	var count: float = style.pieces * at_speed("pieces", speed_mps) * stray.call("pieces")
	var cluster: float = clampf(style.cluster * stray.call("cluster"), 0.0, 0.9)
	var g: Array = style.grain
	var grain := Vector3(g[0], g[1], g[2])
	var big: Array = []
	var small: Array = _shape
	if style.has("big"):
		# First a rough break. The chunks furthest from the hit stay whole, and the rest shatters.
		var chunks: Array = _split(_shape, at_speed("chunks", speed_mps) * stray.call("pieces"), 0.15, Vector3.ONE, rng)
		var far := {}
		for i in chunks.size(): far[i] = hit.distance_to(NTIceFracture.volume(chunks[i])[1]) * rng.randf_range(0.8, 1.2)
		var order: Array = range(chunks.size())
		order.sort_custom(func(a: int, b: int) -> bool: return far[a] > far[b])
		var share: float = clampf(style.big.share * at_speed("big_share", speed_mps) * stray.call("big_share"), 0.0, 0.93)
		var kept := 0.0
		small = []
		for i: int in order:
			if kept < share * mass_kg / density_kg_m3:
				big.append(chunks[i])
				kept += NTIceFracture.volume(chunks[i])[0]
			else: small.append(chunks[i])
	var throw: float = stray.call("throw")
	for piece: Array in big: _add_part(piece, true, throw, rng)
	for piece: Array in _split(small, count, cluster, grain, rng): _add_part(piece, false, throw, rng)
	# Crumbs are left out, so the rest is made a touch heavier and the ice keeps its weight.
	var total := 0.0
	for p: Dictionary in _parts: total += p.mass
	for p: Dictionary in _parts: p.mass *= mass_kg / total


## Breaks a list of shapes into about count pieces together, sharing them out by volume.
## The splinters of each shape run in a direction of their own.
func _split(shapes: Array, count: float, cluster: float, grain: Vector3, rng: RandomNumberGenerator) -> Array:
	var out: Array = []
	var whole := 0.0
	for shape: Array in shapes: whole += NTIceFracture.volume(shape)[0]
	for shape: Array in shapes:
		if _stop_cutting: return out
		var n := maxi(roundi(count * NTIceFracture.volume(shape)[0] / whole), 1)
		if n == 1:
			out.append(shape)
			continue
		var turn := Transform3D(Basis.from_euler(Vector3(rng.randf(), rng.randf(), rng.randf()) * TAU), Vector3.ZERO)
		for piece: Array in NTIceFracture.break_up(NTIceFracture.moved(shape, turn), n, turn * hit, cluster, grain, rng): out.append(NTIceFracture.moved(piece, turn.inverse()))
	return out


func _add_part(piece: Array, big: bool, throw: float, rng: RandomNumberGenerator) -> void:
	var v := NTIceFracture.volume(piece)
	if v[0] < 0.0004: return
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	NTIceFracture.add_to(st, piece, v[1], rng.randf())
	# The solid is a little smaller than the picture, so pieces that touch at the start don't push each other apart.
	_parts.append({"look": st.commit_to_arrays(), "solid": NTIceFracture.corners(piece, v[1], 0.94), "at": v[1], "mass": v[0] * density_kg_m3,
		"rules": style.big if big else style, "big": big, "throw": throw, "dice": Vector4(rng.randfn(), rng.randfn(), rng.randfn(), rng.randf())})


## Turns the cut pieces into bodies until the time is up. Returns true when all are ready.
func _make_ready(budget_usec: int) -> bool:
	if _job >= 0:
		if budget_usec < 1000000 and not WorkerThreadPool.is_task_completed(_job): return false
		WorkerThreadPool.wait_for_task_completion(_job)
		_job = -1
		_cut_done = true
	if not _cut_done: return false
	var start := Time.get_ticks_usec()
	while pieces.size() < _parts.size() and Time.get_ticks_usec() - start < budget_usec: _add_body(_parts[pieces.size()])
	return pieces.size() == _parts.size()


## Makes one loose piece, hidden and touching nothing.
func _add_body(part: Dictionary) -> void:
	var look := ArrayMesh.new()
	look.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, part.look)
	if style.crack_ahead > 0.0:
		var still := MeshInstance3D.new()
		still.mesh = look
		still.position = part.at
		still.material_override = _paint
		_assembled.add_child(still)
	var body := RigidBody3D.new()
	body.mass = part.mass
	body.freeze = true
	body.visible = false
	body.collision_layer = 0
	body.collision_mask = 0
	body.continuous_cd = true
	var slip := PhysicsMaterial.new()
	slip.friction = 0.35
	slip.bounce = part.rules.bounce
	body.physics_material_override = slip
	var c := CollisionShape3D.new()
	var solid := ConvexPolygonShape3D.new()
	solid.points = part.solid
	c.shape = solid
	body.add_child(c)
	var m := MeshInstance3D.new()
	m.mesh = look
	m.material_override = _paint
	body.add_child(m)
	body.position = part.at
	add_child(body)
	pieces.append(body)


## True once the train has hit the block.
func is_smashed() -> bool:
	return _age >= 0.0


## Distance from the foot of the ice to the side the train hits, in metres.
func near_side() -> float:
	return _near_side


## Shows the cracks before the hit. amount runs from 0 to 1.
func crack(amount: float) -> void:
	if _age >= 0.0 or not _make_ready(0): return
	if not _cracking:
		_cracking = true
		_solid.visible = false
		_assembled.visible = true
	_paint.set_shader_parameter("crack_glow", amount * style.glow)
	_paint.set_shader_parameter("crack_reach", lerpf(0.5, 7.0, amount) * size_scale)


## Breaks the block. speed_mps is the shared speed of train and ice after the hit, so the pieces carry exactly
## the momentum that the train lost. The sideways and upward throw cancels out to zero along the track.
func smash(speed_mps: float) -> void:
	if _age >= 0.0: return
	prepare(speed_mps)
	_make_ready(1 << 40)
	_age = 0.0
	_solid.visible = false
	_assembled.visible = false
	var from := Vector3(hit.x, hit.y * 0.5, _near_side)
	var along := 0.0
	var speeds := PackedVector3Array()
	var throw := at_speed("throw", speed_mps)
	var lift := at_speed("lift", speed_mps)
	for p: Dictionary in _parts:
		var out: Vector3 = (p.at - from) / size_scale
		var d: Vector4 = p.dice
		var how: Dictionary = p.rules
		var side := signf(out.x) if absf(out.x) > 0.25 else signf(d.x)
		# Pieces near the middle of the nose are thrown aside hardest, and small ones fly faster than big ones.
		var light := clampf(pow(400.0 / maxf(p.mass, 1.0), 0.14), 0.75, 1.5)
		var v: Vector3 = Vector3(
			side * how.side * lerpf(0.55, 1.0, d.w) + d.x * how.spread * 0.35,
			how.up * clampf(0.35 + out.y * 0.28, 0.2, 1.15) + absf(d.y) * how.spread * 0.4,
			d.z * how.spread) * light * p.throw * Vector3(throw, lift, throw)
		along += v.z * p.mass
		speeds.append(v)
	along /= mass_kg
	for i in _parts.size():
		var p: Dictionary = _parts[i]
		var body := pieces[i]
		body.collision_layer = LAYER_SPLINTERS if style.has("big") and not p.big else LAYER_PIECES
		body.collision_mask = LAYER_WORLD | (LAYER_PIECES if p.rules.touch else 0)
		body.freeze = false
		body.visible = true
		body.linear_velocity = speeds[i] + Vector3(0.0, 0.0, -speed_mps - along)
		body.angular_velocity = Vector3(p.dice.y, p.dice.z, p.dice.x) * p.rules.spin * 0.6 * throw
		body.reset_physics_interpolation()
	smashed.emit(mass_kg)


func _process(delta: float) -> void:
	if _age < 0.0:
		_make_ready(FRAME_BUDGET_USEC)
		return
	_age += delta
	if style.glow > 0.0: _paint.set_shader_parameter("crack_glow", style.glow * exp(-_age * 1.6))
	# Pieces melt away one after another, so the ground clears without a visible jump.
	var gone := true
	for i in pieces.size():
		var body := pieces[i]
		if not is_instance_valid(body): continue
		var stay: float = _parts[i].rules.stay
		var stagger := minf(1.2, 0.25 + stay * 0.5)
		var left: float = 1.0 - (_age - stay - _parts[i].dice.w * stagger) / 0.7
		if left <= 0.0:
			body.queue_free()
			continue
		gone = false
		if left < 1.0: (body.get_child(1) as MeshInstance3D).scale = Vector3.ONE * maxf(left, 0.01)
	if gone: set_process(false)
