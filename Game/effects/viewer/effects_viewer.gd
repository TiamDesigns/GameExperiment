extends Node3D
## Plays every sample effect on a small stage, so its versions can be compared.
##
## 1 to 7 pick an effect, left and right pick a version, Space plays it again, the mouse wheel zooms, C moves the camera
## closer, P pauses and S slows time. Run with "-- --record=name" to play one effect and quit, for making clips.

const LIST := "res://effects/viewer/effects_list.json"
const EFFECT_FOLDER := "res://effects/fx/"
const DOWN_ANGLE := 50.0
const GAME_DISTANCE := 25.0
const ENEMY := Color(0.62, 0.2, 0.26)
const ENEMY_DARK := Color(0.3, 0.1, 0.2)
const HERO := Color(0.16, 0.56, 0.6)
const HERO_LIGHT := Color(0.9, 0.84, 0.72)
const GROUND := Color(0.36, 0.33, 0.4)
const TRAVEL_SPEED := 9.0

var groups: Array = []
var group_index := 0
var version_index := 0

var _emitter: Node3D
var _stage: Node3D
var _figures: Array[Node3D] = []
var _moving: Array[Node3D] = []
var _time := 0.0
var _hits: Array = []
var _shake := 0.0
var _distance := GAME_DISTANCE
var _focus := Vector3.ZERO
var _recording := ""
var _most := {"particles": 0, "draws": 0, "vertices": 0}

@onready var _camera: Camera3D = $Camera
@onready var _title: Label = $Panel/Margin/Lines/Title
@onready var _numbers: Label = $Panel/Margin/Lines/Numbers


func _ready() -> void:
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(LIST))
	groups = data["groups"]
	for argument in OS.get_cmdline_user_args():
		if argument.begins_with("--record="):
			_recording = argument.trim_prefix("--record=")
	if _recording != "":
		$Panel.visible = false
		for g in groups.size():
			var versions: Array = groups[g]["versions"]
			for v in versions.size():
				if versions[v]["file"] == _recording:
					group_index = g
					version_index = v
	play()


func _process(delta: float) -> void:
	_time += delta
	for hit: Array in _hits.duplicate():
		if _time >= float(hit[0]):
			_hits.erase(hit)
			_knock(int(hit[1]), float(hit[2]))
	_move_figures(delta)
	for thing in _moving:
		thing.position.x = fposmod(thing.position.x - TRAVEL_SPEED * delta + 30.0, 60.0) - 30.0
	_shake = move_toward(_shake, 0.0, delta * 1.6)
	_place_camera()
	_count()
	if _recording != "" and _time >= _seconds() + _warm() + (0.0 if _loops() else 0.05):
		print("MOST %s %s" % [_recording, JSON.stringify(_most)])
		get_tree().quit()


func _unhandled_input(event: InputEvent) -> void:
	var key := event as InputEventKey
	if key != null and key.pressed and not key.echo:
		if key.keycode >= KEY_1 and key.keycode < KEY_1 + groups.size():
			group_index = key.keycode - KEY_1
			version_index = 0
			play()
		match key.keycode:
			KEY_RIGHT, KEY_LEFT:
				var count: int = groups[group_index]["versions"].size()
				version_index = posmod(version_index + (1 if key.keycode == KEY_RIGHT else -1), count)
				play()
			KEY_SPACE:
				play()
			KEY_C:
				_distance = 12.0 if _distance > 13.0 else GAME_DISTANCE
			KEY_S:
				Engine.time_scale = 0.25 if Engine.time_scale > 0.5 else 1.0
			KEY_P:
				Engine.time_scale = 0.0 if Engine.time_scale > 0.0 else 1.0
	var button := event as InputEventMouseButton
	if button != null and button.pressed:
		if button.button_index == MOUSE_BUTTON_WHEEL_UP:
			_distance = maxf(_distance * 0.9, 5.0)
		elif button.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			_distance = minf(_distance * 1.1, 80.0)


