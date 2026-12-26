class_name NTTestingArea
extends Node3D
## The asset testing area: walk around as any hero, or fly, and change camera, lens, light and movement live.
##
## Open testing_area.tscn and press F6. Keys are listed on the screen.

const HERO_FOLDER := "res://testing_area/heroes"
## Stands in while the hero folder is empty, because the painted heroes are not in the repo.
const BLOCK_FIGURE := "Block_Figure"
const PLACES: Array[Dictionary] = [
	{"name": "Square", "at": Vector3(0, 0.5, -3.5)},
	{"name": "Behind house", "at": Vector3(-20, 0.5, -20.5)},
	{"name": "Behind wall", "at": Vector3(30, 0.5, 3.6)},
	{"name": "Under roof", "at": Vector3(-19, 5.0, 2.4)},
	{"name": "Wood", "at": Vector3(30.5, 0.5, -21.5)},
	{"name": "Train", "at": Vector3(-21.2, 5.5, 14)},
	{"name": "Jump course", "at": Vector3(-8, 0.5, 24.5)},
	{"name": "Behind train", "at": Vector3(5, 0.5, 5.6)},
	{"name": "Moving train", "at": Vector3.ZERO},  # The place depends on where the train is.
]
## Tiam's ink lines at the 2 px of the style guide: 2.6 px around things and 1.3 px for corners inside them.
const OUTLINE_SHARE := 1.3
const CREASE_SHARE := 0.65
const SEE_THROUGH_LAYERS := 3  ## World and Train. Heroes never count as something in the way.
const HELP := "WASD or arrows run    Space jump    E ladder    F free camera    Right mouse turns    Wheel zooms\n1-9 places    [ ] hero    C compares    P picture    H hides the panel"
const HELP_FREE := "FREE CAMERA    WASD fly    E up    Q down    Shift fast    Right mouse looks    Wheel changes speed    F back to the hero"

var settings: NTTestSettings
var look := NTTestLook.new()
var hero: NTHero
var hero_settings: NTHeroSettings
var camera: NTTestCamera
var panel: NTTestPanel
var is_hidden := false  ## Something is between the camera and the hero.

var _others: Array[NTHero] = []
var _wander: Dictionary[NTHero, Vector3] = {}
var _hero_files := PackedStringArray()
var _see_open := 0.0
var _faded: Dictionary[Node3D, float] = {}
var _in_the_way: Dictionary[Node3D, bool] = {}
var _compare := ""
var _message_seconds := 0.0
var _turning := false

@onready var _town: Node3D = $TestTown/Town
@onready var _train: NTTrain = $ParkedTrain
@onready var _moving_train: NTTrain = $MovingTrain
@onready var _sun: DirectionalLight3D = $Sun
@onready var _environment: Environment = ($WorldEnvironment as WorldEnvironment).environment
@onready var _ground: ShaderMaterial = ($Ground/Mesh as MeshInstance3D).material_override
@onready var _lens: ShaderMaterial = ($Lens/Picture as ColorRect).material
@onready var _stats: Label = $Interface/Stats
@onready var _help: Label = $Interface/Help
@onready var _message: Label = $Interface/Message


func _ready() -> void:
	_hero_files = _find_heroes()
	var names := PackedStringArray()
	for file: String in _hero_files:
		names.append(_nice_name(file))
	settings = NTTestSettings.new(names)
	look.dress($TestTown, false)
	look.dress($Course, false)
	_train.drive.speed = 0.0
	look.open_train(_train)
	look.open_train(_moving_train)

	hero_settings = (load("res://heroes/hero_settings.tres") as NTHeroSettings).duplicate()
	hero = _add_hero()
	camera = NTTestCamera.new()
	camera.settings = settings
	camera.hero = hero
	add_child(camera)
	panel = NTTestPanel.new()
	$Interface.add_child(panel)
	panel.build(settings, PackedStringArray(PLACES.map(func(place: Dictionary) -> String: return place.name)))
	panel.go_to.connect(go_to)
	panel.message.connect(say)

	settings.changed.connect(_apply)
	for item: Dictionary in settings.items:
		_apply(item.id, settings.values[item.id])
	go_to(0)


func _process(delta: float) -> void:
	_help.text = HELP_FREE if camera.is_free else HELP
	_message_seconds -= delta / maxf(Engine.time_scale, 0.01)
	_message.visible = _message_seconds > 0.0
	_open_walls(delta)
	_show_stats()


