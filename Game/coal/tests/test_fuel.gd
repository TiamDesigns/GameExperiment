extends NTTest

var level: Node3D
var hero: NTHero
var train: NTTrain
var drive: NTCoalDrive


func _source(kind: String, at: Vector3) -> NTFuelSource:
	var source := NTFuelSource.new()
	source.settings = (load("res://coal/sources/%s.tres" % kind) as NTFuelSourceSettings).duplicate() as NTFuelSourceSettings
	source.position = at
	return add(source) as NTFuelSource


func test_sources_run_out_and_refill() -> void:
	add_ground()
	var box := _source("coal_box", Vector3(0.0, -NTTrain.RAIL_ABOVE_GROUND, 0.0))
	box.settings.refill_seconds = 1.0
	hero = add_hero(Vector3(0.0, -0.2, 1.5))
	await steps(20)
	check(hero.get_usable() == box, "a hero beside the box can use it")
	for index in 4:
		hero.use_action()
	check(hero.carried_coal == 4 and box.pieces_left == 0, "every press takes one coal")
	check(hero.get_usable() == null, "an empty box can't be used")
	await steps(70)
	check(box.pieces_left == 4, "it is full again later")
	for index in 6:
		hero.use_action()
	check(hero.carried_coal == 8 and hero.get_usable() == null, "full arms can't take more")

	var plant := _source("oil_plant", Vector3(0.0, -NTTrain.RAIL_ABOVE_GROUND, 3.0))
	await steps(2)
	check(hero.get_usable() == plant, "full arms can still pick oil")
	hero.use_action()
	hero.use_action()
	check(NTOilPouch.get_count(hero) == 2 and plant.pieces_left == 0, "the belt holds two pods")


## Plays the test level like a person would, using only running and the use button.
func test_play_the_coal_level() -> void:
	level = add((load("res://coal/levels/test_coal.tscn") as PackedScene).instantiate()) as Node3D
	hero = level.get("hero")
	hero.controls_enabled = false
	train = level.get("train")
	drive = (level.get("engine") as NTCoalEngine).drive
	var engine := level.get("engine") as NTCoalEngine
	var goals := level.get("goals") as NTCoalTestGoals
	check(drive.coal == 0.0 and train.get_speed() == 0.0, "the train starts cold and still")

	await _go(func() -> Vector3: return _closest(NTFuelSourceSettings.Fuel.COAL).global_position, func() -> bool: return hero.carried_coal >= 7, "takes 7 coal")
	await _go(func() -> Vector3: return _closest(NTFuelSourceSettings.Fuel.OIL).global_position, func() -> bool: return NTOilPouch.get_count(hero) >= 1, "picks an oil pod")
	await _go(func() -> Vector3: return train.get_ladder_point(NTLadder.new(0, true, true), 0.0, 0.6), func() -> bool: return hero.get_car_stood_on() == 0, "climbs the engine")
	await _go(func() -> Vector3: return train.get_fire_place(), func() -> bool: return hero.carried_coal <= 3, "feeds the fire")
	for step in 60 * 12:
		await steps()
	check(train.get_speed() > 2.0, "the train is moving")
	await _go(func() -> Vector3: return engine.brake_spot.global_position, func() -> bool: return drive.brake_on, "pulls the brake")
	for step in 60 * 7:
		await steps()
	check(train.get_speed() == 0.0, "the train stops")
	var coal := drive.coal
	for step in 60 * 8:
		await steps()
	note("8 seconds standing still used %.2f coal" % (coal - drive.coal))
	check(absf(coal - drive.coal - 0.1) < 0.01, "a stopped train uses a tenth of a coal in 8 seconds")
	await _go(func() -> Vector3: return train.get_fire_place(), func() -> bool: return hero.carried_coal == 0, "adds coal while stopped")
	check(train.get_speed() == 0.0, "the train still stands")
	await _go(func() -> Vector3: return engine.brake_spot.global_position, func() -> bool: return not drive.brake_on, "releases the brake")
	await _go(func() -> Vector3: return engine.oil_spot.global_position, func() -> bool: return drive.oil_seconds > 0.0, "adds oil")
	await steps(60)
	check(drive.fire == NTCoalDrive.Fire.PEAK, "the fire is blue")
	check(engine.looks.get_visible_coal() == ceili(drive.coal), "every piece of coal left is visible")
	check(goals.is_done(), "the whole test list is ticked: %s" % [goals.done.keys()])


