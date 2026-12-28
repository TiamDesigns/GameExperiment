class_name NTWholeTrip
extends Node3D
## One trip with everything in it: lay track over hills, burn coal, break ice, keep ahead of the black fog, fight monsters on the train and stop in the town.
##
## The features keep their own rules. This level only connects them.

const MAP_DISTANCE := 60.0
## The land is built this far around the camera, in meters.
const LAND_REACH := 130.0
## The battle is on this car, between its front end and its station, facing the engine.
const BATTLE_CAR := 2
const BATTLE_PLACE := Vector3(4.0, 0.015, 0.0)
const FIRST_COAL := 6
## Groups of enemies in the battle's rules that use the monster models.
const ENCOUNTERS := 6
const HERO_FOLDER := "res://testing_area/heroes/"
const PAINTER: GDScript = preload("res://train_look/nt_look.gd")
## Meters between two places with coal beside the track.
const FUEL_APART := 95.0
## A lost battle lets the fog come this much closer, on top of what every battle costs.
const LOST_BATTLE_FOG := 60.0
## Seconds the doors and bridges take to open.
const DOOR_SECONDS := 2.4

signal battle_started(battle: NTBattle)

@export var settings: NTTrackLayingSettings
@export var first_seed := 12

var run: NTTripRun
var coal: NTCoalEngine
var ice := NTTripIce.new()
var battle: NTBattle
var town := NTTripTown.new()

var _fast := false
var _shift := 0.0
var _shake := 0.0
var _was_riding := false
var _doors := 0.0
var _styles: Array[NTMapStyle] = [preload("res://track_laying/map/night_enamel.tres"), preload("res://track_laying/map/survey_paper.tres")]
var _table := NTMapTable.new()
var _panel := NTCoalPanel.new()
var _sources: Array[Node3D] = []
var _next_source := 0.0
var _hero_looks: NTTestHeroLooks
var _hero_files: PackedStringArray = []
var _hero_index := 0
var _monsters: Dictionary[String, PackedScene] = {}
var _battle_rules: Dictionary = {}
var _palettes: Array = []
var _palette := -1
var _first_look: Dictionary = {}
var _note_seconds := 0.0

@onready var map: NTMapScreen = $Screens/Map
@onready var hud: NTWholeTripHud = $Screens/Hud
@onready var train: NTTrain = $Train
@onready var hero: NTHero = $Hero
@onready var camera: NTHeroCamera = $HeroCamera
@onready var scenery: NTTripScenery = $Scenery
@onready var _screens: CanvasLayer = $Screens
@onready var _prompt: Label = $Screens/Prompt
@onready var _note: Label = $Screens/Note
@onready var _track: NTTrack = $Track
## The rails go on behind the station, so the line doesn't end at the engine.
@onready var _track_beyond: NTTrack = $TrackBeyond


func _ready() -> void:
	NTTrackText.load_words()
	NTCoalText.load_words()
	for language: String in ["en", "zh"]:
		TranslationServer.add_translation(load("res://levels/trip/text/trip_text.%s.translation" % language) as Translation)
	for label: Label in [_prompt, _note]:
		label.add_theme_font_override("font", NTTrackText.BOLD)

	var kit := NTTripKit.new()
	add_child(kit)
	add_child(town)
	_remember_look()
	scenery.kit = kit
	scenery.town = town
	town.meet_land(NTTripScenery.NIGHT[NTRegionMap.Ground.FLATS])
	scenery.add_monsters = _add_monsters
	_load_monsters()

	# A copy, so the other levels keep a train that stands still.
	train.settings = train.settings.duplicate()
	train.settings.speed = settings.train_speed
	coal = NTCoalEngine.new()
	coal.train = train
	coal.settings = preload("res://coal/coal_settings.tres")
	add_child(coal)
	_add_headlamp()
	ice.train = train
	ice.track = _track
	ice.drive = coal.drive
	ice.broken.connect(func(_speed_lost: float) -> void: _shake = 1.0)
	add_child(ice)

	_panel.engine = coal
	_panel.hero = hero
	_panel.scale = Vector2.ONE * 0.8
	_screens.add_child(_panel)
	_panel.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT, Control.PRESET_MODE_MINSIZE, 18)
	_panel.pivot_offset = Vector2(_panel.size.x, 0.0)

	_table.opened.connect(open_map)
	map.closed.connect(_on_map_closed)
	hud.continued.connect(_on_continued)
	hud.style = _styles[0]
	map.use_style(_styles[0])
	_dress_hero()
	start_trip(first_seed)