func _physics_process(delta: float) -> void:
	hero.controls_enabled = not camera.is_free and not NTTestPanel.is_typing(get_viewport())
	for other: NTHero in _others:
		_walk_around(other, delta)
	if not hero.is_climbing():
		hero.train = _nearest_train(hero.global_position)
	_look_for_walls()


## The hero can climb and ride only the train it knows.
func _nearest_train(point: Vector3) -> NTTrain:
	var is_parked_near := absf(point.z - _train.track.global_position.z) < absf(point.z - _moving_train.get_car(0).global_position.z)
	return _train if is_parked_near and _train.visible else _moving_train


func _unhandled_input(event: InputEvent) -> void:
	var button := event as InputEventMouseButton
	if button != null:
		if button.pressed:
			get_viewport().gui_release_focus()
		if button.button_index == MOUSE_BUTTON_RIGHT:
			_turning = button.pressed
			Input.mouse_mode = Input.MOUSE_MODE_CAPTURED if button.pressed else Input.MOUSE_MODE_VISIBLE
		elif button.pressed and button.button_index == MOUSE_BUTTON_WHEEL_UP:
			camera.wheel(-1)
		elif button.pressed and button.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			camera.wheel(1)
	elif event is InputEventMouseMotion and _turning:
		camera.drag((event as InputEventMouseMotion).relative)
	elif event is InputEventKey and event.is_pressed() and not event.is_echo():
		_press((event as InputEventKey).physical_keycode)


## Letting go of the mouse over the panel must also stop turning.
func _input(event: InputEvent) -> void:
	var button := event as InputEventMouseButton
	if button != null and _turning and button.button_index == MOUSE_BUTTON_RIGHT and not button.pressed:
		_turning = false
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE


func go_to(place: int) -> void:
	var at: Vector3 = PLACES[place].at
	hero.train = _moving_train if place == PLACES.size() - 1 else _train
	if place == PLACES.size() - 1:
		hero.return_to_train()
		at = hero.global_position
	else:
		_put(hero, at)
	hero.facing = Vector3.BACK
	for i: int in _others.size():
		_put(_others[i], at + _ring(i))
	if camera.is_free:
		camera.set_free(false)
	camera.snap()


func _put(who: NTHero, at: Vector3) -> void:
	# Letting go first stops a climb, which would pull the hero back.
	if who.is_climbing():
		who.jump_or_let_go()
	who.global_position = at
	who.velocity = Vector3.ZERO
	who.reset_physics_interpolation()


## Places around the hero, seven to a ring.
func _ring(i: int) -> Vector3:
	@warning_ignore("integer_division")
	var ring := i / 7
	return Vector3(2.5 + 1.6 * ring, 0.3, 0).rotated(Vector3.UP, i * TAU / 7.0 + ring)


func say(text: String) -> void:
	_message.text = text
	_message_seconds = 3.0


func take_picture() -> void:
	var was_visible: bool = $Interface.visible
	$Interface.visible = false
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	var folder := OS.get_system_dir(OS.SYSTEM_DIR_PICTURES).path_join("Night Train")
	if DirAccess.make_dir_recursive_absolute(folder) != OK:
		folder = ProjectSettings.globalize_path("user://")
	var path := folder.path_join("testing-area-%s.png" % Time.get_datetime_string_from_system().replace(":", "-"))
	var result := get_viewport().get_texture().get_image().save_png(path)
	$Interface.visible = was_visible
	say("Picture saved: " + path if result == OK else "Couldn't save the picture")


## Swaps between the values on screen and the ones kept before.
func compare() -> void:
	if _compare == "":
		_compare = settings.to_text()
		say("Kept these values. Change something, then press C to switch between the two.")
		return
	var now := settings.to_text()
	settings.from_text(_compare)
	_compare = now
	say("Switched. Shift+C keeps the current values as the new comparison.")


func _press(key: Key) -> void:
	if key >= KEY_1 and key < KEY_1 + PLACES.size():
		go_to(key - KEY_1)
	match key:
		KEY_F:
			camera.set_free(not camera.is_free)
		KEY_H:
			panel.visible = not panel.visible
			_help.visible = panel.visible
			_stats.visible = panel.visible
		KEY_P:
			take_picture()
		KEY_C:
			if Input.is_physical_key_pressed(KEY_SHIFT):
				_compare = ""
			compare()
		KEY_BRACKETLEFT:
			settings.change("hero", posmod(int(settings.values.hero) - 1, _hero_files.size()))
		KEY_BRACKETRIGHT:
			settings.change("hero", posmod(int(settings.values.hero) + 1, _hero_files.size()))


