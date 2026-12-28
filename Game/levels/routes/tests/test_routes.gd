extends NTTest
## Checks the preset paths: every junction gives a choice, every path can be ridden, and picking one decides what the train meets.

const LANDS := 60
const FIRST_NOSE := 230.0

static var _words_loaded := false


func _make_run(map_seed: int) -> NTRouteRun:
	return NTRouteRun.new(load("res://levels/routes/route_settings.tres") as NTRouteSettings, map_seed)


func test_every_junction_leads_to_the_town() -> void:
	var single := 0
	var junctions := 0
	for map_seed in LANDS:
		var net := _make_run(map_seed).net
		for column in NTRouteNet.STAGES:
			for index in net.columns[column].size():
				var ways := net.get_paths_from(Vector2i(column, index)).size()
				check(ways > 0 and ways <= NTRouteNet.MOST_CHOICES, "land %d, junction %d.%d has %d ways on" % [map_seed, column, index, ways])
				if column < NTRouteNet.STAGES - 1:
					junctions += 1
					single += 1 if ways == 1 else 0
				if column > 0:
					check(net.paths.any(func(path: NTRoutePath) -> bool: return path.to == Vector2i(column, index)), "land %d, junction %d.%d can be reached" % [map_seed, column, index])
		check(net.get_paths_from(Vector2i.ZERO).size() >= 2, "land %d starts with a choice" % map_seed)
	note("%d of %d junctions before the last column have only one way on" % [single, junctions])
	check(single < junctions * 0.25, "most junctions are a real choice")


func test_paths_can_be_ridden_and_never_cross() -> void:
	var sharpest := INF
	for map_seed in LANDS:
		var run := _make_run(map_seed)
		var inside := Rect2(Vector2.ZERO, NTRegionMap.SIZE).grow(-NTTrackRun.EDGE)
		for path in run.net.paths:
			var line := PackedVector2Array([run.net.get_place(path.from) - Vector2(5.0, 0.0), run.net.get_place(path.from)])
			line.append_array(path.line)
			sharpest = minf(sharpest, NTTrackShapes.get_sharpest_radius(line))
			for index in range(1, line.size()):
				if absf(line[index].distance_to(line[index - 1]) - NTTrackShapes.STEP) > 0.4 or not inside.has_point(line[index]):
					check(false, "land %d, path %s to %s has even steps inside the map" % [map_seed, path.from, path.to])
					break
			for other in run.net.paths:
				if other.from.x == path.from.x:
					check((other.from.y - path.from.y) * (other.to.y - path.to.y) >= 0, "land %d: paths of one stage don't cross" % map_seed)
	note("sharpest bend: radius %.0f m" % sharpest)
	check(sharpest > NTTrackShapes.MIN_RADIUS, "no bend is too sharp")


func test_the_map_shows_some_places_and_hides_others() -> void:
	var known := 0
	var hidden := 0
	var mysteries := 0
	for map_seed in LANDS:
		var run := _make_run(map_seed)
		for site in run.net.get_sites():
			if site.find == NTRouteSite.Find.MYSTERY:
				mysteries += 1
				check(not run.is_known(site), "a mystery stays a mystery")
			elif run.is_known(site):
				known += 1
			else:
				hidden += 1
	var share := known / float(known + hidden + mysteries)
	note("shown at the start: %.0f%%, under mist: %.0f%%, mysteries: %.0f%%" % [share * 100.0, 100.0 * hidden / (known + hidden + mysteries), 100.0 * mysteries / (known + hidden + mysteries)])
	check(share > 0.25 and share < 0.6, "the mist is patchy")


func test_looking_uncovers_a_place_but_not_a_mystery() -> void:
	var run := _make_run(3)
	for site in run.net.get_sites():
		run.region.uncover(site.at, 30.0)
		check(run.is_known(site) == (site.find != NTRouteSite.Find.MYSTERY), "%s after looking" % site.get_find_name())


func test_only_the_picked_path_decides_what_the_train_meets() -> void:
	for map_seed: int in [1, 7, 12]:
		var run := _make_run(map_seed)
		var bot := NTRouteBot.new(run, NTRouteBot.Player.RANDOM)
		bot.play(FIRST_NOSE)
		var expected: Array[NTRegionSite] = []
		for path in run.taken:
			expected.append_array(path.sites)
		if run.state == NTTrackRun.State.ARRIVED:
			check(run.log == expected, "land %d: exactly the places of the picked paths, in order" % map_seed)
			check(run.plan.get_end().distance_to(run.get_stop()) < 0.01, "land %d: the track ends at the platform" % map_seed)


func test_a_path_can_be_taken_back_but_not_picked_from_elsewhere() -> void:
	var run := _make_run(5)
	var elsewhere := run.propose_path(run.net.paths[run.net.paths.size() - 1])
	check(not run.lay(elsewhere), "a path from another junction can't be picked")
	check(run.taken.is_empty() and run.lay(run.get_choices()[0]), "a path from this junction can")
	var length := run.plan.get_length()
	check(run.lay(run.get_choices()[0]) and run.taken.size() == 2, "the next one can be picked early")
	check(run.plan.take_back(0.0) and run.taken.size() == 1, "and taken back")
	check(absf(run.plan.get_length() - length) < 0.01, "the track is as long as before")
	check(run.take_back_pick() and run.taken.is_empty(), "the first pick can be taken back while the train waits")
	run.pick(run.get_choices()[0])
	run.nose = run.plan.get_length() - 100.0
	check(not run.take_back_pick(), "but not once the train is on it")