## Clears the stage and plays the picked effect from its start.
func play() -> void:
	var group: Dictionary = groups[group_index]
	var version: Dictionary = group["versions"][version_index]
	if _emitter != null:
		_emitter.queue_free()
	_time = 0.0
	_hits = version.get("hits", []).duplicate()
	_distance = float(group.get("distance", GAME_DISTANCE))
	_build_stage(group["stage"])
	_emitter = ClassDB.instantiate("EffekseerEmitter3D")
	_emitter.set("effect", load(EFFECT_FOLDER + version["file"] + ".efkefc"))
	_emitter.set("autoplay", false)
	_stage.add_child(_emitter)
	_emitter.position = _effect_place(group["stage"])
	_emitter.call("play")
	if group.get("loop", false) == false:
		_emitter.connect("finished", _on_finished)
	_title.text = "%s: %s   %s：%s" % [group["en"], version["en"], group["zh"], version["zh"]]


func _on_finished() -> void:
	if _recording == "":
		await get_tree().create_timer(0.8).timeout
		if not _emitter.call("is_playing"):
			play()


func _seconds() -> float:
	var group: Dictionary = groups[group_index]
	return float(group["versions"][version_index].get("seconds", group["seconds"]))


func _warm() -> float:
	return float(groups[group_index].get("warm", 0.0))


func _loops() -> bool:
	return groups[group_index].get("loop", false)


func _effect_place(stage: String) -> Vector3:
	match stage:
		"fog":
			return Vector3(-3.5, 0.0, 0.0)
		"fire":
			return Vector3(0.0, 4.25, 0.0)
	return Vector3.ZERO


func _place_camera() -> void:
	var back := Vector3(0.0, sin(deg_to_rad(DOWN_ANGLE)), cos(deg_to_rad(DOWN_ANGLE))) * _distance
	var jolt := Vector3(sin(_time * 71.0), sin(_time * 83.0 + 1.0), 0.0) * _shake * 0.35
	_camera.position = _focus + back
	_camera.look_at(_focus)
	_camera.position += _camera.basis * jolt


func _count() -> void:
	var system := Engine.get_singleton("EffekseerSystem")
	if system == null:
		return
	var now := {"particles": system.call("get_total_instance_count"), "draws": system.call("get_total_draw_call_count"), "vertices": system.call("get_total_draw_vertex_count")}
	for key: String in now:
		_most[key] = maxi(_most[key], now[key])
	_numbers.text = "%d FPS    %d particles    %d draws" % [Engine.get_frames_per_second(), now["particles"], now["draws"]]


func _knock(index: int, power: float) -> void:
	_shake = maxf(_shake, power * 0.9)
	if index < _figures.size():
		var figure := _figures[index]
		figure.set_meta("speed", Vector3(4.0 * power, 9.0 * power, (1.0 - index) * -2.2 * power))
		figure.set_meta("turn", Vector3(-3.0 * (1.0 - index), 2.0, -6.0) * power)


func _move_figures(delta: float) -> void:
	for figure in _figures:
		if not figure.has_meta("speed"):
			continue
		var speed: Vector3 = figure.get_meta("speed")
		var turn: Vector3 = figure.get_meta("turn")
		speed.y -= 22.0 * delta
		figure.position += speed * delta
		figure.rotation += turn * delta
		if figure.position.y <= 0.0 and speed.y < 0.0:
			figure.position.y = 0.0
			speed = Vector3(speed.x * 0.4, absf(speed.y) * 0.25, speed.z * 0.4)
			turn *= 0.35
			# Lying flat on its side is how a beaten figure ends.
			if speed.length() < 1.5:
				speed = Vector3.ZERO
				turn = Vector3.ZERO
		if speed == Vector3.ZERO:
			figure.rotation.z = lerp_angle(figure.rotation.z, deg_to_rad(-90.0) if power_was_big(figure) else 0.0, minf(1.0, delta * 9.0))
			figure.rotation.x = lerp_angle(figure.rotation.x, 0.0, minf(1.0, delta * 9.0))
			figure.position.y = lerpf(figure.position.y, 0.3 if power_was_big(figure) else 0.0, minf(1.0, delta * 9.0))
		else:
			figure.set_meta("top", maxf(figure.get_meta("top", 0.0), figure.position.y))
		figure.set_meta("speed", speed)
		figure.set_meta("turn", turn)


