class_name NTWalker
extends CharacterBody3D
## Stand-in hero for walking tests: a capsule 1.8 m tall that the arrow keys move. Swap it for the real hero; the towns only need a CharacterBody3D.
## The origin is at the feet. It climbs slopes up to Godot's default 45 degrees, which every stair, step and ramp in the towns stays under.

## Higher walks faster.
@export var speed_metres_per_second := 6.0
const HEIGHT_M := 1.8
const RADIUS_M := 0.4
## Shows through walls, so players never lose their hero behind a house.
const BEHIND_WALLS := Color(1.0, 0.45, 0.35, 0.6)
## Way to walk, x to the right and y ahead as seen on screen. Tests set this and turn off read_keys.
var go := Vector2.ZERO
var read_keys := true
## Degrees the camera is turned, so that up on the keyboard is up on the screen.
var turn_degrees := 0.0
var _start := Vector3.ZERO
var _roofs: Array = []

func _ready() -> void:
	_start = global_position
	floor_snap_length = 0.4
	var shape := CollisionShape3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.height = HEIGHT_M
	capsule.radius = RADIUS_M
	shape.shape = capsule
	shape.position.y = HEIGHT_M * 0.5
	add_child(shape)
	var body := MeshInstance3D.new()
	var mesh := CapsuleMesh.new()
	mesh.height = HEIGHT_M
	mesh.radius = RADIUS_M
	body.mesh = mesh
	body.position.y = HEIGHT_M * 0.5
	var paint := StandardMaterial3D.new()
	paint.albedo_color = Color(0.85, 0.2, 0.16)
	paint.stencil_mode = BaseMaterial3D.STENCIL_MODE_XRAY
	paint.stencil_color = BEHIND_WALLS
	body.material_override = paint
	add_child(body)
	# clear_view.gd keeps smoke away from everything in this group.
	add_to_group("heroes")
	# Roofs over a walkway are their own mesh, named ..._Roof.
	for roof: MeshInstance3D in get_tree().current_scene.find_children("*_Roof", "MeshInstance3D", true, false) if get_tree().current_scene else []:
		_roofs.append([roof, roof.global_transform * roof.get_aabb()])

func _exit_tree() -> void:
	for r in _roofs:
		if is_instance_valid(r[0]): r[0].cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON

func back_to_start() -> void:
	velocity = Vector3.ZERO
	global_position = _start

func _physics_process(delta: float) -> void:
	if read_keys:
		go = Vector2(
			float(Input.is_physical_key_pressed(KEY_RIGHT)) - float(Input.is_physical_key_pressed(KEY_LEFT)),
			float(Input.is_physical_key_pressed(KEY_UP)) - float(Input.is_physical_key_pressed(KEY_DOWN)))
	var ahead := Vector3(-cos(deg_to_rad(turn_degrees)), 0.0, sin(deg_to_rad(turn_degrees)))
	var walk := (ahead * go.y + ahead.cross(Vector3.UP) * go.x).limit_length() * speed_metres_per_second
	velocity = Vector3(walk.x, velocity.y, walk.z)
	if is_on_floor(): velocity.y = 0.0
	else: velocity += get_gravity() * delta
	move_and_slide()
	if global_position.y < -10.0: back_to_start()
	for r in _roofs:
		var b: AABB = r[1]
		var under := Rect2(b.position.x, b.position.z, b.size.x, b.size.z).has_point(Vector2(global_position.x, global_position.z)) and global_position.y > 2.0
		r[0].cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY if under else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