func test_the_player_is_only_asked_real_questions() -> void:
	var few := 0
	for map_seed in LANDS:
		var run := _make_run(map_seed)
		var questions := 0
		while not run.is_station_reached and questions < 10:
			questions += 1
			var choices := run.get_choices()
			if choices.size() < 2:
				check(false, "land %d: junction %s asks a question with one answer" % [map_seed, run.get_junction()])
				break
			run.pick(choices[map_seed % choices.size()])
		check(run.is_station_reached and questions >= 2, "land %d: %d questions lead to the town" % [map_seed, questions])
		few += 1 if questions < NTRouteNet.LEAST_QUESTIONS else 0
	# Where the town lies far to the north or south, the junctions have little room.
	note("%d of %d trips asked fewer than %d times" % [few, LANDS, NTRouteNet.LEAST_QUESTIONS])
	check(few <= LANDS * 0.15, "nearly every trip asks at least %d times" % NTRouteNet.LEAST_QUESTIONS)


func test_supplies_run_down_and_matter() -> void:
	var run := _make_run(2)
	var full := run.settings.train_speed
	run.lay(run.get_choices()[0])
	run.nose = FIRST_NOSE
	var before := run.supplies.food
	for second in ceili(run.get_rules().seconds_per_meal) + 1:
		run.advance(1.0, FIRST_NOSE)
	check(run.supplies.food == before - 1, "a meal is eaten")
	run.change_supplies({"food": -99})
	check(is_equal_approx(run.get_speed_share(), run.get_rules().hungry_speed_share), "a hungry crew is slower")
	run.change_supplies({"food": 5})
	run.take_damage(run.supplies.parts)
	check(run.damage == 0 and run.supplies.parts == 0, "spare parts take the damage first")
	run.take_damage(1)
	check(run.damage == 1 and run.get_speed_share() < 1.0, "then the train is slower")
	run.change_supplies({"parts": 2})
	check(run.damage == 0 and run.supplies.parts == 1 and run.get_speed_share() == 1.0, "new parts fix it")
	check(full == run.settings.train_speed, "the settings stay as they are")


func test_every_event_has_words_and_an_answer_that_is_always_open() -> void:
	if not _words_loaded:
		_words_loaded = true
		for language: String in ["en", "zh"]:
			TranslationServer.add_translation(load("res://levels/routes/text/route_text.%s.translation" % language) as Translation)
	var run := _make_run(4)
	run.change_supplies({"coal": -99, "food": -99, "parts": -99, "gold": -99})
	for event: String in run.events:
		var keys: Array[String] = ["Name", "Text"]
		for index in (run.events[event].choices as Array).size():
			keys.append(str(index + 1))
		for key in keys:
			for language: String in ["en", "zh"]:
				var words := TranslationServer.get_translation_object(language)
				var full_key := "Route.Event.%s.%s" % [event, key]
				TranslationServer.set_locale(language)
				check(words != null and String(TranslationServer.translate(full_key)) != full_key, "%s has %s words" % [full_key, language])
		var site := NTRouteSite.new(NTRouteSite.Find.MYSTERY, Vector2.ZERO, 0.5)
		site.event = event
		run.meeting = site
		var open := range((run.events[event].choices as Array).size()).filter(func(index: int) -> bool: return run.can_choose(index))
		check(not open.is_empty(), "%s can be answered with empty hands" % event)
	TranslationServer.set_locale("en")


func test_doing_nothing_loses_to_the_fog() -> void:
	var run := _make_run(6)
	var bot := NTRouteBot.new(run, NTRouteBot.Player.HURRIED)
	bot.feeds = false
	bot.play(FIRST_NOSE)
	check(run.state == NTTrackRun.State.LOST, "a train that nobody feeds is caught")


func test_a_hero_feeds_the_fire_from_the_bunker() -> void:
	var level := (load("res://levels/routes/route_trip.tscn") as PackedScene).instantiate() as NTRouteTrip
	add(level)
	await steps(5)
	check(level.map.visible, "the map opens at the start")
	level.map.press()
	level._get_run().pick(level._get_run().get_choices()[0])
	level.map.close()
	var bunker := level._bunker
	level.hero.global_position = bunker.global_position + bunker.global_basis.z * -1.3 + Vector3.UP * 0.05
	level.hero.reset_physics_interpolation()
	await steps(20)
	check(level.hero.get_usable() == bunker, "a hero beside the bunker can take coal")
	var stock := level._get_run().supplies.coal
	level.hero.use_action()
	check(level._get_run().supplies.coal == stock - 1 and level.hero.carried_coal == 1, "one coal goes from the bunker to the hero")
	level.hero.global_position = level.train.get_fire_place() + Vector3.UP * 0.05
	await steps(20)
	var fire := level.coal.drive.coal
	level.hero.use_action()
	check(level.coal.drive.coal > fire + 0.5 and level.hero.carried_coal == 0, "and from the hero into the fire")
	Engine.time_scale = 1.0
