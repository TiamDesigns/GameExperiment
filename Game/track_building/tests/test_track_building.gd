extends NTTest
## Tests that the track is always ready before the train, at every speed, and that nothing is left half built.

const SETTINGS := preload("res://track_building/track_building_settings.tres")
const LAYING_SETTINGS := preload("res://track_laying/track_laying_settings.tres")
## The bar of rail has to lie before the first spike is hit. These are NT_RAIL_LANDS and NT_FIRST_HIT in track_build_times.gdshaderinc.
const RAIL_LANDS := 0.47
const FIRST_HIT := 0.84

var _track: NTTrack
var _train: NTTrain
var _builder: NTTrackBuilder


func test_track_is_ready_at_every_speed() -> void:
	var last_seconds := INF
	for speed: float in [1.0, 3.0, 6.0, 12.0, 20.0]:
		_start(_make_line(700.0), false, speed)
		var least := INF
		var most := 0.0
		var seconds := 0.0
		var spot := _train.front_distance + 80.0
		while _train.front_distance < spot + 5.0:
			_ride(STEP)
			_check_order("at %.0f m/s" % speed)
			least = minf(least, _builder.get_finished_ahead())
			most = maxf(most, _builder.get_work_ahead())
			var progress := _builder.get_progress_at(spot)
			seconds += STEP if progress > 0.0 and progress < 1.0 else 0.0
		note("at %4.1f m/s one row takes %.1f s, track is finished at least %.1f m ahead, and the work reaches %.0f m ahead" % [speed, seconds, least, most])
		check(least > 0.5, "the track in front of the train is finished at %.0f m/s" % speed)
		check(most < 45.0, "the work stays close to the train at %.0f m/s" % speed)
		check(seconds < last_seconds, "the animation is faster at %.0f m/s than at the speed before" % speed)
		last_seconds = seconds


func test_uneven_speed_never_leaves_a_gap() -> void:
	var random := RandomNumberGenerator.new()
	random.seed = 5
	_start(NTTrack.make_test_loop(), true, 0.0)
	var least := INF
	for turn in 60:
		_train.drive.speed = random.randf_range(0.0, 20.0) if turn % 4 != 0 else 0.0
		# Slow computers draw few pictures, and the T key of the track laying level makes time run faster.
		var delta := random.randf_range(0.005, 0.12)
		for step in roundi(3.0 / delta):
			_ride(delta)
			_check_order("while the speed changes")
			least = minf(least, _builder.get_finished_ahead())
	note("over %.0f m, finished track was always at least %.1f m ahead" % [_builder._front, least])
	check(_builder._front > 700.0, "the train finished a lap")
	check(least > 0.5, "the track in front of the train is always finished")


func test_nothing_hangs_in_the_air_when_the_train_stops() -> void:
	_start(_make_line(700.0), false, 6.0)
	for step in 600:
		_ride(STEP)
	_train.drive.speed = 0.0
	var seconds := 0.0
	while not _builder._rows.is_empty() and seconds < 30.0:
		_ride(STEP)
		seconds += STEP
	note("everything lay still %.1f s after the train stopped, and the track then ended %.1f m ahead" % [seconds, _builder.get_work_ahead()])
	check(seconds < 12.0, "all pieces come to rest")
	var end := _builder._finished
	for step in 300:
		_ride(STEP)
	check(_builder._finished == end and _builder._rows.is_empty(), "nothing new starts while the train stands")


func test_the_track_waits_for_the_line() -> void:
	# The player lays the next piece only after the train has stopped at the end of the track.
	var curve := Curve3D.new()
	for index in 16:
		curve.add_point(Vector3(index * 10.0, 0.0, 0.0))
	_start(PackedVector3Array(), false, 6.0)
	_track.use_curve(curve)
	_train.move_to_start()
	for step in 1500:
		_ride(STEP)
	check(_train.is_stopped(), "the train waits at the end")
	check(_builder._finished == _track.get_row_count(), "the track is finished up to the end")
	for index in range(16, 40):
		curve.add_point(Vector3(index * 10.0, 0.0, 0.0))
	_track.refresh()
	var under_wheels := 1.0
	for step in 300:
		_ride(STEP)
		_check_order("after the line grew")
		under_wheels = minf(under_wheels, _builder.get_progress_at(_train.get_wheel_distance(0, true)))
	check(under_wheels == 1.0, "the new track is ready before the wheels reach it")
	# Taking track back must not leave pieces beyond the end.
	while curve.point_count > 25:
		curve.remove_point(curve.point_count - 1)
	_track.refresh()
	_ride(STEP)
	check(_builder._finished + _builder._rows.size() <= _track.get_row_count(), "no pieces are left where the track was taken back")


func test_a_finished_block_is_ordinary_track() -> void:
	_start(_make_line(400.0), false, 12.0)
	var plain := _get_meshes(0)
	var was_working := false
	for step in 900:
		_ride(STEP)
		was_working = was_working or _track.get_block(4).has_node(NTTrackBuildingParts.FLASHES)
	check(was_working, "block 4 was built while the train came closer")
	check(not _track.get_block(4).has_node(NTTrackBuildingParts.FLASHES), "its flashes are gone")
	check(_get_meshes(4).all(func(mesh: Mesh) -> bool: return mesh in plain), "it is drawn with the same models as track that was never built")
	check(not _track.get_block(_track.get_block_count() - 1).visible, "track far ahead isn't there yet")
	_builder.free()
	check(range(_track.get_block_count()).all(func(block: int) -> bool: return _track.get_block(block).visible), "without the builder, all track shows")