func start_trip(map_seed: int) -> void:
	_end_battle()
	run = _make_run(map_seed)
	run.plan.extended.connect(_on_track_extended)
	run.plan.shortened.connect(_on_track_shortened)
	town.position = Vector3(run.region.town.x, 0.0, run.region.town.y)
	town.set_bridges_open(0.0)
	_doors = 0.0
	train.set_doors_open(0.0)
	_track.use_curve(run.plan.curve)
	var stop := run.get_stop()
	_track_beyond.set_track_points(PackedVector3Array([Vector3(stop.x, 0.0, stop.y), Vector3(NTRegionMap.SIZE.x - 10.0, 0.0, stop.y)]), false)
	train.move_to_start()
	coal.drive.stop_moving()
	coal.drive.coal = 0.0
	for piece in FIRST_COAL:
		coal.drive.add_coal()
	coal.drive.brake_on = true
	_was_riding = false
	_table.put_on(train)
	scenery.start_trip(run)
	ice.start_trip(run)
	map.start_trip(run, train)
	hud.run = run
	for source in _sources:
		source.queue_free()
	_sources.clear()
	_next_source = train.front_distance + 20.0
	_add_sources()
	hero.global_position = _table.to_global(Vector3(-0.4, 0.05, -1.4))
	hero.velocity = Vector3.ZERO
	hero.reset_physics_interpolation()
	camera.jump_to_targets()
	scenery.show_around(hero.global_position, LAND_REACH, true)


## Another level can put its own rules here.
func _make_run(map_seed: int) -> NTTripRun:
	return NTTripRun.new(settings, map_seed, train.get_train_length())


func open_map() -> void:
	if map.visible or battle != null or run.state == NTTrackRun.State.ARRIVED or run.state == NTTrackRun.State.LOST:
		return
	map.open()
	hud.map_is_open = true
	hero.controls_enabled = false
	camera.wanted_distance = MAP_DISTANCE
	_set_time()


## Puts a hero model on the player's hero. Without the hero files, the block figure stays.
func wear_hero(index: int) -> void:
	if _hero_files.is_empty():
		return
	_hero_index = posmod(index, _hero_files.size())
	var model := (load(HERO_FOLDER + _hero_files[_hero_index]) as PackedScene).instantiate() as Node3D
	for body: Node in model.find_children("*", "CollisionObject3D", true, false):
		body.free()
	var painter := PAINTER.new() as Node3D
	painter.set("aura_strength", 0.0)
	painter.add_child(model)
	_hero_looks.wear(painter)


## Colors the land, light and sky for one of TiamDesigns's zones. -1 is the look the town was made with.
func use_palette(index: int) -> void:
	_palette = index
	if index < 0:
		_apply_light(_first_look)
		scenery.paint_land(NTTripScenery.NIGHT.duplicate())
		_say(NTTrackText.say("Trip.Zone.Town"))
		return
	var zone: Dictionary = _palettes[index]
	var light: Dictionary = zone.light
	_apply_light({
		"sun": Color(light.sun as String), "sun_energy": _first_look.sun_energy * light.sun_energy / 0.86,
		"ambient": Color(light.ambient as String), "ambient_energy": _first_look.ambient_energy * light.ambient_energy / 0.8,
		"zenith": Color(light.zenith as String), "horizon": Color(light.horizon as String), "cloud": Color(light.cloud as String), "fog": Color(light.fog as String)})
	# The palettes are the paint before the night light falls on it. The town's own ground is about this much darker.
	var paint := func(key: String, dark: float) -> Color: return Color(zone.colors[key] as String).darkened(dark)
	scenery.paint_land([paint.call("ground", 0.40), paint.call("path", 0.30), paint.call("rock", 0.35), paint.call("rock", 0.55),
		paint.call("tree", 0.60), paint.call("shrub", 0.42), paint.call("ground_dark", 0.38)])
	_say(NTTrackText.say("Trip.Zone.Name", {"name": zone.name}))


