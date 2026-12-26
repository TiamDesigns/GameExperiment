extends Node3D
## A level to compare the ways of laying track. Walk to the map table on car 1, lay track, and ride to the next town.

const MAP_DISTANCE := 60.0

@export var settings: NTTrackLayingSettings
@export var first_seed := 12

var run: NTTrackRun

var _fast := false
var _shift := 0.0
var _styles: Array[NTMapStyle] = [preload("res://track_laying/map/survey_paper.tres"), preload("res://track_laying/map/night_enamel.tres")]
var _table := NTMapTable.new()

@onready var map: NTMapScreen = $Screens/Map
@onready var _hud: NTTripHud = $Screens/Hud
@onready var _prompt: Label = $Screens/Prompt
@onready var _track: NTTrack = $Track
@onready var _train: NTTrain = $Train
@onready var _hero: NTHero = $Hero
@onready var _camera: NTHeroCamera = $HeroCamera
@onready var _scenery: NTRegionScenery = $Scenery


func _ready() -> void:
	NTTrackText.load_words()
	# The shared ground is made for a small test track.
	$Bare/Ground.queue_free()
	_prompt.add_theme_font_override("font", NTTrackText.BOLD)
	_table.opened.connect(open_map)
	map.closed.connect(_on_map_closed)
	_hud.continued.connect(func() -> void: run.leave_site())
	_hud.style = _styles[0]
	start_trip(first_seed)


func start_trip(map_seed: int) -> void:
	run = NTTrackRun.new(settings, map_seed, _train.get_train_length())
	run.plan.extended.connect(func(_length: float) -> void: _track.refresh())
	run.plan.shortened.connect(func(_length: float) -> void: _track.refresh())
	_track.use_curve(run.plan.curve)
	_train.drive = NTRegionDrive.new(run)
	_train.move_to_start()
	_table.put_on(_train)
	_scenery.start_trip(run)
	map.start_trip(run, _train)
	_hud.run = run
	_hero.global_position = _table.to_global(Vector3(-0.4, 0.05, -1.4))
	_hero.velocity = Vector3.ZERO
	_hero.reset_physics_interpolation()
	_camera.jump_to_targets()
	_scenery.show_around(_hero.global_position, 60.0, true)


func open_map() -> void:
	if map.visible or run.state == NTTrackRun.State.ARRIVED or run.state == NTTrackRun.State.LOST:
		return
	map.open()
	_hud.map_is_open = true
	_hero.controls_enabled = false
	_camera.wanted_distance = MAP_DISTANCE
	_set_time()


func _on_map_closed() -> void:
	_hud.map_is_open = false
	_hero.controls_enabled = true
	_camera.wanted_distance = _camera.settings.distance
	_set_time()


func _set_time() -> void:
	Engine.time_scale = settings.map_time_scale if map.visible else (3.0 if _fast else 1.0)
	_hud.fast = _fast


func _exit_tree() -> void:
	Engine.time_scale = 1.0


func _physics_process(delta: float) -> void:
	run.advance(delta, _train.front_distance)
	if map.visible and (run.state == NTTrackRun.State.ARRIVED or run.state == NTTrackRun.State.LOST):
		map.close()
	# Nobody can fall into a canyon here: a hero who jumps off below the ground is put back on the train.
	if _hero.global_position.y < -20.0:
		_hero.return_to_train()


func _process(delta: float) -> void:
	# The map covers the right side, so the camera slides over to keep the train on the left.
	var wide := 2.0 * _camera.wanted_distance * tan(deg_to_rad(_camera.fov) * 0.5)
	_shift = lerpf(_shift, wide * 0.38 if map.visible else 0.0, minf(1.0, 6.0 * delta / maxf(Engine.time_scale, 0.05)))
	_camera.h_offset = _shift
	_scenery.show_around(_camera.global_position - _camera.global_basis.z * 30.0, 75.0 if map.visible else 55.0)
	var action := _hero.get_action_text() if not map.visible and (run.state == NTTrackRun.State.WAITING or run.state == NTTrackRun.State.RIDING) else ""
	_prompt.visible = action != ""
	if _prompt.visible:
		_prompt.text = "E: " + tr(action)
		_prompt.reset_size()
		var head := _hero.get_global_transform_interpolated().origin + Vector3.UP * 2.4
		_prompt.position = _camera.unproject_position(head) - Vector2(_prompt.size.x * 0.5, _prompt.size.y)


func _unhandled_key_input(event: InputEvent) -> void:
	if not event.is_pressed() or event.is_echo():
		return
	match (event as InputEventKey).physical_keycode:
		KEY_TAB:
			map.use_way(map.way_index + 1)
			open_map()
		KEY_M:
			_styles.reverse()
			map.use_style(_styles[0])
			_hud.style = _styles[0]
		KEY_L:
			NTTrackText.swap_language()
		KEY_T:
			_fast = not _fast
			_set_time()
		KEY_N, KEY_B:
			if map.visible:
				map.close()
			start_trip(run.region.map_seed + (1 if (event as InputEventKey).physical_keycode == KEY_N else 0))
