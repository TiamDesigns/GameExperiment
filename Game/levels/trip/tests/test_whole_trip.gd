extends NTTest
## Checks the parts that join the features: hills the train can climb, a last stretch that fits the station, and monsters that match the battle.

const SEEDS: Array[int] = [1, 7, 12, 23]


func _make_run(map_seed: int) -> NTTripRun:
	return NTTripRun.new(load("res://levels/trip/trip_settings.tres") as NTTrackLayingSettings, map_seed)


func test_a_nearly_empty_fire_climbs_every_hill() -> void:
	var drive := NTCoalDrive.new(6.0, load("res://coal/coal_settings.tres") as NTCoalSettings)
	drive.add_coal()
	for map_seed in SEEDS:
		var run := _make_run(map_seed)
		check(run.climb.steepest < drive.get_steepest_climb(), "land %d: the steepest hill is %.1f%% and one coal climbs %.1f%%" % [map_seed, run.climb.steepest * 100.0, drive.get_steepest_climb() * 100.0])
		check(run.climb.get_height(run.region.town) == 0.0 and run.climb.get_height(run.region.start) == 0.0, "land %d: both towns stand on level ground" % map_seed)


func test_the_rails_follow_the_hills() -> void:
	var run := _make_run(12)
	NTTrackBot.new(run, NTWayRoutes.new(run)).play()
	var most := 0.0
	for index in run.plan.points.size():
		var at := run.plan.points[index]
		most = maxf(most, absf(run.plan.curve.get_point_position(index).y - run.climb.get_height(at)))
	check(most < 0.001, "every point of the track lies on the land")


func test_every_trip_can_end_at_the_platform() -> void:
	for map_seed in SEEDS:
		for way_type: GDScript in [NTWayRoutes, NTWayPieces, NTWayPencil, NTWayFlag]:
			var run := _make_run(map_seed)
			var bot := NTTrackBot.new(run, way_type.new(run) as NTLayingWay)
			bot.play()
			var words := "land %d, way %s" % [map_seed, tr((bot.way as NTLayingWay).get_text_key())]
			check(run.is_station_reached, words + ": the track reaches the station")
			check(run.state == NTTrackRun.State.ARRIVED, words + ": the train arrives")
			check(run.plan.get_end().distance_to(run.get_stop()) < 0.01, words + ": the track ends at the stop")
			check(bot.sharpest > NTTrack.SMALLEST_RADIUS, words + ": no bend is too sharp for the train")
			# The whole train and the platform need an exactly straight line.
			for distance: float in range(0, 100, 5):
				var at := run.plan.get_point_at(run.plan.get_length() - distance)
				if absf(at.y - run.region.town.y) > 0.02:
					check(false, words + ": the line is straight beside the platform")
					break


func test_the_town_meets_the_land() -> void:
	check(NTTripTown.get_distance(Vector2.ZERO) < 0.0, "the middle is in the town")
	check(is_equal_approx(NTTripTown.get_distance(Vector2(NTTripTown.AREA.end.x + 10.0, 0.0)), 10.0), "distance counts from the edge")
	var town := NTTripTown.new()
	check(absf(town.get_height(Vector2.ZERO) + 0.26) < 0.05, "the line through the town is level")
	check(town.get_height(Vector2(-34.0, -76.0)) > 0.5, "the far side of the town is on its hill")
	town.free()


func test_every_monster_group_has_models_and_names() -> void:
	var rules: Dictionary = (load("res://battle/data/BattleRules.json") as JSON).data
	for index in NTWholeTrip.ENCOUNTERS:
		for monster: String in rules.encounters[index]:
			var figures: Array = rules.enemies[monster].figures
			check(not figures.is_empty() and ResourceLoader.exists(figures[0] as String), "%s has a model" % monster)


func test_ice_costs_speed_but_never_stops_the_train() -> void:
	var drive := NTCoalDrive.new(6.0)
	for piece in 6:
		drive.add_coal()
	drive.advance(20.0)
	var before := drive.get_speed()
	drive.lose_speed(0.04)
	check(is_equal_approx(drive.get_speed(), before * 0.96), "a heavy block costs 4 percent")
	drive.advance(2.0)
	check(drive.get_speed() > before * 0.98, "the fire wins it back in about two seconds")


func test_people_live_in_the_town_and_doors_open_for_the_hero() -> void:
	var town := NTTripTown.new()
	add(town)
	await steps(90)
	var houses := town.find_children("*", "NTHouse", true, false)
	var people := town.find_children("*", "NTTownsperson", true, false)
	var rooms := 0
	for house: NTHouse in houses:
		rooms += house.rooms.size()
	check(houses.size() >= 10, "%d houses can be entered" % houses.size())
	check(people.size() == rooms, "%d people live in %d rooms" % [people.size(), rooms])
	for person: NTTownsperson in people:
		check(person.is_on_floor(), "%s stands on a floor" % person.house.get_parent().name)
	var visitor := Node3D.new()
	visitor.add_to_group("heroes")
	add(visitor)
	var home := houses[0] as NTHouse
	visitor.global_position = home.place(0, "inside")
	await steps(60)
	check(home.is_open(0), "the door is open and the room is lit while a hero is inside")
	visitor.free()
	town.show_from(Vector3(2000.0, 0.0, 0.0))
	check(not (people[0] as Node).can_process(), "people rest while the town is far away")
	town.free()


func test_a_roof_in_front_of_the_hero_goes_out_of_sight() -> void:
	var town := NTTripTown.new()
	add(town)
	await steps(2)
	var house := town.find_children("*", "NTHouse", true, false)[0] as NTHouse
	var roof := house.get_parent().find_children("*_Upper", "MeshInstance3D", true, false)[0] as MeshInstance3D
	var middle := roof.global_transform * roof.get_aabb().get_center()
	town.clear_view(middle + Vector3(0.0, 15.0, 15.0), middle - Vector3(0.0, 5.0, 5.0))
	check(roof.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY, "a roof between the camera and the hero is hidden")
	town.clear_view(middle + Vector3(200.0, 15.0, 15.0), middle + Vector3(200.0, 0.0, 0.0))
	check(roof.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_ON, "it comes back when it is out of the way")
	town.free()
