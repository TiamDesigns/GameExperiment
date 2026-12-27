extends Node3D
## Runs the train through random ice on the track, so shapes, speeds and the seven ways of breaking can be compared.
## Open smash_test.tscn and press F6. The panel shows the keys.
##
## For recording and testing, options go after "--" on the command line:
## fps=PATH.csv turns vsync off and writes the time of every frame.
## markers puts six flat pink heroes on the engine, so a picture shows how much of them the effect hides.
## style=glass cam=side|game|low slow=0.25 scale=0.5 panel=off speed=16 size=1 shape=random|block|spires|... seed=7 blocks=3 run_up=46 log=PATH.csv tour (plays every style once, then quits)

const TRAIN := "res://train_look/train/Godot/"
const MODELS := "res://train_look/models/"
const SHADERS := "res://train_look/shaders/"
const GROUND_Y := -0.26
## The very front of the engine, measured from the middle of the first car.
const NOSE_Z := -16.4
## The run ends this many metres after the last block.
const RUN_OUT_M := 62.0
const GAP_M := 60.0
## Ice starts getting ready this many seconds before the hit.
const PREPARE_S := 3.0
const DECK_Y := 4.4
const CAMERAS := ["side", "game", "low"]
const CAMERA_NAMES := {"side": "Picture", "game": "Game, 25 m", "low": "Trackside"}

var styles: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://smash_test/smash_styles.json"))
var style_id := "blend"
var momentum := NTTrainMomentum.new()
var block_count := 1
var block_size := 1.0
## A name from "shapes" in smash_rules.json, or "random" for a different one each time.
var shape_id := "random"
## Decides the shapes and the breaks. The same number gives the same ice again.
var ice_seed := randi() % 100000
var slow := 1.0
var camera_id := "side"
var auto_next := false
## The run starts this many metres before the first block.
var run_up_m := 46.0

var _train := Node3D.new()
var _hull := AnimatableBody3D.new()
var _wheels: Array = []
var _blocks: Array[NTIceBlock] = []
var _camera := Camera3D.new()
var _hero := MeshInstance3D.new()
var _hud: Label
var _about: Label
var _buttons := {}
var _shake := 0.0
var _freeze := 0.0
var _clock := 0.0
var _since_hit := 99.0
var _last_loss := Vector2.ZERO
var _riding: Array[Node3D] = []
var _log: FileAccess
var _speed_log: FileAccess
var _last_tick := 0
var _effects := {}
var _tour: Array = []
var _touring := false
var _look_at := Vector3.ZERO


func _ready() -> void:
	# Smooth motion between physics steps. It matters most in slow motion.
	get_tree().physics_interpolation = true
	RenderingServer.global_shader_parameter_set("nt_band_soft", 1.0)
	for id: String in styles: _effects[styles[id].effect] = load("res://smash_test/effects/%s.efkefc" % styles[id].effect)
	_build_world()
	_build_train()
	add_child(_camera)
	_camera.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_camera.far = 600.0
	_camera.near = 0.5
	_add_ink()
	_build_panel()
	_read_options()
	restart()


func _read_options() -> void:
	for a in OS.get_cmdline_user_args():
		var key := a.get_slice("=", 0)
		var value := a.get_slice("=", 1)
		match key:
			"style": style_id = value
			"cam": camera_id = value
			"slow": slow = float(value)
			"speed": momentum.cruise_mps = float(value)
			"run_up": run_up_m = float(value)
			"size": block_size = float(value)
			"shape": shape_id = value
			"seed": ice_seed = int(value)
			"blocks": block_count = int(value)
			"scale": get_viewport().scaling_3d_scale = float(value)
			"panel": $Panel.visible = value != "off"
			"log":
				_log = FileAccess.open(value, FileAccess.WRITE)
				_log.store_line("style,time_s,distance_m,speed_mps,loose_pieces,pieces_on_deck")
			"fps":
				DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
				_speed_log = FileAccess.open(value, FileAccess.WRITE)
				_speed_log.store_line("style,since_hit_s,frame_ms")
			"markers": _add_markers()
			"tour":
				_touring = true
				_tour = styles.keys()
				style_id = _tour.pop_front()


