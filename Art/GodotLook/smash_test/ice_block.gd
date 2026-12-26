class_name NTIceBlock
extends Node3D
## A block of ice standing on the track. smash() replaces it with loose pieces that the physics engine moves.
## The pieces are cut when the block enters the level, and the pieces wait hidden, so nothing slow happens at the moment of the hit.

signal smashed(mass_kg: float)

const ICE := preload("res://smash_test/shaders/nt_ice.gdshader")
const LAYER_WORLD := 1
const LAYER_PIECES := 1 << 5
## Weight of one cubic metre in kilograms. Ice is 917, sandstone about 2300 and dry pine about 500.
@export var density_kg_m3 := 917.0
## Higher makes the block bigger in every direction. Twice the scale weighs eight times as much.
@export_range(0.4, 2.0) var size_scale := 1.0
@export var shape_seed := 11
## One entry of smash_styles.json.
var style: Dictionary = {}

var mass_kg := 0.0
var pieces: Array[RigidBody3D] = []
var _parts: Array = []
var _solid: MeshInstance3D
var _assembled := Node3D.new()
var _paint := ShaderMaterial.new()
var _solid_paint := ShaderMaterial.new()
var _age := -1.0
var _cracking := false

const WHOLE := preload("res://smash_test/model/Godot/SM_Ice_Block.glb")
const BROKEN := preload("res://smash_test/model/Godot/SM_Ice_BlockBroken.glb")
## The parts of the cut model, read once and shared by every block.
static var _parts_of_model: Array = []
var _depth_m := 1.9


func _ready() -> void:
	for m: ShaderMaterial in [_paint, _solid_paint]: m.shader = ICE
	_solid_paint.set_shader_parameter("worn_edges", 0.55)
	add_child(_assembled)
	_assembled.visible = false
	var rng := RandomNumberGenerator.new()
	rng.seed = shape_seed
	if _parts_of_model.is_empty():
		var cut: Node3D = BROKEN.instantiate()
		_parts_of_model = NTIceFracture.from_model(cut)
		cut.free()
	var whole := 0.0
	for shape: Array in _parts_of_model: whole += NTIceFracture.volume(shape)[0]
	for shape: Array in _parts_of_model:
		var placed: Array = []
		for face: Array in shape: placed.append([Transform3D(Basis.from_scale(Vector3.ONE * size_scale), Vector3.ZERO) * (face[0] as PackedVector3Array), face[1]])
		_break(placed, maxi(roundi(style.pieces * NTIceFracture.volume(shape)[0] / whole), 1), rng)
	var model: Node3D = WHOLE.instantiate()
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for m: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		NTIceFracture.add_mesh(st, Transform3D(Basis.from_scale(Vector3.ONE * size_scale), Vector3.ZERO) * m.transform * m.mesh.get_faces())
		_depth_m = (m.transform * m.mesh.get_aabb()).end.z * size_scale
	model.free()
	_solid = MeshInstance3D.new()
	_solid.mesh = st.commit()
	_solid.material_override = _solid_paint
	add_child(_solid)


func _break(shape: Array, count: int, rng: RandomNumberGenerator) -> void:
	# The nose strikes low on the near side, which is +Z because the train runs towards -Z.
	var hit := Vector3(0.0, 1.2, 1.3) * size_scale
	var g: Array = style.grain
	var cut: Array = [shape] if count < 2 else NTIceFracture.break_up(shape, count, hit, style.cluster, Vector3(g[0], g[1], g[2]), rng)
	for piece: Array in cut:
		var v := NTIceFracture.volume(piece)
		if v[0] < 0.0004: continue
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		NTIceFracture.add_to(st, piece, v[1], rng.randf())
		var solid := ConvexPolygonShape3D.new()
		# A little smaller than the picture, so pieces that touch at the start don't push each other apart.
		solid.points = NTIceFracture.corners(piece, v[1], 0.94)
		var part := {"mesh": st.commit(), "solid": solid, "at": v[1], "mass": v[0] * density_kg_m3, "dice": Vector4(rng.randfn(), rng.randfn(), rng.randfn(), rng.randf())}
		_parts.append(part)
		mass_kg += part.mass
		var m := MeshInstance3D.new()
		m.mesh = part.mesh
		m.position = v[1]
		m.material_override = _paint
		_assembled.add_child(m)
		_add_body(part)


