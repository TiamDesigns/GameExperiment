class_name NTTownsperson
extends CharacterBody3D
## Somebody who lives in a house: waits inside, comes out of the door, strolls in front of it and goes back in.
## FAKE(6.2): The figure is a stand-in made of simple shapes until the town's people are designed. The walking works for any figure.
## The origin is at the feet. Heroes walk through townspeople, so nobody can be shut in by one.

signal arrived(where: StringName)

const CLOTHS: Array[Color] = [Color("8a4a3c"), Color("3f5f6b"), Color("6b5a86"), Color("7a6a3a"), Color("4d6a4a"), Color("8b6d58")]
const SHAWLS: Array[Color] = [Color("d0a85a"), Color("b9b0a0"), Color("5a7d86"), Color("a5564a")]
const SKINS: Array[Color] = [Color("e0b08c"), Color("b98560"), Color("8a5a3e"), Color("f0c8a4")]
const STUCK_SECONDS := 1.2
## Higher walks faster.
@export var speed_metres_per_second := 1.5
## Higher keeps people indoors longer.
@export var rest_seconds := Vector2(3.0, 14.0)
var house: NTHouse
var room := 0
## Which figure and habits this person gets.
var seed_number := 0
var state := &"inside"
var _path: Array[Vector3] = []
var _wait := 0.0
var _stuck := 0.0
var _steps := 0.0
var _dice := RandomNumberGenerator.new()
var _figure: Node3D

func _ready() -> void:
	_dice.seed = seed_number
	collision_layer = 0
	floor_snap_length = 0.45
	var shape := CollisionShape3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.radius = 0.28
	capsule.height = 1.6
	shape.shape = capsule
	shape.position.y = 0.8
	add_child(shape)
	_figure = _dress()
	add_child(_figure)
	add_to_group("townsfolk")
	global_position = house.place(room, "inside") + Vector3.UP * 0.1
	_figure.rotation.y = _dice.randf() * TAU
	_wait = _dice.randf_range(0.5, rest_seconds.y)

## Leaves the house now.
func go_out() -> void:
	state = &"leaving"
	_path = [house.place(room, "sill"), house.place(room, "outside")]

func go_home() -> void:
	state = &"returning"
	_path = [house.place(room, "outside"), house.place(room, "sill"), house.place(room, "inside")]

func _stroll() -> void:
	state = &"strolling"
	var door := house.place(room, "sill")
	var out := house.place(room, "outside")
	var ahead := Vector3(out.x - door.x, 0.0, out.z - door.z).normalized()
	_path = [out + ahead * _dice.randf_range(0.6, 3.0) + ahead.cross(Vector3.UP) * _dice.randf_range(-4.0, 4.0)]

func _physics_process(delta: float) -> void:
	var walk := Vector3.ZERO
	if _path.is_empty():
		_wait -= delta
		if _wait <= 0.0: _next()
	else:
		var to := _path[0] - global_position
		to.y = 0.0
		if to.length() < 0.15:
			_path.pop_front()
			_stuck = 0.0
			if _path.is_empty(): _stop()
		# People wait for a door instead of walking through it.
		elif not _door_in_the_way(to.length()):
			walk = to.normalized() * speed_metres_per_second
	velocity = Vector3(walk.x, 0.0 if is_on_floor() else velocity.y + get_gravity().y * delta, walk.z)
	var before := global_position
	move_and_slide()
	if walk != Vector3.ZERO:
		var moved := Vector2(global_position.x - before.x, global_position.z - before.z).length()
		_stuck = _stuck + delta if moved < speed_metres_per_second * delta * 0.3 else 0.0
		# Something is in the way of a stroll, so this is far enough.
		if _stuck > STUCK_SECONDS and state == &"strolling":
			_path.clear()
			_stop()
		_steps += delta * 9.0
		_figure.rotation.y = lerp_angle(_figure.rotation.y, atan2(walk.x, walk.z), minf(delta * 8.0, 1.0))
	_figure.position.y = absf(sin(_steps)) * 0.045 if walk != Vector3.ZERO else 0.0
	_figure.rotation.z = sin(_steps) * 0.035 if walk != Vector3.ZERO else 0.0