## Climbs with too little coal, slides back, brakes, adds coal and drives over the top.
func test_play_the_hill_level() -> void:
	level = add((load("res://coal/levels/test_hill.tscn") as PackedScene).instantiate()) as Node3D
	hero = level.get("hero")
	hero.controls_enabled = false
	train = level.get("train")
	var engine := level.get("engine") as NTCoalEngine
	drive = engine.drive
	var goals := level.get("goals") as NTCoalTestGoals
	await _go(func() -> Vector3: return _closest(NTFuelSourceSettings.Fuel.COAL).global_position, func() -> bool: return hero.carried_coal >= 8, "takes 8 coal")
	await _go(func() -> Vector3: return train.get_ladder_point(NTLadder.new(0, true, true), 0.0, 0.6), func() -> bool: return hero.get_car_stood_on() == 0, "climbs the engine")
	await _go(func() -> Vector3: return train.get_fire_place(), func() -> bool: return hero.carried_coal <= 4, "feeds the fire")
	var highest := 0.0
	for step in 60 * 90:
		await steps()
		highest = maxf(highest, drive.slope)
		if drive.get_speed() < -1.0:
			break
	check(drive.get_speed() < -1.0, "too little coal makes it roll back (slope %.3f)" % highest)
	check(hero.get_car_stood_on() == 0, "the hero still stands on the engine")
	await _go(func() -> Vector3: return engine.brake_spot.global_position, func() -> bool: return drive.brake_on, "pulls the brake")
	var before := train.front_distance
	for step in 60 * 20:
		await steps()
		if drive.get_speed() == 0.0:
			break
	note("it slid %.1f m after the brake was pulled" % (before - train.front_distance))
	check(drive.get_speed() == 0.0 and before - train.front_distance > 0.5, "it slides a bit and stops")
	await _go(func() -> Vector3: return train.get_fire_place(), func() -> bool: return hero.carried_coal == 0, "refills the fire")
	# The test is about the hill, so the rest of the coal comes without another trip.
	while drive.coal < 7.0:
		drive.add_coal()
	await _go(func() -> Vector3: return engine.brake_spot.global_position, func() -> bool: return not drive.brake_on, "releases the brake")
	for step in 60 * 100:
		await steps()
		if goals.is_done():
			break
	check(goals.is_done(), "it drives over the top: %s" % [goals.done.keys()])


## Runs to a place and presses use there every quarter second, until something is true. Fails after 30 seconds.
func _go(place: Callable, until: Callable, claim: String) -> void:
	for step in 60 * 30:
		if until.call():
			return
		if not hero.is_climbing():
			var way: Vector3 = place.call() - hero.global_position
			hero.run_toward(Vector3(way.x, 0.0, way.z) * 2.0)
			var action := hero.get_available_action()
			var useful := action == NTHero.Action.USE_THING or (action == NTHero.Action.CLIMB_UP and claim == "climbs the engine")
			if step % 15 == 0 and useful and Vector2(way.x, way.z).length() < 3.2:
				hero.use_action()
		await steps()
	check(false, "the hero %s (standing on car %d, %d coal)" % [claim, hero.get_car_stood_on(), hero.carried_coal])


func _closest(fuel: NTFuelSourceSettings.Fuel) -> NTFuelSource:
	var best: NTFuelSource = null
	for thing in root.get_tree().get_nodes_in_group("usable"):
		var source := thing as NTFuelSource
		if source != null and source.settings.fuel == fuel and source.pieces_left > 0:
			if best == null or source.get_distance_to(hero.global_position) < best.get_distance_to(hero.global_position):
				best = source
	return best


## The spirit light, the blue windows and the blue flames belong to a perfect burn and to nothing else.
func test_only_a_perfect_burn_is_blue() -> void:
	level = add((load("res://coal/levels/test_coal.tscn") as PackedScene).instantiate()) as Node3D
	train = level.get("train")
	drive = (level.get("engine") as NTCoalEngine).drive
	await steps(30)
	check(train.furnace.level == 0.0 and _count_spirit_light() == 0, "without coal the furnace is dark")
	drive.add_coal()
	await steps(90)
	check(drive.fire == NTCoalDrive.Fire.BURNING, "one piece makes a normal fire")
	check(train.furnace.level > 0.9 and train.furnace.perfect == 0.0, "a normal fire is orange")
	check(_count_spirit_light() == 0, "a normal fire has no spirit light")
	drive.add_oil()
	await steps(90)
	check(drive.fire == NTCoalDrive.Fire.PEAK, "oil makes a perfect burn")
	check(train.furnace.perfect == 1.0 and _get_window_blue() == 1.0, "the fire and the windows are blue")
	check(_count_spirit_light() >= train.get_car_count() * 2, "every car has its light and its wisps")
	drive.oil_seconds = 0.01
	await steps(90)
	check(drive.fire != NTCoalDrive.Fire.PEAK, "the oil is gone")
	check(train.furnace.perfect == 0.0 and _get_window_blue() == 0.0 and _count_spirit_light() == 0, "the blue goes away with it")


## Returns how many sheets and wisps of spirit light are visible.
func _count_spirit_light() -> int:
	var count := 0
	for part: MeshInstance3D in train.find_children("*", "MeshInstance3D", true, false):
		var paint := part.get_active_material(0) as ShaderMaterial
		if paint and paint.shader in [NTTrain.AURA, NTTrain.WISP] and part.is_visible_in_tree():
			count += 1
	return count


## Returns how blue the paint of the engine makes its windows, from 0 to 1.
func _get_window_blue() -> float:
	for part: MeshInstance3D in train.get_car(0).find_children("*", "MeshInstance3D", true, false):
		var paint := part.get_active_material(0) as ShaderMaterial
		if paint and paint.get_shader_parameter("has_furnace"):
			return paint.get_shader_parameter("perfect_burn")
	return -1.0
