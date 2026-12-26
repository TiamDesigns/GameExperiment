extends NTTest
## Rules of track laying, without pictures.

const SETTINGS: NTTrackLayingSettings = preload("res://track_laying/track_laying_settings.tres")
## Trips per way of laying. Set MAPS in the environment to try more.
const MAPS := 25


func test_a_seed_always_makes_the_same_map() -> void:
	var first := NTRegionMap.new(7)
	var again := NTRegionMap.new(7)
	var other := NTRegionMap.new(8)
	check(first.make_ground_image().get_data() == again.make_ground_image().get_data(), "the same seed gives the same ground")
	check(first.make_ground_image().get_data() != other.make_ground_image().get_data(), "another seed gives other ground")
	check(first.sites.size() == again.sites.size() and first.sites[3].at == again.sites[3].at, "the same seed hides the same places")


func test_the_unknown_stays_hidden() -> void:
	var region := NTRegionMap.new(3)
	var wrong := 0
	for index in 2000:
		var at := Vector2(fposmod(index * 37.7, 1600.0), fposmod(index * 91.3, 1000.0))
		if not region.is_seen(at) and region.get_known_ground(at) != region.get_ground(at):
			wrong += 1
	note("the old map is wrong about %.0f%% of the hidden ground" % (wrong / 20.0))
	check(wrong > 40 and wrong < 700, "the old map is roughly right, not exactly right")
	var spot := Vector2(800.0, 500.0)
	check(not region.is_seen(spot), "the middle starts hidden")
	region.uncover(spot, 100.0)
	check(region.is_seen(spot) and region.get_known_ground(spot) == region.get_ground(spot), "a look shows the real ground")


func test_any_drawing_becomes_legal_track() -> void:
	var random := RandomNumberGenerator.new()
	random.seed = 5
	var sharpest := INF
	for index in 200:
		var guide := PackedVector2Array()
		var at := Vector2.ZERO
		for step in 12:
			at += Vector2.from_angle(random.randf_range(-PI, PI)) * random.randf_range(5.0, 90.0)
			guide.append(at)
		var line := NTTrackShapes.follow(Vector2.ZERO, random.randf_range(-PI, PI), guide)
		sharpest = minf(sharpest, NTTrackShapes.get_sharpest_radius(line))
	note("sharpest bend of 200 wild scribbles: %.0f m" % sharpest)
	check(sharpest > 60.0, "no drawing makes a bend sharper than 60 m")


func test_track_can_be_taken_back_with_its_rail() -> void:
	var run := NTTrackRun.new(SETTINGS, 4)
	var before := run.plan.rail_left
	var length := run.plan.get_length()
	var way := NTWayRoutes.new(run)
	way.refresh()
	check(way.get_proposals().size() >= 2, "there are at least two routes to choose from")
	check(way.press(), "the first route can be laid")
	check(run.plan.get_length() > length + 100.0, "the track got longer")
	check(run.plan.rail_left < before, "it used rail")
	check(run.plan.take_back(run.get_safe_distance()), "it can be taken back")
	check(is_equal_approx(run.plan.rail_left, before), "all of its rail came back")
	check(absf(run.plan.get_length() - length) < 0.1, "the track is as long as before")
	check(not run.plan.take_back(run.get_safe_distance()), "the first track stays")


func test_track_under_the_train_stays() -> void:
	var run := NTTrackRun.new(SETTINGS, 4)
	var way := NTWayRoutes.new(run)
	way.refresh()
	way.press()
	run.nose = run.FIRST_TRACK - 10.0
	check(not run.plan.take_back(run.get_safe_distance()), "track the train is about to reach can't be taken back")


func test_a_slow_player_loses_carriages_last() -> void:
	var run := NTTrackRun.new(SETTINGS, 4)
	var way := NTWayRoutes.new(run)
	way.refresh()
	way.press()
	# Nobody lays more track, so the train waits at the end.
	var end := run.plan.get_length()
	var tail_time := 0.0
	while run.state != NTTrackRun.State.LOST and run.seconds < 2000.0:
		if run.state == NTTrackRun.State.MEETING:
			run.leave_site()
		run.advance(0.5, minf(run.nose + 3.0, end))
		if run.get_fog_distance() < 0.0 and tail_time == 0.0:
			tail_time = run.seconds
	note("without any more track, the fog reaches the last car after %.0f s and the engine after %.0f s" % [tail_time, run.seconds])
	check(run.state == NTTrackRun.State.LOST, "the fog wins in the end")
	check(tail_time > 60.0 and tail_time < run.seconds, "the fog reaches the last car first, and not soon")


func test_routes_finish_every_map() -> void:
	_play_maps(NTWayRoutes)


func test_pieces_finish_every_map() -> void:
	_play_maps(NTWayPieces)


func test_pencil_finishes_every_map() -> void:
	_play_maps(NTWayPencil)


func test_flag_finishes_every_map() -> void:
	_play_maps(NTWayFlag)


## The bot plans one piece at a time and takes silly routes on purpose, so a few losses to the fog are fine. Getting stuck is not.
func _play_maps(script: GDScript) -> void:
	var maps := MAPS if not OS.has_environment("MAPS") else OS.get_environment("MAPS").to_int()
	var arrived := 0
	var battles := 0
	var finds := 0
	var seconds := 0.0
	var pieces := 0
	var stuck := 0
	var stopped := 0.0
	var sharpest := INF
	var failed: Array[int] = []
	var fog := INF
	for index in maps:
		var run := NTTrackRun.new(SETTINGS, 1000 + index)
		var bot := NTTrackBot.new(run, script.new(run))
		bot.play()
		if run.state == NTTrackRun.State.ARRIVED:
			arrived += 1
		else:
			failed.append(1000 + index)
		for site in run.log:
			battles += 1 if site.is_battle() else 0
			finds += 0 if site.is_battle() else 1
		seconds += run.seconds
		pieces += bot.pieces
		stuck += bot.stuck
		stopped += bot.seconds_stopped
		sharpest = minf(sharpest, bot.sharpest)
		fog = minf(fog, run.get_fog_distance())
	note("%s: %d of %d maps finished, %.0f s, %.1f pieces of track, %.1f fights, %.1f finds, stopped %.1f s, nothing fitted %d times, sharpest bend %.0f m, closest fog at the end %.0f m" % [
		script.get_global_name(), arrived, maps, seconds / maps, pieces / float(maps), battles / float(maps), finds / float(maps), stopped / maps, stuck, sharpest, fog])
	check(arrived >= maps * 0.95, "%s reaches the town on nearly every map, but not on %s" % [script.get_global_name(), failed])
	check(stopped / maps < 5.0, "%s hardly ever makes the train wait" % script.get_global_name())
	check(sharpest > 60.0, "%s never makes a bend that is too sharp" % script.get_global_name())
