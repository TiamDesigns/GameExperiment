extends NTTest

var track: NTTrack
var train: NTTrain


func _set_up() -> void:
	add_ground()
	track = add_track()
	train = add_train(track)


func test_stand_still_on_every_moving_platform() -> void:
	# Two heroes face three enemies on every platform for a whole lap. That is the biggest battle in the design.
	_set_up()
	var places: Array[Vector3] = [Vector3(-1.0, 0.0, -1.2), Vector3(-1.0, 0.0, 1.2), Vector3(6.0, 0.0, -1.2), Vector3(5.9, 0.0, 0.0), Vector3(6.0, 0.0, 1.2)]
	# The fire and the boiler fill the middle of the first two cars, so people stand beside and behind them.
	var beside: Array[Vector3] = [Vector3(-1.0, 0.0, -3.1), Vector3(-1.0, 0.0, 3.1), Vector3(-6.0, 0.0, -1.2), Vector3(-5.9, 0.0, 0.0), Vector3(-6.0, 0.0, 1.2)]
	var heroes: Array[NTHero] = []
	for car in train.get_car_count():
		for place in (beside if car < 2 else places):
			heroes.append(add_hero(train.get_platform_transform(car) * place))
	await steps(30)
	var start: Array[Vector3] = []
	for index in heroes.size():
		@warning_ignore("integer_division")
		var car := index / places.size()
		check(heroes[index].get_car_stood_on() == car, "hero %d stands on their own platform" % index)
		start.append(_get_local(heroes[index], car))
	var worst := 0.0
	for step in ceili(track.get_length() / (train.settings.speed * STEP)):
		await steps()
		for index in heroes.size():
			@warning_ignore("integer_division")
			worst = maxf(worst, _get_local(heroes[index], index / places.size()).distance_to(start[index]))
	note("%d heroes rode a lap of %.0f m, and the furthest anyone slid is %.2f cm" % [heroes.size(), track.get_length(), worst * 100.0])
	check(worst < 0.05, "nobody slides more than 5 cm in a lap")


func test_land_where_they_jumped() -> void:
	_set_up()
	var hero := add_hero(train.get_platform_transform(1).origin)
	await steps(30)
	var worst := 0.0
	for jump in 10:
		var before := _get_local(hero, 1)
		hero.jump_or_let_go()
		var highest := 0.0
		for step in 90:
			await steps()
			highest = maxf(highest, _get_local(hero, 1).y)
		check(highest > 0.4, "the jump leaves the platform")
		check(hero.get_car_stood_on() == 1, "the jump ends on the same platform")
		worst = maxf(worst, before.distance_to(_get_local(hero, 1)))
	note("the furthest a standing jump lands from where it started is %.0f cm" % (worst * 100.0))
	check(worst < 0.4, "a standing jump lands within 40 cm of its start")


func test_climb_every_ladder_while_moving() -> void:
	_set_up()
	var longest := 0.0
	var free := 0
	for car in train.get_car_count():
		for spot in 4:
			var ladder := NTLadder.new(car, spot % 2 == 1, spot >= 2)
			var where := "car %d, %s side, %s" % [car, "right" if ladder.right_side else "left", "front" if ladder.near_front else "rear"]
			if not train.is_ladder_free(ladder):
				continue
			free += 1
			# Start behind the ladder, like someone who has to catch up with it.
			var hero := add_hero(train.get_ladder_point(ladder, -0.2, 2.0) - train.get_car(car).global_basis.x * 3.0)
			var seconds := 0.0
			while hero.get_available_action() != NTHero.Action.CLIMB_UP and seconds < 10.0:
				hero.run_toward((train.get_ladder_point(ladder, 0.0, 0.6) - hero.global_position).normalized())
				await steps()
				seconds += STEP
			longest = maxf(longest, seconds)
			check(seconds < 10.0, "a runner catches the ladder on %s" % where)
			await _climb(hero)
			check(hero.get_car_stood_on() == car, "the climb ends on the platform of %s" % where)
			# A hero who can walk to the middle lane isn't stuck behind anything.
			for step in 40:
				hero.run_toward(train.get_car(car).global_basis.z * -ladder.get_side())
				await steps()
			check(absf(_get_local(hero, car).z) < 3.0, "the way to the middle is free from %s" % where)
			for step in 120:
				if hero.get_available_action() == NTHero.Action.CLIMB_DOWN:
					break
				hero.run_toward(train.get_ladder_point(ladder, train.settings.platform_height, -0.8) - hero.global_position)
				await steps()
			await steps(10)
			check(hero.get_available_action() == NTHero.Action.CLIMB_DOWN, "the top offers the way down on %s" % where)
			await _climb(hero)
			check(hero.is_on_ground(), "the climb down ends on the ground beside %s" % where)
			hero.free()
	check(free == 16, "only the rear ladders behind the two stations are blocked")
	note("starting 3 m behind and 2 m beside a ladder, the longest chase took %.1f seconds" % longest)


