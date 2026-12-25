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
	var places: Array[Vector3] = [Vector3(-3.0, 0.0, -1.2), Vector3(-3.0, 0.0, 1.2), Vector3(3.0, 0.0, -1.7), Vector3(3.0, 0.0, 0.0), Vector3(3.0, 0.0, 1.7)]
	var heroes: Array[NTHero] = []
	for car in train.get_car_count():
		for place in places:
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
	for car in train.get_car_count():
		for right_side: bool in [false, true]:
			var where := "car %d, %s side" % [car, "right" if right_side else "left"]
			var ladder := NTLadder.new(car, right_side)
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
			check(hero.get_available_action() == NTHero.Action.CLIMB_DOWN, "the top offers the way down on %s" % where)
			await _climb(hero)
			check(hero.is_on_ground(), "the climb down ends on the ground beside %s" % where)
			hero.free()
	note("starting 3 m behind and 2 m beside a ladder, the longest chase took %.1f seconds" % longest)


func test_get_out_of_the_way_of_the_train() -> void:
	# One person stands in the middle of the track and one near its edge, while the whole train goes by.
	_set_up()
	var nose := train.get_car_length(0) * 0.5
	var engine := train.get_car(0).global_transform
	var heroes: Array[NTHero] = [add_hero(engine * Vector3(nose + 5.0, -0.2, 0.05)), add_hero(engine * Vector3(nose + 5.0, -0.2, -2.0))]
	var inside := 0
	var worst_step := 0.0
	for step in 1200:
		var before: Array[Vector3] = [heroes[0].global_position, heroes[1].global_position]
		await steps()
		for index in 2:
			worst_step = maxf(worst_step, before[index].distance_to(heroes[index].global_position))
			for car in train.get_car_count():
				var local := train.get_car(car).global_transform.affine_inverse() * heroes[index].global_position
				if absf(local.x) < train.get_car_length(car) * 0.5 - 0.1 and absf(local.z) < train.settings.width * 0.5 - 0.2 and local.y < 2.0:
					inside += 1
	note("steps spent inside a car: %d, and the biggest push in one step is %.0f cm" % [inside, worst_step * 100.0])
	check(inside == 0, "nobody is ever inside a car")
	check(worst_step < 0.6, "nobody is thrown")
	check(heroes[0].is_on_ground() and heroes[1].is_on_ground(), "everyone ends up standing on the ground")


func test_cross_every_bridge_and_get_off() -> void:
	_set_up()
	var goals := NTTrainTestGoals.new()
	var last := train.get_car_count() - 1
	var hero := add_hero(train.get_platform_transform(last).origin)
	await steps(20)
	for car in range(last, -1, -1):
		var tries := 0
		while tries < 400:
			var way := train.get_platform_transform(car).origin - hero.global_position
			if way.length() < 0.5:
				break
			hero.run_toward(way * 2.0)
			await steps()
			goals.update(hero)
			tries += 1
		check(hero.get_car_stood_on() == car, "the hero walks over the bridge to car %d" % car)
	check(goals.platforms.size() == train.get_car_count(), "every platform counts as walked on")

	# Run off the open side, catch the train again and climb back on.
	while hero.get_car_stood_on() >= 0:
		hero.run_toward(train.get_car(0).global_basis.z)
		await steps()
	await steps(60)
	goals.update(hero)
	check(hero.is_on_ground(), "running off the side ends on the ground")
	for step in 1200:
		if goals.is_done():
			break
		if hero.get_available_action() == NTHero.Action.CLIMB_UP:
			hero.use_action()
		elif not hero.is_climbing():
			hero.run_toward(train.get_ladder_point(NTLadder.new(last, true), 0.0, 0.6) - hero.global_position)
		await steps()
		goals.update(hero)
	check(goals.is_done(), "leaving the moving train and getting back on finishes the test list")


func test_use_things_before_ladders() -> void:
	_set_up()
	var thing := UsableThing.new()
	thing.add_to_group("usable")
	add(thing)
	var ladder := NTLadder.new(1, true)
	var hero := add_hero(train.get_ladder_point(ladder, 3.0, -0.6))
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


class UsableThing extends Node:
	var used_by: NTHero

	func can_use(_hero: NTHero) -> bool:
		return true

	func use(hero: NTHero) -> void:
		used_by = hero

	func get_use_text() -> String:
		return "Test"
