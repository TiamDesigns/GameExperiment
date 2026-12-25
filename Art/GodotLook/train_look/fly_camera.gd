extends Camera3D
## Look around the scene: hold the right mouse button and move the mouse, W A S D to fly, Q and E for down and up, Shift for faster.
## R returns to the picture's view. 1, 2 and 3 switch between the day scene, the night town and the train arriving in town.
## G plays from the game's camera with a stand-in hero: arrow keys walk, C changes the camera, T turns it round the train, V switches the smoke's clear view on and off.

@export var speed_metres_per_second := 12.0
var _home: Transform3D
var _home_fov: float
## Name, metres from the hero, degrees down, vertical field of view. The first is the camera chosen for the game.
const VIEWS := [["Game 25 m", 25.0, 50.0, 36.0], ["Steep 25 m", 25.0, 60.0, 36.0], ["Far 55 m", 55.0, 50.0, 36.0], ["Close 12 m", 12.0, 45.0, 50.0], ["Low 8 m", 8.0, 22.0, 60.0]]
const DECK_HEIGHT_M := 5.4
var _hero: MeshInstance3D
var _view := 0
var _turn_degrees := 0.0

func _ready() -> void:
	_home = global_transform
	_home_fov = fov

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_RIGHT:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED if event.pressed else Input.MOUSE_MODE_VISIBLE
	elif event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		rotation.y -= event.relative.x * 0.003
		rotation.x = clampf(rotation.x - event.relative.y * 0.003, -1.5, 1.5)
	elif event is InputEventKey and event.pressed and not event.echo:
		match event.physical_keycode:
			KEY_R:
				if _hero:
					_hero.queue_free()
					_hero = null
				global_transform = _home
				fov = _home_fov
			KEY_G:
				_view = 0
				_turn_degrees = 0.0
				game_view()
			KEY_C:
				_view = (_view + 1) % VIEWS.size()
			KEY_T:
				_turn_degrees = fposmod(_turn_degrees + 45.0, 360.0)
			KEY_V:
				var smoke := get_tree().current_scene.find_child("Effects")
				if smoke: smoke.enabled = not smoke.enabled
			KEY_1:
				get_tree().change_scene_to_file("res://train_look/scenes/day_sand.tscn")
			KEY_2:
				get_tree().change_scene_to_file("res://train_look/scenes/night_town.tscn")
			KEY_3:
				get_tree().change_scene_to_file("res://train_look/scenes/town_arrival.tscn")

## Puts a stand-in hero, 1.8 m tall, on the deck and follows it.
func game_view(target := Vector3(0, DECK_HEIGHT_M, 8)) -> void:
	if _hero == null:
		_hero = MeshInstance3D.new()
		var body := CapsuleMesh.new()
		body.height = 1.8
		body.radius = 0.4
		_hero.mesh = body
		var paint := StandardMaterial3D.new()
		paint.albedo_color = Color(0.85, 0.2, 0.16)
		_hero.material_override = paint
		var feet := Node3D.new()
		feet.add_to_group("heroes")
		feet.position.y = -0.9
		_hero.add_child(feet)
		get_parent().add_child(_hero)
	_hero.global_position = target + Vector3.UP * 0.9
	_follow()

func _follow() -> void:
	var v: Array = VIEWS[_view]
	var turn := deg_to_rad(_turn_degrees)
	var down := deg_to_rad(v[2])
	var feet := _hero.global_position - Vector3.UP * 0.9
	fov = v[3]
	global_position = feet + Vector3(cos(turn) * cos(down), sin(down), -sin(turn) * cos(down)) * v[1]
	look_at(feet)

func _walk(delta: float) -> void:
	var go := Vector2(
		float(Input.is_physical_key_pressed(KEY_RIGHT)) - float(Input.is_physical_key_pressed(KEY_LEFT)),
		float(Input.is_physical_key_pressed(KEY_UP)) - float(Input.is_physical_key_pressed(KEY_DOWN)))
	var ahead := Vector3(-cos(deg_to_rad(_turn_degrees)), 0.0, sin(deg_to_rad(_turn_degrees)))
	var step := (ahead * go.y + ahead.cross(Vector3.UP) * go.x).limit_length() * 6.0 * delta
	_hero.global_position = (_hero.global_position + step).clamp(Vector3(-4.5, 0.0, -9.0), Vector3(4.5, 100.0, 75.0))
	_follow()

func _process(delta: float) -> void:
	if Engine.get_process_frames() % 30 == 0:
		get_window().title = "The Night Train look test  |  %d frames a second  |  1 day, 2 night, %s"  % [Engine.get_frames_per_second(), ("%s: arrows walk, C camera, T turn, V clear smoke on or off, R picture" % VIEWS[_view][0]) if _hero else "G play from the game camera, right mouse + WASD to fly"]
	if _hero:
		_walk(delta)
		return
	var d := Vector3(
		float(Input.is_physical_key_pressed(KEY_D)) - float(Input.is_physical_key_pressed(KEY_A)),
		float(Input.is_physical_key_pressed(KEY_E)) - float(Input.is_physical_key_pressed(KEY_Q)),
		float(Input.is_physical_key_pressed(KEY_S)) - float(Input.is_physical_key_pressed(KEY_W)))
	if d != Vector3.ZERO:
		var fast := 4.0 if Input.is_physical_key_pressed(KEY_SHIFT) else 1.0
		translate(d.normalized() * speed_metres_per_second * fast * delta)