func start_battle() -> void:
	if battle != null or run.state != NTTrackRun.State.MEETING or not run.meeting.is_battle():
		return
	if map.visible:
		map.close()
	_fast = false
	_set_time()
	battle = NTBattle.new()
	battle.in_trip = true
	battle.encounter = _get_encounter(run.meeting)
	# A battle looks along -Z, and here the engine is at +X.
	battle.transform = Transform3D(NTModel.GLB_TO_GAME, Vector3.UP * train.settings.platform_height + BATTLE_PLACE)
	battle.left.connect(_on_battle_left)
	hero.controls_enabled = false
	hero.visible = false
	_screens.visible = false
	# The battle copies the ink lines of the camera that is on now.
	train.get_car(BATTLE_CAR).add_child(battle)
	battle_started.emit(battle)


func _on_battle_left(won: bool) -> void:
	if not won:
		run.fog_x += LOST_BATTLE_FOG
		_say(NTTrackText.say("Trip.Lost.Battle"))
	_end_battle()
	run.leave_site()


func _end_battle() -> void:
	if battle == null:
		return
	battle.queue_free()
	battle = null
	camera.make_current()
	hero.visible = true
	hero.controls_enabled = true
	_screens.visible = true


func _on_continued() -> void:
	if not run.meeting.is_battle():
		run.leave_site()
	elif absf(train.get_speed()) < 0.05:
		start_battle()


func _on_map_closed() -> void:
	hud.map_is_open = false
	hero.controls_enabled = battle == null
	camera.wanted_distance = camera.settings.distance
	_set_time()


func _on_track_extended(_length: float) -> void:
	_track.refresh()
	ice.add_ice()
	_add_sources()


func _on_track_shortened(length: float) -> void:
	_track.refresh()
	ice.remove_ice_beyond(length)
	for source: Node3D in _sources.duplicate():
		if source.get_meta("distance") > length:
			_next_source = minf(_next_source, source.get_meta("distance"))
			source.queue_free()
			_sources.erase(source)


func _set_time() -> void:
	Engine.time_scale = settings.map_time_scale if map.visible else (3.0 if _fast else 1.0)
	hud.fast = _fast


func _exit_tree() -> void:
	Engine.time_scale = 1.0


func _physics_process(delta: float) -> void:
	run.advance(delta, train.front_distance)
	_drive_train()
	if map.visible and (run.state == NTTrackRun.State.ARRIVED or run.state == NTTrackRun.State.LOST):
		map.close()
	if run.state == NTTrackRun.State.ARRIVED and _doors < 1.0:
		_doors = minf(_doors + delta / DOOR_SECONDS, 1.0)
		var share := smoothstep(0.0, 1.0, _doors)
		train.set_doors_open(share, NTTripTown.PLATFORM_CAR, "L")
		town.set_bridges_open(share)
	# A hero who fell into a canyon or was left far behind is put back on the train.
	if hero.global_position.y < -40.0 or hero.global_position.distance_to(train.get_car(BATTLE_CAR).global_position) > 190.0:
		hero.return_to_train()


## The trip says when the train has to stand still, and how fast the ground allows it to go.
func _drive_train() -> void:
	if run.state == NTTrackRun.State.RIDING:
		if not _was_riding:
			coal.drive.brake_on = false
		coal.drive.speed = run.get_top_speed()
	else:
		coal.drive.brake_on = true
	_was_riding = run.state == NTTrackRun.State.RIDING


