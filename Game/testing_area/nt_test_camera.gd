class_name NTTestCamera
extends Camera3D
## Two cameras in one: it follows the hero from above, or flies freely.

const REFERENCE_FOV := 60.0

var settings: NTTestSettings
var hero: NTHero
var is_free := false
var closest_wall := INF  ## Distance from the hero to the first thing in the way. Used by "Camera moves closer".

var ink := MeshInstance3D.new()  ## Draws the ink lines over the whole picture, as InkLines in camera/hero_camera.tscn does.
var ink_material := ShaderMaterial.new()

var _aim := Vector3.ZERO
var _floor_height := 0.0  ## Height of the last floor the hero stood on.
var _lead := Vector3.ZERO
var _reach := 25.0
var _free_speed := 12.0
var _free_turn := Vector2.ZERO
var _seconds := 0.0
var _snapped_at := -10  ## Physics step of the last jump.


func _ready() -> void:
	_add_ink()
	# It reads the hero's smoothed position itself. Smoothing twice would lag behind.
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	attributes = CameraAttributesPractical.new()
	# The game measures the field of view from side to side, so this does too.
	keep_aspect = Camera3D.KEEP_WIDTH
	near = 0.1
	far = 600.0
	make_current()


func _add_ink() -> void:
	var screen := QuadMesh.new()
	screen.size = Vector2(2, 2)
	ink_material.shader = preload("res://train_look/shaders/nt_ink.gdshader")
	ink_material.render_priority = -100
	ink.mesh = screen
	ink.material_override = ink_material
	ink.position = Vector3.FORWARD
	ink.extra_cull_margin = 16384.0
	ink.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(ink)


func _process(delta: float) -> void:
	# Slow motion shouldn't slow the free camera.
	var real_delta := delta / maxf(Engine.time_scale, 0.01)
	_seconds += real_delta
	if is_free:
		_fly(real_delta)
	else:
		_follow(delta)
	_focus()


func set_free(free: bool) -> void:
	is_free = free
	if free:
		projection = PROJECTION_PERSPECTIVE
		_free_turn = Vector2(rotation.x, rotation.y)
		rotation.z = 0.0
	else:
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
		snap()


## Jumps straight to the hero, for example after a teleport.
func snap() -> void:
	_snapped_at = Engine.get_physics_frames()
	_floor_height = hero.global_position.y
	_aim = _goal()
	_lead = Vector3.ZERO
	_reach = distance()


## The distance slider, or the distance that keeps the hero as large as at 60 degrees.
func distance() -> float:
	var wanted := settings.number("distance")
	if settings.values.keep_size:
		wanted *= tan(deg_to_rad(REFERENCE_FOV) / 2.0) / tan(deg_to_rad(settings.number("fov")) / 2.0)
	return wanted


## Turns or tilts from dragging the mouse.
func drag(pixels: Vector2) -> void:
	if is_free:
		_free_turn.x = clampf(_free_turn.x - pixels.y * 0.003, -1.55, 1.55)
		_free_turn.y -= pixels.x * 0.003
	else:
		settings.change("turn", wrapf(settings.number("turn") - pixels.x * 0.25, -180.0, 180.0))
		settings.change("down_angle", settings.number("down_angle") + pixels.y * 0.2)


func wheel(steps: float) -> void:
	if is_free:
		_free_speed = clampf(_free_speed * pow(1.2, -steps), 1.0, 120.0)
	else:
		settings.change("distance", snappedf(settings.number("distance") * pow(1.06, steps), 0.5))


func _goal() -> Vector3:
	var goal := hero.get_global_transform_interpolated().origin
	if _just_snapped():
		goal = hero.global_position
	if hero.is_standing() or hero.is_climbing():
		_floor_height = goal.y
	elif settings.values.steady_jump:
		# Falling off something still has to move the camera down.
		goal.y = minf(_floor_height, goal.y)
	return goal