func test_get_out_of_the_way_of_the_train() -> void:
	# One person stands in the middle of the track and one near its edge, while the whole train goes by.
	_set_up()
	var nose := train.get_car_length(0) * 0.5 + train.settings.engine_nose
	var engine := train.get_car(0).global_transform
	var heroes: Array[NTHero] = [add_hero(engine * Vector3(nose + 5.0, -0.2, 0.05)), add_hero(engine * Vector3(nose + 5.0, -0.2, -5.0))]
	var inside := 0
	var worst_step := 0.0
	for step in 1800:
		var before: Array[Vector3] = [heroes[0].global_position, heroes[1].global_position]
		await steps()
		for index in 2:
			worst_step = maxf(worst_step, before[index].distance_to(heroes[index].global_position))
			for car in train.get_car_count():
				var local := train.get_car(car).global_transform.affine_inverse() * heroes[index].global_position
				if absf(local.x) < train.get_car_length(car) * 0.5 - 0.1 and absf(local.z) < NTTrain.WAIST_HALF_WIDTH - 0.1 and local.y < 2.0:
					inside += 1
	note("steps spent inside a car: %d, and the biggest push in one step is %.0f cm" % [inside, worst_step * 100.0])
	check(inside == 0, "nobody is ever inside a car")
	check(worst_step < 0.6, "nobody is thrown")
	check(heroes[0].is_on_ground() and heroes[1].is_on_ground(), "everyone ends up standing on the ground")


func test_cross_every_gangway_and_get_off() -> void:
	_set_up()
	var goals := NTTrainTestGoals.new()
	var last := train.get_car_count() - 1
	var hero := add_hero(train.get_platform_transform(last).origin)
	await steps(20)
	for car in range(last, -1, -1):
		# The way leads past the boiler on its right side, and ends behind the fire.
		var stops: Array[Vector3] = [Vector3.ZERO]
		if car == 1:
			stops = [Vector3(-5.5, 0.0, 0.0), Vector3(-4.5, 0.0, 3.1), Vector3(5.0, 0.0, 3.1), Vector3(6.5, 0.0, 0.0)]
		elif car == 0:
			stops = [Vector3(-5.5, 0.0, 0.0)]
		for stop in stops:
			for step in 400:
				var way := train.get_platform_transform(car) * stop - hero.global_position
				if way.length() < 0.6:
					break
				hero.run_toward(way * 2.0)
				await steps()
				goals.update(hero)
		check(hero.get_car_stood_on() == car, "the hero walks over the gangway to car %d" % car)
	check(goals.platforms.size() == train.get_car_count(), "every platform counts as walked on")

	# Run off through the opening at a ladder, catch the train again and climb back on.
	for out: float in [-1.0, 1.5]:
		for step in 240:
			var way := train.get_ladder_point(NTLadder.new(0, true), train.settings.platform_height, out) - hero.global_position
			if hero.get_car_stood_on() < 0 or Vector2(way.x, way.z).length() < 0.2:
				break
			hero.run_toward(way * 2.0)
			await steps()
	await steps(90)
	goals.update(hero)
	check(hero.is_on_ground(), "jumping off at a ladder ends on the ground")
	for step in 2400:
		if goals.is_done():
			break
		if hero.get_available_action() == NTHero.Action.CLIMB_UP:
			hero.use_action()
		elif not hero.is_climbing():
			hero.run_toward(train.get_ladder_point(NTLadder.new(last, true), 0.0, 0.6) - hero.global_position)
		await steps()
		goals.update(hero)
	check(goals.is_done(), "leaving the moving train and getting back on finishes the test list")