## Starts again with ice that has not been seen before, and never the same shape twice in a row.
func new_ice() -> void:
	var last: String = _blocks[0].kind if _blocks else ""
	for i in 20:
		ice_seed = randi() % 100000
		if _kinds(ice_seed)[0] != last: break
	restart()


## The shape of each block for this number. Every shape comes once before any comes back.
func _kinds(from_seed: int) -> Array:
	var all: Array = NTIceBlock.rules().shapes.keys() if shape_id == "random" else [shape_id]
	var rng := RandomNumberGenerator.new()
	rng.seed = from_seed
	for i in range(all.size() - 1, 0, -1):
		var j := rng.randi_range(0, i)
		var other: String = all[i]
		all[i] = all[j]
		all[j] = other
	return range(block_count).map(func(i: int) -> String: return all[i % all.size()])


## Puts the train back at the start and stands the ice for ice_seed on the track.
func restart() -> void:
	for b in _blocks: b.queue_free()
	for e in _riding:
		if is_instance_valid(e): e.queue_free()
	_blocks.clear()
	_riding.clear()
	momentum.speed_mps = momentum.cruise_mps
	_clock = 0.0
	_since_hit = 99.0
	_shake = 0.0
	_freeze = 0.0
	_last_loss = Vector2.ZERO
	var kinds := _kinds(ice_seed)
	var rng := RandomNumberGenerator.new()
	rng.seed = ice_seed
	for i in block_count:
		var b := NTIceBlock.new()
		b.style = styles[style_id]
		b.size_scale = block_size
		b.kind = kinds[i]
		b.shape_seed = rng.randi() % 1000000
		b.position = Vector3(0.0, GROUND_Y, -i * GAP_M)
		add_child(b)
		_blocks.append(b)
	_train.position.z = run_up_m - NOSE_Z
	_hull.position.z = _train.position.z
	_train.reset_physics_interpolation()
	_hull.reset_physics_interpolation()
	_update_panel()


func nose_z() -> float:
	return _train.position.z + NOSE_Z


func _physics_process(delta: float) -> void:
	if _freeze > 0.0: return
	_clock += delta
	var step := momentum.roll(delta)
	_train.position.z -= step
	_hull.position.z = _train.position.z
	for w: Array in _wheels: w[0].basis = Basis(Vector3.RIGHT, -step / 0.47) * w[0].basis
	for e in _riding:
		# The burst starts with the speed of the train and then stays behind, as real powder does.
		if is_instance_valid(e):
			e.position.z -= e.get_meta("speed") * delta
			e.set_meta("speed", e.get_meta("speed") * exp(-e.get_meta("drag") * delta))
	for b in _blocks:
		var gap := nose_z() - (b.position.z + b.near_side())
		var ahead: float = b.style.crack_ahead * momentum.speed_mps
		if b.is_smashed(): continue
		if gap < PREPARE_S * momentum.speed_mps: b.prepare(momentum.speed_mps)
		if gap <= 0.0: _smash(b)
		elif gap < ahead: b.crack(1.0 - gap / ahead)
	if _log:
		var loose := 0
		var on_deck := 0
		for b in _blocks:
			if not b.is_smashed(): continue
			for p in b.pieces:
				if not is_instance_valid(p): continue
				loose += 1
				var at := p.global_position - _train.position
				if at.y > DECK_Y and absf(at.x) < 4.9 and at.z > -6.4 and at.z < 76.0: on_deck += 1
		_log.store_line("%s,%.3f,%.3f,%.4f,%d,%d" % [style_id, _clock, run_up_m - nose_z(), momentum.speed_mps, loose, on_deck])
	if nose_z() < -(block_count - 1) * GAP_M - RUN_OUT_M: _finish_run()


