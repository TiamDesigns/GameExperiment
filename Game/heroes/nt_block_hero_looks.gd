class_name NTBlockHeroLooks
extends Node3D
## A block figure that runs, climbs, jumps and carries coal. It stands in until the finished hero models are used.
## It only reads its parent hero, so another node can replace it. The figure faces +X.

const BODY := Color(0.86, 0.87, 0.9)
const JOINT := Color(0.32, 0.34, 0.4)
const VEST := Color(0.12, 0.72, 0.68)
const COAL := Color(0.1, 0.1, 0.13)
const STRIDE := 0.75
const SHOWN_COAL := 8

var _hero: NTHero
var _arms: Array[Node3D] = []
var _legs: Array[Node3D] = []
var _coal: Array[MeshInstance3D] = []
var _stride := 0.0


func _ready() -> void:
	_hero = get_parent() as NTHero
	_add_box(self, Vector3(0.0, 0.9, 0.0), Vector3(0.24, 0.16, 0.36), JOINT)
	_add_box(self, Vector3(0.0, 1.22, 0.0), Vector3(0.28, 0.5, 0.46), VEST)
	_add_ball(self, Vector3(0.0, 1.64, 0.0), 0.33, BODY)
	# The dark visor shows which way the hero faces.
	_add_box(self, Vector3(0.12, 1.67, 0.0), Vector3(0.12, 0.08, 0.24), JOINT)
	for side: float in [-1.0, 1.0]:
		var arm := _add_joint(Vector3(0.0, 1.43, side * 0.31))
		_add_tube(arm, Vector3(0.0, -0.28, 0.0), 0.13, 0.56)
		_add_ball(arm, Vector3(0.0, -0.6, 0.0), 0.17, JOINT)
		_arms.append(arm)
		var leg := _add_joint(Vector3(0.0, 0.86, side * 0.12))
		_add_tube(leg, Vector3(0.0, -0.4, 0.0), 0.17, 0.76)
		_add_box(leg, Vector3(0.05, -0.8, 0.0), Vector3(0.3, 0.12, 0.15), JOINT)
		_legs.append(leg)
	for index in SHOWN_COAL:
		@warning_ignore("integer_division")
		var center := Vector3(0.34 + (index / 2 % 2) * 0.17, 1.04 + index / 4 * 0.17, (index % 2 - 0.5) * 0.18)
		var piece := _add_box(self, center, Vector3.ONE * 0.16, COAL)
		piece.rotation_degrees.y = index * 31.0
		piece.visible = false
		_coal.append(piece)


func _process(delta: float) -> void:
	if _hero == null:
		return
	rotation.y = lerp_angle(rotation.y, atan2(-_hero.facing.z, _hero.facing.x), minf(1.0, 20.0 * delta))
	var climbing := _hero.is_climbing()
	var pace := 3.5 if climbing else _hero.get_run_speed()
	_stride = fposmod(_stride + pace / STRIDE * delta, TAU)
	var swing := sin(_stride)
	var degrees := minf(pace / 6.0, 1.0) * 45.0 * swing
	var arms := Vector2(degrees, -degrees)
	var legs := Vector2(-degrees, degrees)
	if climbing:
		arms = Vector2(145.0 + 25.0 * swing, 145.0 - 25.0 * swing)
		legs = Vector2(25.0 - 25.0 * swing, 25.0 + 25.0 * swing)
	else:
		if _hero.carried_coal > 0:
			arms = Vector2(65.0, 65.0)
		if not _hero.is_standing():
			legs = Vector2(30.0, -20.0)
	for index in 2:
		_arms[index].rotation_degrees.z = arms[index]
		_legs[index].rotation_degrees.z = legs[index]
	for index in _coal.size():
		_coal[index].visible = index < _hero.carried_coal


func _add_joint(at: Vector3) -> Node3D:
	var joint := Node3D.new()
	joint.position = at
	add_child(joint)
	return joint


func _add_box(parent: Node3D, center: Vector3, size: Vector3, color: Color) -> MeshInstance3D:
	return NTLook.add_box(parent, center, size, color, NTLook.HERO_LINE_PIXELS)


func _add_ball(parent: Node3D, center: Vector3, width: float, color: Color) -> void:
	var ball := SphereMesh.new()
	ball.radius = width * 0.5
	ball.height = width
	NTLook.add_mesh(parent, ball, center, color, NTLook.HERO_LINE_PIXELS)


func _add_tube(parent: Node3D, center: Vector3, width: float, length: float) -> void:
	var tube := CylinderMesh.new()
	tube.top_radius = width * 0.5
	tube.bottom_radius = width * 0.5
	tube.height = length
	NTLook.add_mesh(parent, tube, center, BODY, NTLook.HERO_LINE_PIXELS)