func _process(delta: float) -> void:
	var real := delta / maxf(Engine.time_scale, 0.05)
	# The map covers the right side, so the camera slides over to keep the train on the left.
	var wide := 2.0 * camera.wanted_distance * tan(deg_to_rad(camera.fov) * 0.5)
	_shift = lerpf(_shift, wide * 0.38 if map.visible else 0.0, minf(1.0, 6.0 * real))
	_shake *= exp(-delta * 5.0)
	camera.h_offset = _shift + sin(Time.get_ticks_msec() * 0.071) * _shake * 0.3
	camera.v_offset = sin(Time.get_ticks_msec() * 0.093) * _shake * 0.3
	var eye := get_viewport().get_camera_3d()
	var center := train.get_car(BATTLE_CAR).global_position if battle != null else camera.global_position - camera.global_basis.z * 30.0
	scenery.show_around(center, LAND_REACH)
	town.show_from(eye.global_position)
	town.clear_view(eye.global_position, hero.global_position)
	for source in _sources:
		source.visible = scenery.has_land(Vector2(source.global_position.x, source.global_position.z))
	_panel.visible = not map.visible
	_note_seconds -= real
	_note.visible = _note_seconds > 0.0
	_show_prompt()


func _show_prompt() -> void:
	var is_free := not map.visible and battle == null and run.state != NTTrackRun.State.MEETING and run.state != NTTrackRun.State.LOST
	var action := hero.get_action_text() if is_free else ""
	_prompt.visible = action != ""
	if _prompt.visible:
		_prompt.text = "E: " + tr(action)
		_prompt.reset_size()
		var head := hero.get_global_transform_interpolated().origin + Vector3.UP * 2.4
		_prompt.position = camera.unproject_position(head) - Vector2(_prompt.size.x * 0.5, _prompt.size.y)


func _say(words: String) -> void:
	_note.text = words
	_note_seconds = 3.5


func _unhandled_key_input(event: InputEvent) -> void:
	if not event.is_pressed() or event.is_echo() or battle != null:
		return
	var key := (event as InputEventKey).physical_keycode
	match key:
		KEY_TAB:
			map.use_way(map.way_index + 1)
			open_map()
		KEY_H:
			wear_hero(_hero_index + 1)
		KEY_P:
			use_palette(_palette + 1 if _palette + 1 < _palettes.size() else -1)
		KEY_L:
			NTTrackText.swap_language()
		KEY_T:
			_fast = not _fast
			_set_time()
		KEY_N, KEY_B:
			if map.visible:
				map.close()
			start_trip(run.region.map_seed + (1 if key == KEY_N else 0))


## Coal waits on both sides of the track, and an oil plant at every fourth place.
func _add_sources() -> void:
	while _next_source < run.plan.get_length() - 5.0:
		var index := _sources.size()
		var side := 11.5 if index % 2 == 0 else -11.5
		var at := _track.get_point_at(_next_source)
		var flat := Vector2(at.x, at.z)
		var ground := run.region.get_ground(flat)
		# Nothing stands in a canyon or in the station.
		if ground != NTRegionMap.Ground.CANYON and ground != NTRegionMap.Ground.WATER and NTTripTown.get_distance(flat - run.region.town) > 20.0:
			var along := NTTrack.basis_along((_track.get_point_at(_next_source + 0.5) - _track.get_point_at(_next_source - 0.5)) * Vector3(1.0, 0.0, 1.0))
			var kind := "oil_plant" if index % 4 == 3 else ("mining_cart" if index % 4 == 0 else "coal_box")
			var source := NTFuelSource.new()
			source.settings = load("res://coal/sources/%s.tres" % kind) as NTFuelSourceSettings
			source.transform = Transform3D(along, at + along.z * side + Vector3.DOWN * NTTrain.RAIL_ABOVE_GROUND)
			source.set_meta("distance", _next_source)
			add_child(source)
			_sources.append(source)
		_next_source += FUEL_APART