func _finish_run() -> void:
	if _touring:
		if _tour.is_empty():
			get_tree().quit()
			return
		style_id = _tour.pop_front()
	elif auto_next:
		var all := styles.keys()
		style_id = all[(all.find(style_id) + 1) % all.size()]
	new_ice()


func _smash(b: NTIceBlock) -> void:
	var before := momentum.speed_mps
	var lost := momentum.smash(b.mass_kg)
	b.smash(momentum.speed_mps)
	_last_loss = Vector2(before, before - lost)
	_since_hit = 0.0
	_shake = b.style.shake * NTIceBlock.at_speed("shake", before)
	_freeze = b.style.hit_stop
	var e: Node3D = ClassDB.instantiate("EffekseerEmitter3D")
	e.set("effect", _effects[b.style.effect])
	e.set("autoplay", true)
	# More ice and a faster hit both give a bigger burst. 51.6 t is the block the effects were drawn for.
	var burst := pow(b.mass_kg / 51600.0, 1.0 / 3.0) * NTIceBlock.at_speed("powder", before)
	e.scale = Vector3(burst * (-1.0 if b.shape_seed % 2 else 1.0), burst, burst)
	e.position = Vector3(b.hit.x * 0.6, 0.0, b.position.z)
	e.set_meta("speed", momentum.speed_mps)
	e.set_meta("drag", b.style.drag)
	add_child(e)
	e.reset_physics_interpolation()
	_riding.append(e)


func _process(delta: float) -> void:
	# The freeze counts real time, because game time stands still during it.
	var real := delta / maxf(Engine.time_scale, 0.001)
	_freeze = maxf(_freeze - real, 0.0)
	Engine.time_scale = 0.02 if _freeze > 0.0 else slow
	_since_hit += delta
	if _speed_log:
		# Godot smooths delta, which hides a single slow frame, so this reads the clock.
		var tick := Time.get_ticks_usec()
		_speed_log.store_line("%s,%.3f,%.3f" % [style_id, minf(_since_hit, 99.0), (tick - _last_tick) / 1000.0])
		_last_tick = tick
	_shake *= exp(-delta * 5.0)
	_place_camera()
	var lost := _last_loss.x - _last_loss.y
	_hud.text = "Speed %.1f km/h" % (momentum.speed_mps * 3.6)
	if _last_loss.x > 0.0: _hud.text += "\nLast hit: %.1f to %.1f km/h, %.1f%% of the momentum" % [_last_loss.x * 3.6, _last_loss.y * 3.6, 100.0 * lost / _last_loss.x]
	else: _hud.text += "\nNo hit yet"
	var next: Array = _blocks.filter(func(b: NTIceBlock) -> bool: return not b.is_smashed())
	var b: NTIceBlock = next[0] if next else _blocks[-1]
	_hud.text += "\n%s, %.0f t%s" % [NTIceBlock.rules().shapes[b.kind], b.mass_kg / 1000.0, ", %d pieces" % b.pieces.size() if b.is_smashed() else ""]


func _place_camera() -> void:
	var z := _train.get_global_transform_interpolated().origin.z
	var nose := z + NOSE_Z
	var wobble := Vector3(sin(_clock * 71.0), sin(_clock * 93.0 + 1.0), 0.0) * _shake * 0.35
	_hero.visible = camera_id == "game"
	match camera_id:
		"side":
			_camera.fov = 34.0
			_look_at = Vector3(0.0, 2.2, nose + 2.0)
			_camera.look_at_from_position(Vector3(19.0, 10.5, nose - 24.0), _look_at)
		"game":
			# The camera chosen for the game: 25 m from the hero and 50 degrees down. It looks forward along the train,
			# because from in front the hit falls off the bottom of the picture.
			_camera.fov = 36.0
			_look_at = Vector3(0.0, DECK_Y + 0.9, z - 5.0)
			var turn := deg_to_rad(-55.0)
			_camera.look_at_from_position(_look_at + Vector3(cos(turn) * cos(0.873), sin(0.873), -sin(turn) * cos(0.873)) * 25.0, _look_at)
		"low":
			_camera.fov = 42.0
			_look_at = Vector3(0.0, 2.6, clampf(nose, -20.0, 14.0))
			_camera.look_at_from_position(Vector3(13.5, 2.2, -19.0), _look_at)
	_camera.position += _camera.basis * wobble