## Passes one value on to whatever it controls. Values missing here are read directly each frame
## by the hero, the camera or _open_walls().
func _apply(id: String, value: Variant) -> void:
	match id:
		"see_mode":
			look.set_see_through(&"see_mode", int(value) if int(value) < 4 else 0)
			_see_open = 0.0
		"left_over", "hole_radius", "hole_softness", "cut_height", "cut_radius":
			look.set_see_through(StringName(id), value)
		"shape":
			look.set_on(look.hero_shape, &"strength", value)
		"shape_color":
			look.set_on(look.hero_shape, &"color", value)
		"shape_stripes":
			look.set_on(look.hero_shape, &"stripes", value)
		"aberration", "edge_blur":
			_lens.set_shader_parameter(id + "_px", value)
		"aberration_start", "bend", "vignette", "vignette_size", "grain", "sharpen", "warmth":
			_lens.set_shader_parameter(id, value)
		"gray":
			_lens.set_shader_parameter("gray", 1.0 if value else 0.0)
		"ink_hero":
			look.set_on(look.hero_ink, &"width_px", value)
		"ink_scenery":
			camera.ink.visible = value > 0.0
			camera.ink_material.set_shader_parameter(&"outline_px", float(value) * OUTLINE_SHARE)
			camera.ink_material.set_shader_parameter(&"crease_px", float(value) * CREASE_SHARE)
		"ink_color":
			look.set_on(look.hero_ink, &"ink", value)
			camera.ink_material.set_shader_parameter(&"ink_color", value)
		"smoothing":
			_smooth_edges(int(value))
		"render_scale":
			get_viewport().scaling_3d_scale = value
		"sun_height", "sun_turn":
			_sun.rotation = Vector3(deg_to_rad(-settings.number("sun_height")), deg_to_rad(settings.number("sun_turn")), 0)
		"sun_energy":
			_sun.light_energy = value
		"sun_color":
			_sun.light_color = value
		"shadows":
			_sun.shadow_enabled = value
		"shadow_blur":
			_sun.shadow_blur = value
		"band_amount", "shadow_color", "shadow_light":
			look.set_on(look.scenery_paint, StringName(id), value)
			look.set_on(look.hero_paint, StringName(id), value)
			_ground.set_shader_parameter(id, value)
		"band_softness":
			look.set_on(look.scenery_paint, &"band_softness", value)
			look.set_on(look.hero_paint, &"band_softness", value)
		"self_light":
			look.set_on(look.hero_paint, &"self_light", value)
		"scenery_saturation":
			look.set_on(look.scenery_paint, &"saturation", value)
			_ground.set_shader_parameter("saturation", value)
		"ambient":
			_environment.ambient_light_energy = value
		"ambient_color":
			_environment.ambient_light_color = value
		"sky_color":
			_environment.background_color = value
		"lamps":
			for lamp: Node in get_tree().get_nodes_in_group("test_lamps"):
				(lamp as OmniLight3D).light_energy = value
				(lamp as OmniLight3D).visible = value > 0.0
			look.set_on(look.scenery_paint, &"glow_strength", float(value) * 2.0)
		"corner_shade":
			_environment.ssao_enabled = value > 0.0
			_environment.ssao_intensity = value
		"bounce":
			_environment.sdfgi_enabled = value
		"fog", "fog_height":
			_environment.fog_enabled = settings.number("fog") > 0.0 or settings.number("fog_height") > 0.0
			_environment.fog_density = settings.number("fog")
			_environment.fog_height_density = settings.number("fog_height")
		"fog_top":
			_environment.fog_height = value
		"fog_color":
			_environment.fog_light_color = value
			_environment.volumetric_fog_albedo = (value as Color).lightened(0.5)
		"fog_volume":
			_environment.volumetric_fog_enabled = value > 0.0
			_environment.volumetric_fog_density = value
		"tone":
			_environment.tonemap_mode = value
			# At its normal value of 1, Soft would look exactly like None.
			_environment.tonemap_white = 1.0 if int(value) == 0 else 6.0
		"exposure":
			_environment.tonemap_exposure = value
		"glow":
			_environment.glow_enabled = value > 0.0
			_environment.glow_intensity = value
		"glow_from":
			_environment.glow_hdr_threshold = value
		"contrast":
			_environment.adjustment_contrast = value
		"saturation":
			_environment.adjustment_saturation = value
		"hero":
			_wear(hero, _load_hero(int(value)))
			_dress_others()
		"run_speed", "acceleration", "turn_speed", "jump_speed", "gravity", "air_control", "climb_speed":
			hero_settings.set(id, value)
		"train_speed":
			_moving_train.drive.speed = value
		"others":
			_count_others(int(value))
		"time_scale":
			Engine.time_scale = value
		"grid":
			_ground.set_shader_parameter("grid", 1.0 if value else 0.0)
		"show_town":
			_show_part(_town, value)
		"show_train":
			_show_part(_train, value)