func _add_headlamp() -> void:
	var lamp := SpotLight3D.new()
	lamp.transform = Transform3D(NTModel.GLB_TO_GAME * Basis(Vector3.RIGHT, -0.12), Vector3(11.5, 6.2, -1.6))
	lamp.light_color = Color(1.0, 0.875, 0.65)
	lamp.light_energy = 9.0
	lamp.spot_range = 60.0
	lamp.spot_attenuation = 0.9
	lamp.spot_angle = 24.0
	train.get_car(0).add_child(lamp)


func _dress_hero() -> void:
	if DirAccess.dir_exists_absolute(HERO_FOLDER):
		for file in ResourceLoader.list_directory(HERO_FOLDER):
			if file.ends_with(".glb"):
				_hero_files.append(file)
	if _hero_files.is_empty():
		return
	var block_figure := hero.get_node("Looks")
	hero.remove_child(block_figure)
	block_figure.queue_free()
	_hero_looks = NTTestHeroLooks.new()
	_hero_looks.name = "Looks"
	_hero_looks.settings = NTTestSettings.new(_hero_files)
	hero.add_child(_hero_looks)
	wear_hero(maxi(0, _hero_files.find("Mage_TicketTalisman.glb")))


# --- Monsters ------------------------------------------------------------------


func _load_monsters() -> void:
	_battle_rules = (load("res://battle/data/BattleRules.json") as JSON).data
	for index in ENCOUNTERS:
		for monster: String in _battle_rules.encounters[index]:
			var figures: Array = _battle_rules.enemies[monster].figures
			if not figures.is_empty() and ResourceLoader.exists(figures[0] as String):
				_monsters[monster] = load(figures[0] as String)


## The same place always holds the same monsters, so what waits beside the track is what climbs onto the train.
func _get_encounter(site: NTRegionSite) -> int:
	var battles := run.region.sites.filter(func(other: NTRegionSite) -> bool: return other.is_battle())
	return (battles.find(site) + run.region.map_seed) % ENCOUNTERS


func _add_monsters(place: Node3D, site: NTRegionSite, at: Vector2) -> void:
	if site.visited:
		return
	var names: Array = _battle_rules.encounters[_get_encounter(site)]
	for index in names.size():
		if not _monsters.has(names[index]):
			continue
		var offset := Vector2((index - (names.size() - 1) * 0.5) * 3.6, index % 2 * 1.5)
		var painter := PAINTER.new() as Node3D
		painter.set("aura_strength", 0.0)
		painter.position = Vector3(offset.x, scenery._get_height(at + offset) - scenery._get_height(at), offset.y)
		# The models face +Z. They look toward the line the train comes along.
		var to_track := run.get_train_place() - at
		painter.rotation.y = atan2(to_track.x, to_track.y) + (index - 1) * 0.25
		var model := _monsters[names[index]].instantiate()
		painter.add_child(model)
		place.add_child(painter)
		for player: AnimationPlayer in model.find_children("*", "AnimationPlayer", true, false):
			for clip in player.get_animation_list():
				if clip.to_lower().ends_with("idle"):
					player.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
					player.play(clip)
					player.seek(index * 0.7, true)


# --- Zone colors ----------------------------------------------------------------


func _remember_look() -> void:
	_palettes = JSON.parse_string(FileAccess.get_file_as_string("res://levels/trip/zone_palettes.json"))
	_first_look = {"sun": town.sun.light_color, "sun_energy": town.sun.light_energy, "ambient": town.environment.ambient_light_color,
		"ambient_energy": town.environment.ambient_light_energy, "fog": town.environment.fog_light_color}
	for part: String in ["zenith", "horizon", "cloud"]:
		var color: Variant = town.sky.get_shader_parameter(part)
		_first_look[part] = color if color != null else RenderingServer.shader_get_parameter_default(town.sky.shader.get_rid(), part)


func _apply_light(look: Dictionary) -> void:
	town.sun.light_color = look.sun
	town.sun.light_energy = look.sun_energy
	town.environment.ambient_light_color = look.ambient
	town.environment.ambient_light_energy = look.ambient_energy
	town.environment.fog_light_color = look.fog
	for part: String in ["zenith", "horizon", "cloud"]:
		town.sky.set_shader_parameter(part, look[part])