func _unhandled_input(event: InputEvent) -> void:
	if not (event is InputEventKey and event.pressed and not event.echo): return
	var key: int = event.physical_keycode
	if key >= KEY_1 and key < KEY_1 + styles.size(): choose(styles.keys()[key - KEY_1])
	elif key == KEY_SPACE: new_ice()
	elif key == KEY_R: restart()
	elif key == KEY_X:
		var all: Array = ["random"] + NTIceBlock.rules().shapes.keys()
		shape_id = all[(all.find(shape_id) + 1) % all.size()]
		new_ice()
	elif key == KEY_C:
		camera_id = CAMERAS[(CAMERAS.find(camera_id) + 1) % CAMERAS.size()]
		_update_panel()
	elif key == KEY_S:
		slow = 0.2 if slow == 1.0 else 1.0
		_update_panel()
	elif key == KEY_H: $Panel.visible = not $Panel.visible


func choose(id: String) -> void:
	style_id = id
	restart()


func _build_train() -> void:
	var paint := preload("res://train_look/nt_look.gd").new()
	paint.emission_energy = 1.6
	paint.glass_glow = 2.6
	paint.contrast = 1.12
	paint.weather = 0.9
	paint.glint = 0.45
	paint.shine = 1.25
	paint.shine_color = Color(1.0, 0.86, 0.66)
	paint.aura_strength = 0.8
	var model: Node3D = (load(TRAIN + "night_train.tscn") as PackedScene).instantiate()
	paint.add_child(model)
	_train.add_child(paint)
	add_child(_train)
	for n in model.find_children("Train_Wheelset*", "Node3D", true, false):
		if n.get_parent().name.begins_with("Car"): _wheels.append([n])
	# The model's own collision parts stand still, so they would pass through ice without pushing it.
	# One moving body with the same shapes tells the physics engine how fast the train is going.
	_hull.sync_to_physics = false
	_hull.collision_layer = NTIceBlock.LAYER_WORLD
	_hull.collision_mask = 0
	add_child(_hull)
	for body: CollisionObject3D in model.find_children("*", "StaticBody3D", true, false):
		body.collision_layer = 0
		for c: CollisionShape3D in body.find_children("*", "CollisionShape3D", true, false):
			var copy := CollisionShape3D.new()
			copy.shape = c.shape
			copy.transform = _train.global_transform.affine_inverse() * c.global_transform
			_hull.add_child(copy)
	var lamp := SpotLight3D.new()
	lamp.position = Vector3(0.0, 4.0, NOSE_Z + 1.0)
	lamp.rotation.x = -0.12
	lamp.spot_range = 46.0
	lamp.spot_angle = 26.0
	lamp.light_color = Color("ffd9a0")
	lamp.light_energy = 5.0
	_train.add_child(lamp)
	var body := CapsuleMesh.new()
	body.height = 1.8
	body.radius = 0.4
	var red := StandardMaterial3D.new()
	red.albedo_color = Color(0.85, 0.2, 0.16)
	_hero.mesh = body
	_hero.material_override = red
	_hero.position = Vector3(3.2, DECK_Y + 0.9, -5.0)
	_train.add_child(_hero)


func _add_markers() -> void:
	var pink := StandardMaterial3D.new()
	pink.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	pink.disable_fog = true
	pink.albedo_color = Color(1, 0, 1)
	_hero.material_override = pink
	for at: Vector2 in [Vector2(-3.2, -5), Vector2(3.2, 0), Vector2(-3.2, 0), Vector2(3.2, 5), Vector2(-3.2, 5)]:
		var m := _hero.duplicate() as MeshInstance3D
		m.position = Vector3(at.x, DECK_Y + 0.9, at.y)
		_train.add_child(m)