func test_stand_and_jump_on_a_hill_in_both_directions() -> void:
	# Ten meters up over 100 is steeper than real railways. The train goes up it and then rolls back down.
	add_ground()
	track = add_track()
	track.set_track_points(make_hill(), false)
	train = add_train(track)
	train.drive = NTTrainDrive.new(8.0)
	var heroes: Array[NTHero] = []
	for car in train.get_car_count():
		heroes.append(add_hero(train.get_platform_transform(car) * Vector3(-1.0, 0.0, 0.0)))
	# Someone put on a moving deck slides until their feet hold.
	await steps(60)
	var start: Array[Vector3] = []
	for car in heroes.size():
		start.append(_get_local(heroes[car], car))
	var worst := 0.0
	var highest := 0.0
	while train.front_distance < 300.0:
		await steps()
		highest = maxf(highest, heroes[0].global_position.y)
		for car in heroes.size():
			worst = maxf(worst, _get_local(heroes[car], car).distance_to(start[car]))
	train.drive = BackwardDrive.new()
	await steps(10)
	for car in heroes.size():
		start[car] = _get_local(heroes[car], car)
	heroes[1].jump_or_let_go()
	await steps(90)
	var jumped := _get_local(heroes[1], 1).distance_to(start[1])
	start[1] = _get_local(heroes[1], 1)
	while train.front_distance > 100.0:
		await steps()
		for car in heroes.size():
			worst = maxf(worst, _get_local(heroes[car], car).distance_to(start[car]))
	note("over the hill and back, the furthest anyone slid is %.1f cm, and a jump while rolling back landed %.0f cm away" % [worst * 100.0, jumped * 100.0])
	check(highest > 12.0, "the train went up the hill")
	check(worst < 0.05, "nobody slides more than 5 cm")
	check(jumped < 0.4, "a jump while rolling back lands within 40 cm of its start")


func test_reach_the_fire_and_the_tables() -> void:
	_set_up()
	train.set_physics_process(false)
	var stood := [train.get_fire_place()]
	for car in range(1, train.get_car_count()):
		# In front of the table, on the side of the walking lane.
		stood.append(train.get_table_place(car) * Vector3(0.0, 0.0, -1.0))
	for index in stood.size():
		var hero := add_hero(stood[index])
		await steps(20)
		var place: Vector3 = train.get_fire_place() if index == 0 else train.get_table_place(index) * Vector3(0.0, 0.0, -1.0)
		check(hero.get_car_stood_on() == index and hero.global_position.distance_to(place) < 0.1, "there is room to stand at spot %d" % index)
	check(train.get_fire_place().distance_to(train.get_fuel_drop()) < 2.5, "the fire place is beside the hole")
	# Nobody can fall into the hole.
	var over_hole := add_hero(train.get_car(0).global_transform * (NTTrain.FIRE_HOLE + Vector3.UP * 1.5))
	await steps(60)
	check(over_hole.get_car_stood_on() == 0, "a hero over the hole stays on top")
	# Both sides of the fence and of the boiler are wide enough to pass.
	for car in 2:
		for side: float in [-1.0, 1.0]:
			var runner := add_hero(train.get_platform_transform(car) * Vector3(-6.0, 0.0, side * 3.1))
			await steps(20)
			for step in 180:
				runner.run_toward(train.get_car(car).global_basis.x)
				await steps()
			check(_get_local(runner, car).x > 4.5, "a hero runs past the %s on the %s" % ["fire" if car == 0 else "boiler", "right" if side > 0.0 else "left"])


func test_use_things_before_ladders() -> void:
	_set_up()
	train.set_physics_process(false)
	var thing := UsableThing.new()
	thing.add_to_group("usable")
	add(thing)
	var ladder := NTLadder.new(1, true, true)
	var hero := add_hero(train.get_ladder_point(ladder, train.settings.platform_height, -0.8))
	await steps(10)
	check(hero.get_available_action() == NTHero.Action.USE_THING, "a thing to use comes before the ladder")
	hero.use_action()
	check(thing.used_by == hero, "the use button uses it")
	thing.free()
	check(hero.get_available_action() == NTHero.Action.CLIMB_DOWN, "without it, the ladder is offered")


func test_arms_hold_a_limited_amount_of_coal() -> void:
	var hero := add_hero(Vector3.ZERO)
	check(not hero.drop_coal(), "empty arms have nothing to drop")
	for index in hero.settings.max_carried_coal:
		check(hero.take_coal(), "there is room for coal %d" % index)
	check(not hero.take_coal(), "full arms take no more")
	check(hero.drop_coal() and hero.carried_coal == hero.settings.max_carried_coal - 1, "dropping makes room")


func _get_local(hero: NTHero, car: int) -> Vector3:
	return train.get_platform_transform(car).affine_inverse() * hero.global_position


func _climb(hero: NTHero) -> void:
	hero.use_action()
	check(hero.is_climbing(), "the climb starts")
	for step in 180:
		if not hero.is_climbing():
			break
		await steps()
	await steps(20)


class BackwardDrive extends NTTrainDrive:
	func advance(delta: float) -> float:
		return -8.0 * delta

	func get_speed() -> float:
		return -8.0


class UsableThing extends Node:
	var used_by: NTHero

	func can_use(_hero: NTHero) -> bool:
		return true

	func use(hero: NTHero) -> void:
		used_by = hero

	func get_use_text() -> String:
		return "Test"