## The hero's smoothed position still shows the old place until the next physics steps are done.
func _just_snapped() -> bool:
	return Engine.get_physics_frames() - _snapped_at < 3


func _follow(delta: float) -> void:
	var goal := _goal()
	if _just_snapped():
		_aim = goal
	var speed := Vector3(hero.velocity.x, 0, hero.velocity.z)
	var lead := speed.normalized() * minf(speed.length() / settings.number("run_speed"), 1.0) * settings.number("look_ahead")
	_lead = _lead.lerp(lead, 1.0 - exp(-3.0 * delta))
	var away := goal - _aim
	var free_space := settings.number("dead_zone")
	if away.length() > free_space:
		_aim = _aim.lerp(goal - away.normalized() * free_space, 1.0 - exp(-settings.number("follow") * delta))

	var turn := deg_to_rad(settings.number("turn"))
	var down := deg_to_rad(settings.number("down_angle"))
	var ahead := Vector3.FORWARD.rotated(Vector3.UP, turn) * settings.number("aim_forward")
	var target := _aim + _lead + ahead + Vector3.UP * settings.number("aim_height")
	var wanted := distance()
	if int(settings.values.see_mode) == 4 and closest_wall < wanted:
		wanted = clampf(closest_wall - 0.4, 2.5, wanted)
	_reach = lerpf(_reach, wanted, 1.0 - exp(-settings.number("see_speed") * delta)) if int(settings.values.see_mode) == 4 else wanted

	basis = Basis.from_euler(Vector3(-down, turn, 0))
	fov = settings.number("fov")
	if settings.values.flat:
		projection = PROJECTION_ORTHOGONAL
		# The same width of world as the perspective view shows at the hero.
		size = 2.0 * _reach * tan(deg_to_rad(fov) / 2.0)
		position = target + basis.z * maxf(_reach, 80.0)
	else:
		projection = PROJECTION_PERSPECTIVE
		position = target + basis.z * _reach
	_wobble()


func _wobble() -> void:
	var shake := settings.number("shake")
	if shake > 0.0:
		var t := _seconds * 22.0
		position += (basis.x * sin(t * 1.31) * cos(t * 0.73) + basis.y * sin(t * 1.77 + 2.0) * cos(t * 0.57)) * shake * _reach * 0.015
	var sway := settings.number("sway")
	if sway > 0.0:
		rotate_object_local(Vector3.BACK, deg_to_rad(sin(_seconds * 1.7) * 2.5 * sway))
		position += Vector3.UP * sin(_seconds * 3.1) * 0.12 * sway


func _fly(delta: float) -> void:
	rotation = Vector3(_free_turn.x, _free_turn.y, 0)
	fov = settings.number("fov")
	if NTTestPanel.is_typing(get_viewport()):
		return
	var wish := Input.get_vector("move_left", "move_right", "move_up", "move_down")
	var rise := float(Input.is_physical_key_pressed(KEY_E)) - float(Input.is_physical_key_pressed(KEY_Q))
	var fast := 4.0 if Input.is_physical_key_pressed(KEY_SHIFT) else 1.0
	position += (basis * Vector3(wish.x, 0, wish.y) + Vector3.UP * rise) * _free_speed * fast * delta


func _focus() -> void:
	var blur := settings.number("focus_blur")
	var lens := attributes as CameraAttributesPractical
	lens.dof_blur_far_enabled = blur > 0.0
	lens.dof_blur_near_enabled = blur > 0.0
	if blur <= 0.0:
		return
	var to_hero := absf((global_transform.affine_inverse() * (hero.get_global_transform_interpolated().origin + Vector3.UP * 0.9)).z)
	var half_range := settings.number("focus_range") / 2.0
	lens.dof_blur_amount = blur
	lens.dof_blur_far_distance = to_hero + half_range
	lens.dof_blur_far_transition = half_range
	lens.dof_blur_near_distance = maxf(to_hero - half_range, 0.1)
	lens.dof_blur_near_transition = half_range