func _build_world() -> void:
	var sun := DirectionalLight3D.new()
	sun.light_color = Color("ffe9d2")
	sun.light_energy = 1.0
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 150.0
	sun.shadow_bias = 0.06
	sun.shadow_normal_bias = 1.2
	sun.shadow_blur = 0.6
	sun.basis = Basis.looking_at(Vector3(-0.62, -0.62, 0.48))
	add_child(sun)
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color("9db4d2")
	e.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color("8f9fc4")
	e.ambient_light_energy = 0.62
	e.ssao_enabled = true
	e.ssao_radius = 1.6
	e.ssao_intensity = 2.0
	e.glow_enabled = true
	e.glow_hdr_threshold = 1.0
	e.glow_intensity = 0.6
	e.glow_blend_mode = Environment.GLOW_BLEND_MODE_SCREEN
	e.fog_enabled = true
	e.fog_mode = Environment.FOG_MODE_DEPTH
	e.fog_light_color = Color("9db4d2")
	e.fog_depth_begin = 60.0
	e.fog_depth_end = 220.0
	e.fog_density = 0.9
	var we := WorldEnvironment.new()
	we.environment = e
	add_child(we)

	var ground := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(700, 900)
	ground.mesh = plane
	ground.position.y = GROUND_Y
	var snow := ShaderMaterial.new()
	snow.shader = load(SHADERS + "nt_ground.gdshader")
	for p: Array in [["base", "b9c8de"], ["light_stroke", "d3deee"], ["dark_stroke", "93a6c6"], ["speck", "7e90b0"]]: snow.set_shader_parameter(p[0], Color(p[1] as String))
	ground.material_override = snow
	ground.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(ground)
	var floor_body := StaticBody3D.new()
	floor_body.position.y = GROUND_Y
	var flat := CollisionShape3D.new()
	flat.shape = WorldBoundaryShape3D.new()
	floor_body.add_child(flat)
	add_child(floor_body)

	var track := preload("res://train_look/nt_look.gd").new()
	track.tint = Color(0.84, 0.86, 0.94)
	for i in range(-16, 13):
		var t: Node3D = (load(TRAIN + "SM_Track_Straight.glb") as PackedScene).instantiate()
		t.position.z = i * 16.8
		track.add_child(t)
	add_child(track)
	_scatter()


## Snowy rocks and bare trees beside the line. Nothing stands within 12 m of the middle, so thrown ice stays in view.
func _scatter() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 4
	var cap := ShaderMaterial.new()
	cap.shader = load("res://smash_test/shaders/nt_snowcap.gdshader")
	var kinds := [["Tree_Dead", 34, 17.0, 90.0, 0.8, 1.35], ["Rock_Boulder_B", 26, 13.0, 70.0, 0.6, 1.5], ["Rock_Cluster", 26, 13.0, 60.0, 0.7, 1.4]]
	for k: Array in kinds:
		var scene: PackedScene = load(MODELS + k[0] + ".tscn")
		for i in k[1]:
			var side := -1.0 if rng.randf() < 0.62 else 1.0
			var n: Node3D = scene.instantiate()
			var away: float = k[2] + (k[3] - k[2]) * pow(rng.randf(), 1.6)
			# The cameras look from the right, so tall things there stay further out.
			if side > 0.0: away += 22.0 if k[0] == "Tree_Dead" else 3.0
			n.position = Vector3(side * away, GROUND_Y - 0.05, rng.randf_range(-230, 70))
			n.rotation.y = rng.randf() * TAU
			n.scale = Vector3.ONE * rng.randf_range(k[4], k[5])
			add_child(n)
			for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false): m.material_overlay = cap


