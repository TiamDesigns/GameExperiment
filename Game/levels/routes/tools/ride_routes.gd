extends SceneTree
## Rides trips on preset paths in the real level with real key presses, and takes pictures.
##
## Test some lands and print what happened:
##   godot --headless --fixed-fps 60 -s levels/routes/tools/ride_routes.gd -- test 12 13
## Take pictures of the big moments, into a folder. Add zh for Chinese:
##   godot --fixed-fps 30 -s levels/routes/tools/ride_routes.gd -- pictures 12 <folder>
## The crew feeds the fire from the bunker, because a bot can't carry coal while it plays everything else. Fights are won at once.

var level: NTRouteTrip
var folder := ""
var fails := 0

var _taken: Dictionary[String, bool] = {}
var _wait := 0.0
var _picks := 0
var _fights := 0


func _init() -> void:
	_go.call_deferred()


func _go() -> void:
	var words := OS.get_cmdline_user_args()
	if words[0] == "pictures":
		folder = words[2]
		DirAccess.make_dir_recursive_absolute(folder)
	if "zh" in words:
		TranslationServer.set_locale("zh")
	for word in words:
		if word.is_valid_int():
			await _ride(int(word))
	print("fails: %d" % fails)
	quit(1 if fails > 0 else 0)


func _ride(map_seed: int) -> void:
	_picks = 0
	_fights = 0
	level = (load("res://levels/routes/route_trip.tscn") as PackedScene).instantiate()
	level.first_seed = map_seed
	root.add_child(level)
	level.battle_started.connect(_on_battle)
	level._get_run().picked_up.connect(func(site: NTRouteSite, _changes: Dictionary) -> void: _take_soon("pickup_" + site.get_find_name()))
	var run := level._get_run()
	await _pause(1.5)
	await _take("map_start")
	while not (level.map as NTRouteMap).is_listening():
		await process_frame
	_press(KEY_K)
	await process_frame
	if not level.crew_feeds:
		fails += 1
		print("FAIL: the crew didn't get its order")
	var seconds := 0.0
	var least_fog := INF
	while seconds < 900.0 and run.state != NTTrackRun.State.ARRIVED and run.state != NTTrackRun.State.LOST:
		await physics_frame
		var delta := 1.0 / Engine.physics_ticks_per_second
		seconds += delta
		_wait -= delta
		if _wait > 0.0 or level.battle != null:
			continue
		if run.state == NTTrackRun.State.MEETING:
			if absf(level.train.get_speed()) < 0.05:
				if run.meeting.is_battle():
					await _take("fight_card")
					_press(KEY_SPACE)
				else:
					await _take("event_" + (run.meeting as NTRouteSite).event)
					# The last answer is always open.
					var choices := run.get_event_choices().size()
					for index in choices:
						if run.can_choose(index):
							_press([KEY_1, KEY_2, KEY_3][index] as Key)
							break
				_wait = 0.6
		elif level.map.visible:
			if not (level.map as NTRouteMap).is_listening():
				continue
			_picks += 1
			await _take("map_%d" % _picks)
			_press([KEY_1, KEY_2, KEY_3][map_seed % level.map.get_way().get_proposals().size()] as Key)
			_wait = 0.3
			await _pause(0.1)
			_press(KEY_SPACE)
		elif run.state == NTTrackRun.State.RIDING:
			least_fog = minf(least_fog, run.get_fog_distance())
			if seconds > 25.0:
				await _take("ride")
	print("land %d: %s after %d:%02d, %d picks, %d paths, %d fights, %d places, supplies %s, fog as close as %d m" % [map_seed,
		(NTTrackRun.State.find_key(run.state) as String).to_lower(), int(seconds / 60.0), int(seconds) % 60, _picks, run.taken.size(), _fights, run.log.size(), run.supplies, least_fog])
	var expected: Array[NTRegionSite] = []
	for path in run.taken:
		expected.append_array(path.sites)
	if run.state == NTTrackRun.State.ARRIVED:
		if run.log != expected or run.get_train_place().distance_to(run.get_stop()) > 1.0:
			fails += 1
			print("FAIL: the train met other places than its paths have, or missed the platform")
		await _pause(4.0)
		await _take("town")
	else:
		await _pause(1.0)
		await _take("lost")
		if run.state != NTTrackRun.State.LOST:
			fails += 1
	level.queue_free()
	await process_frame
	await process_frame


func _on_battle(battle: NTBattle) -> void:
	_fights += 1
	await _pause(2.5)
	await _take("battle")
	battle.left.emit(true)


func _press(key: Key) -> void:
	for down: bool in [true, false]:
		var event := InputEventKey.new()
		event.physical_keycode = key
		event.keycode = key
		event.pressed = down
		Input.parse_input_event(event)


func _pause(seconds: float) -> void:
	await create_timer(seconds, true, false, true).timeout


func _take_soon(moment: String) -> void:
	await _pause(0.4)
	await _take(moment)


func _take(moment: String) -> void:
	if folder == "" or _taken.has(moment):
		return
	_taken[moment] = true
	await process_frame
	await process_frame
	root.get_texture().get_image().save_png("%s/%s.png" % [folder, moment])