func power_was_big(figure: Node3D) -> bool:
	return float(figure.get_meta("top", 0.0)) > 1.2


func _build_stage(kind: String) -> void:
	if _stage != null:
		_stage.queue_free()
	_stage = Node3D.new()
	add_child(_stage)
	_figures.clear()
	_moving.clear()
	_focus = Vector3(0.0, 0.8, 0.0)
	match kind:
		"battle":
			_add_scenery(false)
			for at: Vector3 in [Vector3(-3.4, 0, 0.8), Vector3(0, 0, -0.8), Vector3(3.4, 0, 0.8)]:
				_add_enemy(at)
			_add_hero(Vector3(-9, 0, 0))
		"line":
			_add_scenery(false)
			for x: float in [-4.5, 0.0, 4.5]:
				_add_enemy(Vector3(x, 0, 0))
			_add_hero(Vector3(-9.5, 0, 5.2))
		"heal":
			_add_scenery(false)
			for at: Vector3 in [Vector3(-3.0, 0, 0.8), Vector3(0, 0, -0.8), Vector3(3.0, 0, 0.8)]:
				_add_hero(at)
		"fog":
			_focus = Vector3(1.0, 1.0, 0.0)
			_add_scenery(true)
			_add_track()
			_add_model("Carriage", Vector3(8.6, 0.24, 0.0))
			_add_hero(Vector3(4.2, 4.64, 1.0))
		"fire":
			_focus = Vector3(0.0, 5.3, 0.0)
			_add_scenery(true)
			_add_track()
			_add_model("Engine", Vector3(-FIRE_IN_ENGINE.x, 0.0, -FIRE_IN_ENGINE.z))


## Where the middle of the coal hole is on the engine model.
const FIRE_IN_ENGINE := Vector3(3.4, 4.1, 0.0)


func _add_scenery(moves: bool) -> void:
	var random := RandomNumberGenerator.new()
	random.seed = 7
	for index in 44:
		var side := -1.0 if index % 2 == 0 else 1.0
		var at := Vector3(random.randf_range(-30.0, 30.0), 0.0, side * random.randf_range(8.6, 16.0))
		var size := random.randf_range(0.3, 1.2)
		var rock := NTLook.add_box(_stage, at + Vector3.UP * size * 0.3, Vector3(size, size * 0.8, size * 0.9), Color(0.42, 0.37, 0.44).darkened(random.randf_range(0.0, 0.3)))
		rock.rotation = Vector3(random.randf_range(-0.3, 0.3), random.randf_range(0.0, 3.0), random.randf_range(-0.3, 0.3))
		if moves:
			_moving.append(rock)
	for index in 40:
		var patch := MeshInstance3D.new()
		var disc := CylinderMesh.new()
		disc.top_radius = random.randf_range(0.5, 2.4)
		disc.bottom_radius = disc.top_radius
		disc.height = 0.02
		disc.radial_segments = 9
		patch.mesh = disc
		patch.position = Vector3(random.randf_range(-30.0, 30.0), 0.0, random.randf_range(-16.0, 16.0))
		patch.scale.z = random.randf_range(0.4, 0.8)
		patch.material_override = NTLook.material(GROUND.lightened(random.randf_range(0.02, 0.1)) if index % 2 else GROUND.darkened(random.randf_range(0.04, 0.12)), 0.0)
		_stage.add_child(patch)
		if moves:
			_moving.append(patch)