func _add_ink() -> void:
	var q := MeshInstance3D.new()
	var m := QuadMesh.new()
	m.size = Vector2(2, 2)
	q.mesh = m
	var ink := ShaderMaterial.new()
	ink.shader = load(SHADERS + "nt_ink.gdshader")
	ink.render_priority = -100
	ink.set_shader_parameter("outline_px", 1.6)
	ink.set_shader_parameter("crease_px", 0.0)
	ink.set_shader_parameter("ink_color", Color(0.06, 0.07, 0.13))
	q.material_override = ink
	q.extra_cull_margin = 16384
	q.position.z = -1.0
	q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_camera.add_child(q)


func _build_panel() -> void:
	var layer := CanvasLayer.new()
	layer.name = "Panel"
	add_child(layer)
	var box := PanelContainer.new()
	box.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT, Control.PRESET_MODE_MINSIZE, 24)
	box.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	layer.add_child(box)
	var pad := MarginContainer.new()
	for side: String in ["left", "right", "top", "bottom"]: pad.add_theme_constant_override("margin_" + side, 16)
	box.add_child(pad)
	var list := VBoxContainer.new()
	list.custom_minimum_size.x = 430
	list.add_theme_constant_override("separation", 8)
	pad.add_child(list)
	_hud = Label.new()
	_hud.add_theme_font_size_override("font_size", 22)
	list.add_child(_hud)
	var i := 1
	for id: String in styles:
		var b := Button.new()
		b.text = "%d   %s" % [i, styles[id].name]
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.toggle_mode = true
		b.focus_mode = Control.FOCUS_NONE
		b.add_theme_font_size_override("font_size", 20)
		b.pressed.connect(choose.bind(id))
		list.add_child(b)
		_buttons[id] = b
		i += 1
	_about = Label.new()
	_about.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_about.add_theme_font_size_override("font_size", 18)
	list.add_child(_about)
	_slider(list, "Train speed", 6, 32, 1, momentum.cruise_mps, func(v: float) -> String: return "%d km/h" % roundi(v * 3.6), func(v: float) -> void: momentum.cruise_mps = v)
	_slider(list, "Ice size", 0.5, 1.5, 0.1, block_size, func(v: float) -> String: return "%.1f x" % v, func(v: float) -> void: block_size = v)
	_slider(list, "Train weight", 200, 3000, 100, momentum.mass_kg / 1000.0, func(v: float) -> String: return "%d t" % v, func(v: float) -> void: momentum.mass_kg = v * 1000.0)
	_slider(list, "Blocks in a row", 1, 3, 1, block_count, func(v: float) -> String: return "%d" % v, func(v: float) -> void: block_count = int(v))
	var keys := Label.new()
	keys.text = "Space new ice    R same ice again    X ice shape\nS slow motion    C camera    H hide this"
	keys.add_theme_font_size_override("font_size", 16)
	list.add_child(keys)
	var next := CheckBox.new()
	next.text = "Go to the next effect after each run"
	next.focus_mode = Control.FOCUS_NONE
	next.toggled.connect(func(on: bool) -> void: auto_next = on)
	list.add_child(next)


## Changes apply when the slider is let go, because they start a new run.
func _slider(list: Control, title: String, low: float, high: float, step: float, value: float, show_value: Callable, apply: Callable) -> void:
	var label := Label.new()
	label.text = "%s: %s" % [title, show_value.call(value)]
	label.add_theme_font_size_override("font_size", 17)
	list.add_child(label)
	var s := HSlider.new()
	s.min_value = low
	s.max_value = high
	s.step = step
	s.value = value
	s.focus_mode = Control.FOCUS_NONE
	s.value_changed.connect(func(v: float) -> void:
		label.text = "%s: %s" % [title, show_value.call(v)]
		apply.call(v))
	s.drag_ended.connect(func(_changed: bool) -> void: restart())
	list.add_child(s)


func _update_panel() -> void:
	for id: String in _buttons: _buttons[id].button_pressed = id == style_id
	_about.text = "%s\nIce shape: %s\nCamera: %s%s" % [styles[style_id].about, "random" if shape_id == "random" else NTIceBlock.rules().shapes[shape_id].to_lower(), CAMERA_NAMES[camera_id], "" if slow == 1.0 else ", slow motion"]
