extends SceneTree
## Rides the whole trip like a player: lays track, feeds the fire, fights with real key presses and stops in the town.
##
## Test some lands and print what happened:
##   godot --headless --fixed-fps 60 -s levels/trip/tools/ride_whole_trip.gd -- test 12 13 14
## Take pictures of the big moments, into a folder:
##   godot --fixed-fps 30 -s levels/trip/tools/ride_whole_trip.gd -- pictures 12 <folder>
## Record a film. Add "fights=1" to play only the first fight and win the others at once:
##   godot --fixed-fps 60 --write-movie trip.avi -s levels/trip/tools/ride_whole_trip.gd -- film 12
## Coal: a bot can't carry coal while it also plays everything else, so the tool drops coal into the fire when it runs low.

const REPLIES: Array[Key] = [KEY_E, KEY_E, KEY_Q, KEY_NONE, KEY_E]

var level: NTWholeTrip
var folder := ""
var fails := 0
var fights_to_play := 99
var draws := false

var _bot: NTTrackBot
var _fights := 0
var _won := 0
var _hits := 0
var _ice := 0
var _least_speed_after_ice := INF
var _coal_added := 0
var _taken: Dictionary[String, bool] = {}
var _wait := 0.0
var _steepest := 0.0


func _init() -> void:
	_go.call_deferred()


func _go() -> void:
	var words := OS.get_cmdline_user_args()
	var mode := words[0] if words.size() > 0 else "test"
	draws = mode != "test"
	for word in words:
		if word.begins_with("fights="):
			fights_to_play = int(word.trim_prefix("fights="))
	if mode == "pictures":
		folder = words[2]
		DirAccess.make_dir_recursive_absolute(folder)
	for word in words:
		if word.is_valid_int():
			await _ride(int(word))
	print("fails: %d" % fails)
	quit(1 if fails > 0 else 0)


func _ride(map_seed: int) -> void:
	_fights = 0
	_won = 0
	_ice = 0
	_coal_added = 0
	_steepest = 0.0
	level = (load("res://levels/trip/whole_trip.tscn") as PackedScene).instantiate()
	level.first_seed = map_seed
	root.add_child(level)
	level.battle_started.connect(_on_battle)
	level.ice.broken.connect(func(_lost: float) -> void: _ice += 1)
	level.map.use_way(0)
	_bot = NTTrackBot.new(level.run, NTWayRoutes.new(level.run))
	await _pause(1.5)
	await _take("start")
	var run := level.run
	var seconds := 0.0
	var stood := 0.0
	var least_gap := INF
	while seconds < 1500.0 and run.state != NTTrackRun.State.ARRIVED and run.state != NTTrackRun.State.LOST:
		await physics_frame
		var delta := 1.0 / Engine.physics_ticks_per_second
		seconds += delta
		_wait -= delta
		_steepest = maxf(_steepest, absf(level.train.get_slope()))
		least_gap = minf(least_gap, run.get_fog_distance())
		if level.battle != null:
			_play_battle()
			continue
		if run.state == NTTrackRun.State.MEETING:
			if absf(level.train.get_speed()) < 0.05 and _wait <= 0.0:
				await _take("meeting_%s" % NTRegionSite.NAMES[run.meeting.kind])
				_press(KEY_SPACE)
				_wait = 0.5
			continue
		if not run.is_station_reached and (run.state == NTTrackRun.State.WAITING or run.get_seconds_of_track() < NTTrackBot.PLAN_AHEAD) and _wait <= 0.0:
			_bot._lay()
			_wait = 0.2
		var drive := level.coal.drive
		if drive.coal < 5.5:
			drive.add_coal()
			_coal_added += 1
		stood = stood + delta if run.state == NTTrackRun.State.RIDING and level.train.get_speed() < 0.05 else 0.0
		if stood > 60.0:
			break
	var state: String = NTTrackRun.State.find_key(run.state)
	print("land %d: %s after %d:%02d, %d of %d fights won, %d ice blocks, %d places, %d coal, steepest %.1f%%, fog as close as %d m, track %d m" % [
		map_seed, state.to_lower(), int(seconds / 60.0), int(seconds) % 60, _won, _fights, _ice, run.log.size(), _coal_added, _steepest * 100.0, least_gap, run.plan.get_length()])
	if run.state != NTTrackRun.State.ARRIVED:
		fails += 1
	else:
		_check_station()
		await _pause(4.0)
		await _take("town")
	level.queue_free()
	await process_frame
	await process_frame


## The tip of the engine has to stand on the stop, and the train straight in front of the platform.
func _check_station() -> void:
	var stop := level.run.get_stop()
	var tip := level.run.get_train_place()
	var car := level.train.get_car(NTTripTown.PLATFORM_CAR).global_transform
	var aside := absf(car.origin.z - stop.y)
	var turned := rad_to_deg(car.basis.x.angle_to(Vector3.RIGHT))
	if tip.distance_to(stop) > 1.0 or aside > 0.05 or turned > 0.3:
		fails += 1
		print("FAIL: stopped %.2f m from the stop, %.3f m aside, turned %.2f degrees" % [tip.distance_to(stop), aside, turned])


func _on_battle(battle: NTBattle) -> void:
	_fights += 1
	if _fights > fights_to_play:
		await _pause(0.3)
		_won += 1
		battle.left.emit(true)
		return
	battle.finished.connect(func(won: bool) -> void: _won += 1 if won else 0)
	battle.hit_coming.connect(_on_hit)


func _play_battle() -> void:
	if _wait > 0.0 or level.battle.hud.defending:
		return
	_wait = 0.55
	_press(KEY_F)


func _on_hit(seconds: float) -> void:
	var key := REPLIES[_hits % REPLIES.size()]
	_hits += 1
	if key == KEY_NONE:
		return
	await create_timer(seconds - 0.13).timeout
	_press(key)


func _press(key: Key) -> void:
	for down: bool in [true, false]:
		var event := InputEventKey.new()
		event.physical_keycode = key
		event.keycode = key
		event.pressed = down
		Input.parse_input_event(event)


func _pause(seconds: float) -> void:
	await create_timer(seconds).timeout


func _take(moment: String) -> void:
	if folder == "" or _taken.has(moment):
		return
	_taken[moment] = true
	await process_frame
	await process_frame
	root.get_texture().get_image().save_png("%s/%s.png" % [folder, moment])