func _smooth_edges(choice: int) -> void:
	var view := get_viewport()
	view.msaa_3d = [Viewport.MSAA_DISABLED, Viewport.MSAA_2X, Viewport.MSAA_4X, Viewport.MSAA_8X, Viewport.MSAA_DISABLED, Viewport.MSAA_DISABLED][choice]
	view.screen_space_aa = Viewport.SCREEN_SPACE_AA_FXAA if choice == 4 else Viewport.SCREEN_SPACE_AA_DISABLED
	view.use_taa = choice == 5


## Hidden things must also stop blocking the way.
func _show_part(part: Node3D, on: bool) -> void:
	part.visible = on
	part.process_mode = Node.PROCESS_MODE_INHERIT if on else Node.PROCESS_MODE_DISABLED


# --- Seeing the hero behind things ---

func _look_for_walls() -> void:
	_in_the_way.clear()
	camera.closest_wall = INF
	var space := get_world_3d().direct_space_state
	var feet := hero.global_position
	var hidden_points := 0
	for height: float in [0.3, 0.95, 1.6]:
		var point := feet + Vector3.UP * height
		# Toward the eye, also when the view is flat and every ray is parallel.
		var toward := camera.global_basis.z if camera.projection == Camera3D.PROJECTION_ORTHOGONAL else (camera.global_position - point).normalized()
		var reach := camera.distance() if not camera.is_free else camera.global_position.distance_to(point)
		var ray := PhysicsRayQueryParameters3D.create(point, point + toward * reach, SEE_THROUGH_LAYERS)
		var is_covered := false
		for i: int in 8:
			var hit := space.intersect_ray(ray)
			if hit.is_empty():
				break
			ray.exclude = ray.exclude + [hit.rid]
			# A car of a train is one thing. The rest has its collision below the model.
			var part := hit.collider as Node3D
			var model := part if part.get_parent() is NTTrain else part.get_parent() as Node3D
			if model == null or hit.collider == $Ground:
				continue
			is_covered = true
			_in_the_way[model] = true
			if height > 0.5:
				camera.closest_wall = minf(camera.closest_wall, point.distance_to(hit.position))
		hidden_points += int(is_covered)
	is_hidden = hidden_points >= 2


func _open_walls(delta: float) -> void:
	var step := 1.0 - exp(-settings.number("see_speed") * delta)
	var always: bool = settings.values.see_always
	_see_open = lerpf(_see_open, 1.0 if is_hidden or always else 0.0, step)
	if _see_open < 0.005:
		_see_open = 0.0
	elif _see_open > 0.995:
		_see_open = 1.0
	var feet := hero.get_global_transform_interpolated().origin
	look.set_see_through(&"see_open", _see_open)
	look.set_see_through(&"hero_feet", feet)
	look.set_see_through(&"hero_middle", feet + Vector3.UP * 0.95)
	if int(settings.values.see_mode) != 3:
		if not _faded.is_empty():
			for model: Node3D in _faded:
				_set_fade(model, 0.0)
			_faded.clear()
		return
	for model: Node3D in _in_the_way:
		if not _faded.has(model):
			_faded[model] = 0.0
	for model: Node3D in _faded.keys():
		var fade := lerpf(_faded[model], 1.0 if _in_the_way.has(model) else 0.0, step)
		if fade < 0.005:
			_faded.erase(model)
			fade = 0.0
		else:
			_faded[model] = fade if fade < 0.995 else 1.0
		_set_fade(model, fade)


func _set_fade(model: Node3D, fade: float) -> void:
	for node: Node in model.find_children("*", "MeshInstance3D", true, false):
		(node as MeshInstance3D).set_instance_shader_parameter(&"fade", fade)


# --- Heroes ---

func _find_heroes() -> PackedStringArray:
	var found := PackedStringArray()
	for file: String in ResourceLoader.list_directory(HERO_FOLDER):
		if file.get_extension() in ["glb", "gltf", "fbx"]:
			found.append(HERO_FOLDER.path_join(file))
	found.sort()
	if found.is_empty():
		found.append(BLOCK_FIGURE)
	return found