func _add_track() -> void:
	for z: float in [-5.4, -3.2, 3.2, 5.4]:
		NTLook.add_box(_stage, Vector3(0.0, 0.17, z), Vector3(64.0, 0.14, 0.14), Color(0.4, 0.4, 0.46), 1.0)
	for index in 60:
		for z: float in [-4.3, 4.3]:
			_moving.append(NTLook.add_box(_stage, Vector3(index - 30.0, 0.05, z), Vector3(0.42, 0.1, 3.2), Color(0.3, 0.2, 0.18), 1.0))


func _add_model(part: String, at: Vector3) -> void:
	var scene: PackedScene = load("res://effects/viewer/models/SM_%s_Hull.fbx" % part)
	var model := scene.instantiate() as Node3D
	model.position = at
	_stage.add_child(model)
	var paint := ShaderMaterial.new()
	paint.shader = preload("res://effects/viewer/textured_toon.gdshader")
	paint.set_shader_parameter("color_texture", load("res://effects/viewer/Textures/T_Train_%s_D.png" % part))
	paint.set_shader_parameter("glow_texture", load("res://effects/viewer/Textures/T_Train_%s_E.png" % part))
	paint.next_pass = NTLook.material(Color.WHITE, 2.0).next_pass
	for child in model.find_children("*", "MeshInstance3D", true, false):
		var mesh := child as MeshInstance3D
		mesh.visible = not mesh.name.begins_with("UCX")
		mesh.material_override = paint


func _add_figure(at: Vector3) -> Node3D:
	var figure := Node3D.new()
	figure.position = at
	_stage.add_child(figure)
	return figure


func _add_enemy(at: Vector3) -> void:
	var figure := _add_figure(at)
	var body := CylinderMesh.new()
	body.top_radius = 0.42
	body.bottom_radius = 0.78
	body.height = 1.5
	NTLook.add_mesh(figure, body, Vector3(0, 0.75, 0), ENEMY, NTLook.HERO_LINE_PIXELS)
	var head := SphereMesh.new()
	head.radius = 0.46
	head.height = 0.92
	NTLook.add_mesh(figure, head, Vector3(-0.1, 1.85, 0), ENEMY, NTLook.HERO_LINE_PIXELS)
	for side: float in [-1.0, 1.0]:
		var horn := CylinderMesh.new()
		horn.top_radius = 0.0
		horn.bottom_radius = 0.16
		horn.height = 0.6
		NTLook.add_mesh(figure, horn, Vector3(-0.1, 2.35, side * 0.3), HERO_LIGHT, NTLook.HERO_LINE_PIXELS).rotation.x = side * 0.5
		NTLook.add_box(figure, Vector3(-0.25, 1.1, side * 0.72), Vector3(0.7, 0.3, 0.3), ENEMY_DARK, NTLook.HERO_LINE_PIXELS)
	_figures.append(figure)


func _add_hero(at: Vector3) -> void:
	var figure := _add_figure(at)
	var coat := CylinderMesh.new()
	coat.top_radius = 0.24
	coat.bottom_radius = 0.48
	coat.height = 1.25
	NTLook.add_mesh(figure, coat, Vector3(0, 0.63, 0), HERO, NTLook.HERO_LINE_PIXELS)
	var head := SphereMesh.new()
	head.radius = 0.24
	head.height = 0.48
	NTLook.add_mesh(figure, head, Vector3(0, 1.45, 0), HERO_LIGHT, NTLook.HERO_LINE_PIXELS)
	var cap := CylinderMesh.new()
	cap.top_radius = 0.34
	cap.bottom_radius = 0.28
	cap.height = 0.2
	NTLook.add_mesh(figure, cap, Vector3(0, 1.66, 0), HERO.darkened(0.45), NTLook.HERO_LINE_PIXELS)