func _door_in_the_way(metres_to_go: float) -> bool:
	if house.is_open(room): return false
	if state == &"leaving": return _path.size() == 1 and global_position.distance_to(house.place(room, "sill")) < 0.6
	return state == &"returning" and _path.size() == 2 and metres_to_go < 1.2

func _stop() -> void:
	_stuck = 0.0
	_wait = _dice.randf_range(rest_seconds.x, rest_seconds.y) if state == &"returning" else _dice.randf_range(0.8, 4.0)
	arrived.emit(state)
	state = {&"leaving": &"outside", &"strolling": &"outside", &"returning": &"inside"}.get(state, state)

func _next() -> void:
	if state == &"inside": go_out()
	elif _dice.randf() < 0.65: _stroll()
	else: go_home()

func _dress() -> Node3D:
	var look := preload("res://train_look/nt_look.gd").new()
	look.emission_energy = 0.0
	var cloth: Color = CLOTHS[_dice.randi() % CLOTHS.size()]
	var shawl: Color = SHAWLS[_dice.randi() % SHAWLS.size()]
	var skin: Color = SKINS[_dice.randi() % SKINS.size()]
	var tall := _dice.randf_range(0.92, 1.06)
	_part(look, _cone(0.17, 0.31, 0.95), cloth, Vector3(0, 0.51, 0))
	_part(look, _cone(0.30, 0.325, 0.09), cloth.darkened(0.35), Vector3(0, 0.08, 0))
	_part(look, _cone(0.20, 0.185, 0.07), Color("4a3428"), Vector3(0, 0.86, 0))
	_part(look, _cone(0.09, 0.27, 0.34), shawl, Vector3(0, 1.16, 0))
	for s in [-1, 1]:
		_part(look, _cone(0.055, 0.075, 0.52), cloth.lightened(0.06), Vector3(s * 0.25, 0.86, 0.03), Vector3(-6, 0, s * 9))
		_part(look, _ball(0.055), skin, Vector3(s * 0.295, 0.58, 0.06))
	_part(look, _ball(0.145), skin, Vector3(0, 1.43, 0.01))
	match _dice.randi() % 3:
		0:
			_part(look, _cone(0.02, 0.36, 0.17), Color("b89a62"), Vector3(0, 1.58, 0))
		1:
			_part(look, _ball(0.172), shawl.darkened(0.15), Vector3(0, 1.46, -0.035))
		2:
			_part(look, _cone(0.13, 0.155, 0.13), cloth.darkened(0.25), Vector3(0, 1.57, 0))
			_part(look, _cone(0.16, 0.165, 0.03), Color("2e2a30"), Vector3(0, 1.515, 0.02))
	look.scale = Vector3.ONE * tall
	return look

func _part(parent: Node3D, mesh: Mesh, color: Color, at: Vector3, turn := Vector3.ZERO) -> void:
	var m := MeshInstance3D.new()
	var paint := StandardMaterial3D.new()
	# The name tells nt_look.gd that nothing here is metal.
	paint.resource_name = "M_Env_Cloth"
	paint.albedo_color = color
	m.mesh = mesh
	mesh.surface_set_material(0, paint) if mesh is ArrayMesh else mesh.set("material", paint)
	m.position = at
	m.rotation_degrees = turn
	parent.add_child(m)

func _cone(top: float, bottom: float, high: float) -> CylinderMesh:
	var c := CylinderMesh.new()
	c.top_radius = top
	c.bottom_radius = bottom
	c.height = high
	c.radial_segments = 9
	c.rings = 1
	return c

func _ball(radius: float) -> SphereMesh:
	var b := SphereMesh.new()
	b.radius = radius
	b.height = radius * 2.0
	b.radial_segments = 10
	b.rings = 6
	return b