## "Mage_TicketTalisman.glb" becomes "Mage: Ticket Talisman".
func _nice_name(path: String) -> String:
	var parts := path.get_file().get_basename().split("_", true, 1)
	return parts[0] if parts.size() < 2 else "%s: %s" % [parts[0], parts[1].capitalize()]


func _load_hero(index: int) -> Node3D:
	if _hero_files[index] == BLOCK_FIGURE:
		return _make_block_figure()
	var model := (load(_hero_files[index]) as PackedScene).instantiate() as Node3D
	# The walking capsule does the bumping. The model's own surface would push it around.
	var body := model.get_node_or_null("Collision")
	if body != null:
		model.remove_child(body)
		body.free()
	look.dress(model, true)
	for id: String in ["shape", "shape_color", "shape_stripes", "ink_hero", "ink_color", "band_amount", "band_softness", "shadow_color", "shadow_light", "self_light"]:
		_apply(id, settings.values[id])
	return model


## The figure from the game's own hero, turned the way the hero models face.
func _make_block_figure() -> Node3D:
	var model := Node3D.new()
	var figure := NTBlockHeroLooks.new()
	figure.rotation_degrees.y = -90.0
	model.add_child(figure)
	return model


func _add_hero() -> NTHero:
	var made := (load("res://heroes/hero.tscn") as PackedScene).instantiate() as NTHero
	made.settings = hero_settings
	made.controls_enabled = false
	var block_figure := made.get_node("Looks")
	made.remove_child(block_figure)
	block_figure.free()
	var looks := NTTestHeroLooks.new()
	looks.name = "Looks"
	looks.settings = settings
	made.add_child(looks)
	add_child(made)
	return made


func _wear(who: NTHero, model: Node3D) -> void:
	(who.get_node("Looks") as NTTestHeroLooks).wear(model)


func _count_others(count: int) -> void:
	while _others.size() > count:
		var gone: NTHero = _others.pop_back()
		_wander.erase(gone)
		gone.queue_free()
	while _others.size() < count:
		var i := _others.size()
		var other := _add_hero()
		_others.append(other)
		_wear(other, _load_hero(_other_hero(i)))
		other.facing = Vector3.BACK.rotated(Vector3.UP, randf() * TAU)
		_put(other, hero.global_position + _ring(i))


## Walks for a while, stands for a while, and turns away from walls.
func _walk_around(other: NTHero, delta: float) -> void:
	if not settings.values.others_walk:
		return
	var direction: Vector3 = _wander.get(other, Vector3.ZERO)
	if randf() < delta * 0.4 or other.is_on_wall():
		direction = Vector3.ZERO if randf() < 0.35 else Vector3.BACK.rotated(Vector3.UP, randf() * TAU)
		_wander[other] = direction
	other.run_toward(direction * 0.4)


func _dress_others() -> void:
	for i: int in _others.size():
		_wear(_others[i], _load_hero(_other_hero(i)))


## Everyone except the hero being played, in turn.
func _other_hero(i: int) -> int:
	if _hero_files.size() < 2:
		return 0
	return (int(settings.values.hero) + 1 + i % (_hero_files.size() - 1)) % _hero_files.size()


# --- Text on screen ---

func _show_stats() -> void:
	var view_height := get_viewport().get_visible_rect().size.y
	var feet := hero.get_global_transform_interpolated().origin
	var head := feet + Vector3.UP * 1.8
	var tall := 0.0
	if not camera.is_position_behind(feet) and not camera.is_position_behind(head):
		tall = camera.unproject_position(feet).distance_to(camera.unproject_position(head)) * 1080.0 / view_height
	var wide := 0.0
	if camera.projection == Camera3D.PROJECTION_ORTHOGONAL:
		wide = camera.size
	else:
		wide = 2.0 * camera.global_position.distance_to(feet) * tan(deg_to_rad(camera.fov) / 2.0)
	var jump := hero_settings.jump_speed * hero_settings.jump_speed / (2.0 * hero_settings.gravity)
	_stats.text = "%d frames per second\nCamera %.1f m away, %.0f° down, %.0f° view\nA 1.8 m hero is %.0f px tall on a 1080p screen\nThe screen shows about %.0f m side to side\nA jump is %.1f m high\n%s" % [
		Engine.get_frames_per_second(), camera.global_position.distance_to(feet + Vector3.UP * settings.number("aim_height")),
		-rad_to_deg(camera.rotation.x), camera.fov, tall, wide, jump, "Something hides the hero" if is_hidden else "The hero is in view"]