func test_every_sleeper_has_four_spikes_to_hit() -> void:
	_start(_make_line(400.0), false, 6.0)
	_ride(STEP)
	for sleeper in ["Track_Sleeper_A", "Track_Sleeper_B", "Track_Sleeper_C", "Track_Sleeper_D"]:
		var spikes: Dictionary[int, bool] = {}
		for block in _track.get_block_count():
			if not _track.get_block(block).has_node(NTTrackBuildingParts.FLASHES):
				continue
			var mesh := (_track.get_block(block).get_node(sleeper) as MultiMeshInstance3D).multimesh.mesh
			var marks: PackedFloat32Array = mesh.surface_get_arrays(0)[Mesh.ARRAY_CUSTOM0]
			for index in range(0, marks.size(), 4):
				if marks[index] == 1.0:
					spikes[int(marks[index + 1])] = true
		check(spikes.size() == 4, "%s has %d spikes" % [sleeper, spikes.size()])


## Rides one map with each way of laying track, with a player who lays the next piece only 4 seconds before the track ends.
func test_all_ways_of_laying_track() -> void:
	for script: GDScript in [NTWayRoutes, NTWayPieces, NTWayPencil, NTWayFlag]:
		_start(PackedVector3Array(), false, 6.0)
		var run := NTTrackRun.new(LAYING_SETTINGS, 1003, _train.get_train_length())
		run.plan.extended.connect(func(_length: float) -> void: _track.refresh())
		_track.use_curve(run.plan.curve)
		_train.drive = NTRegionDrive.new(run)
		_train.move_to_start()
		var bot := NTTrackBot.new(run, script.new(run))
		bot._lay()
		var least := 1.0
		var seconds := 0.0
		while run.state != NTTrackRun.State.ARRIVED and run.state != NTTrackRun.State.LOST and seconds < 600.0:
			if run.state == NTTrackRun.State.MEETING:
				run.leave_site()
			if run.get_seconds_of_track() < 4.0:
				bot._lay()
			_ride(0.05)
			run.advance(0.05, _train.front_distance)
			seconds += 0.05
			least = minf(least, _builder.get_progress_at(_train.get_wheel_distance(0, true)))
			_check_order(script.get_global_name())
		note("%s: %.0f m in %.0f s with %d pieces of track" % [script.get_global_name(), _train.front_distance, seconds, bot.pieces])
		check(least == 1.0, "with %s the wheels always roll on finished track" % script.get_global_name())
		check(_train.front_distance > 500.0, "%s got somewhere" % script.get_global_name())


## The time a picture needs without a graphics card, for the work this script does on every one.
func test_it_costs_little_time() -> void:
	_start(NTTrack.make_test_loop(), true, 12.0)
	_ride(STEP)
	var spent := 0
	for step in 600:
		_train.advance(STEP)
		var before := Time.get_ticks_usec()
		_builder.advance(STEP)
		spent += Time.get_ticks_usec() - before
	note("%.2f ms for each picture" % (spent / 600.0 / 1000.0))
	check(spent / 600.0 < 3000.0, "it takes less than 3 ms")


func _start(line: PackedVector3Array, is_closed: bool, speed: float) -> void:
	for node in root.get_children():
		node.free()
	_track = add_track()
	_track.set_track_points(line, is_closed)
	var settings := NTTrainSettings.new()
	settings.has_effects = false
	_train = add_train(_track, settings)
	_train.drive.speed = speed
	_train.set_physics_process(false)
	_builder = NTTrackBuilder.new()
	_builder.train = _train
	_builder.settings = SETTINGS
	add(_builder)
	_builder.set_process(false)


func _ride(delta: float) -> void:
	_train.advance(delta)
	_builder.advance(delta)


## Every row is at least as far as the next one, and no spike is hit before its rail lies there.
func _check_order(when: String) -> void:
	for index in _builder._rows.size():
		if index > 0 and _builder._rows[index] > _builder._rows[index - 1]:
			_fail_once("rows are built in order %s" % when)
		if _builder._rows[index] >= FIRST_HIT and _builder._bars[index] < RAIL_LANDS:
			_fail_once("rails lie before their spikes are hit %s" % when)


func _fail_once(claim: String) -> void:
	if not claim in failures:
		failures.append(claim)


func _make_line(length: float) -> PackedVector3Array:
	var line := PackedVector3Array()
	for index in ceili(length / 10.0) + 1:
		line.append(Vector3(index * 10.0, 0.0, 12.0 * sin(index * 0.12)))
	return line


func _get_meshes(block: int) -> Array:
	return _track.get_block(block).get_children().map(func(piece: Node) -> Mesh: return (piece as MultiMeshInstance3D).multimesh.mesh)