## Makes the loose piece ahead of time, hidden and touching nothing. Making them all at the hit costs a visible stutter.
func _add_body(part: Dictionary) -> void:
	var body := RigidBody3D.new()
	body.mass = part.mass
	body.freeze = true
	body.visible = false
	body.collision_layer = 0
	body.collision_mask = 0
	body.continuous_cd = true
	var slip := PhysicsMaterial.new()
	slip.friction = 0.35
	slip.bounce = style.bounce
	body.physics_material_override = slip
	var c := CollisionShape3D.new()
	c.shape = part.solid
	body.add_child(c)
	var m := MeshInstance3D.new()
	m.mesh = part.mesh
	m.material_override = _paint
	body.add_child(m)
	body.position = part.at
	add_child(body)
	pieces.append(body)


## True once the train has hit the block.
func is_smashed() -> bool:
	return _age >= 0.0


## Distance from the middle of the block to the side the train hits, in metres.
func near_side() -> float:
	return _depth_m


## Shows the cracks before the hit. amount runs from 0 to 1.
func crack(amount: float) -> void:
	if _age >= 0.0: return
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
	_age = 0.0
	_solid.visible = false
	_assembled.visible = false
	var hit := Vector3(0.0, 0.6, near_side())
	var along := 0.0
	var speeds := PackedVector3Array()
	# Faster hits throw further. The style's numbers are for 16 m/s.
	var force := clampf(speed_mps / 16.0, 0.3, 1.6)
	for p: Dictionary in _parts:
		var out: Vector3 = (p.at - hit) / size_scale
		var d: Vector4 = p.dice
		var side := signf(out.x) if absf(out.x) > 0.25 else signf(d.x)
		# Pieces near the middle of the nose are thrown aside hardest, and small ones fly faster than big ones.
		var light := clampf(pow(400.0 / maxf(p.mass, 1.0), 0.14), 0.75, 1.5)
		var v := Vector3(
			side * style.side * lerpf(0.55, 1.0, d.w) + d.x * style.spread * 0.35,
			style.up * clampf(0.35 + out.y * 0.28, 0.2, 1.15) + absf(d.y) * style.spread * 0.4,
			d.z * style.spread) * light * force
		along += v.z * p.mass
		speeds.append(v)
	along /= mass_kg
	for i in _parts.size():
		var p: Dictionary = _parts[i]
		var body := pieces[i]
		body.collision_layer = LAYER_PIECES
		body.collision_mask = LAYER_WORLD | (LAYER_PIECES if style.touch else 0)
		body.freeze = false
		body.visible = true
		body.linear_velocity = speeds[i] + Vector3(0.0, 0.0, -speed_mps - along)
		body.angular_velocity = Vector3(p.dice.y, p.dice.z, p.dice.x) * style.spin * 0.6
		body.reset_physics_interpolation()
	smashed.emit(mass_kg)


func _process(delta: float) -> void:
	if _age < 0.0: return
	_age += delta
	if style.glow > 0.0: _paint.set_shader_parameter("crack_glow", style.glow * exp(-_age * 1.6))
	# Pieces melt away one after another, so the ground clears without a visible jump.
	var gone := true
	var stagger: float = minf(1.2, 0.25 + style.stay * 0.5)
	for i in pieces.size():
		var body := pieces[i]
		if not is_instance_valid(body): continue
		var left: float = 1.0 - (_age - style.stay - _parts[i].dice.w * stagger) / 0.7
		if left <= 0.0:
			body.queue_free()
			continue
		gone = false
		if left < 1.0: (body.get_child(1) as MeshInstance3D).scale = Vector3.ONE * maxf(left, 0.01)
	if gone: set_process(false)
