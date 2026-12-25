extends NTTest


func test_every_car_stays_on_the_curve() -> void:
	var track := add_track()
	var train := add_train(track)
	train.set_physics_process(false)
	var worst_offset := 0.0
	var worst_step := 0.0
	var worst_angle := 0.0
	var left := 0.0
	var right := 0.0
	for frame in ceili(track.get_length() / (train.settings.speed * STEP)):
		var before: Array[Transform3D] = []
		for car in train.get_car_count():
			before.append(train.get_car(car).global_transform)
		train.advance(STEP)
		for car in train.get_car_count():
			var now := train.get_car(car).global_transform
			# Measure against the track itself, independently of how the train placed the car.
			var middle := (train.get_wheel_distance(car, true) + train.get_wheel_distance(car, false)) * 0.5
			var along := track.get_point_at(middle + 0.05) - track.get_point_at(middle - 0.05)
			worst_offset = maxf(worst_offset, now.origin.distance_to(track.get_point_at(middle)))
			worst_step = maxf(worst_step, now.origin.distance_to(before[car].origin))
			worst_angle = maxf(worst_angle, rad_to_deg(now.basis.x.angle_to(along)))
		var turn := rad_to_deg(before[0].basis.x.signed_angle_to(train.get_car(0).global_basis.x, Vector3.UP))
		if turn > 0.0:
			left += turn
		else:
			right -= turn
	note("one lap of %.0f m: furthest from the line %.0f cm, worst angle %.1f degrees, biggest step %.1f cm" % [track.get_length(), worst_offset * 100.0, worst_angle, worst_step * 100.0])
	check(train.get_car_count() == 4, "there is an engine and three carriages")
	check(worst_offset < 0.75, "every car stays within 75 cm of the line")
	check(worst_angle < 10.0, "every car faces along the track")
	check(worst_step < 2.0 * train.settings.speed * STEP, "no car jumps, even where the loop closes")
	check(left > 90.0 and right > 90.0, "the track bends both ways")


func test_settings_decide_the_cars() -> void:
	var track := add_track()
	track.set_track_points([Vector3.ZERO, Vector3(100.0, 0.0, 0.0)], false)
	var settings := NTTrainSettings.new()
	settings.carriage_count = 5
	settings.engine_length = 7.0
	settings.carriage_length = 4.0
	settings.gap = 0.5
	var train := add_train(track, settings)
	check(train.get_car_count() == 6, "the settings decide how many cars there are")
	for car in range(1, train.get_car_count()):
		var spacing := train.get_car(car - 1).global_position.distance_to(train.get_car(car).global_position)
		check(absf(spacing - (6.0 if car == 1 else 4.5)) < 0.01, "there is one gap in front of car %d" % car)


func test_wide_cars_never_touch() -> void:
	var track := add_track()
	var train := add_train(track)
	train.set_physics_process(false)
	var least := INF
	for frame in ceili(track.get_length() / (train.settings.speed * STEP)):
		train.advance(STEP)
		for car in range(1, train.get_car_count()):
			least = minf(least, minf(_space_between(train, car, car - 1), _space_between(train, car - 1, car)))
	note("the platforms stay at least %.0f cm apart" % (least * 100.0))
	check(least > 0.1, "wide platforms never touch on the test track")


func test_stops_when_the_track_runs_out() -> void:
	var track := add_track()
	track.set_track_points([Vector3.ZERO, Vector3(60.0, 0.0, 0.0)], false)
	var train := add_train(track)
	train.set_physics_process(false)
	var start := train.front_distance
	check(not train.is_stopped(), "the train starts with track ahead of it")
	train.advance(1.0)
	check(absf(train.front_distance - start - train.settings.speed) < 0.001, "one second moves the train by its speed")
	var hardest := 0.0
	for step in 1200:
		var speed := train.get_speed()
		train.advance(STEP)
		hardest = maxf(hardest, (speed - train.get_speed()) / STEP)
	note("the hardest braking is %.1f m/s for every second" % hardest)
	check(train.is_stopped() and train.get_speed() == 0.0, "the train stops")
	check(absf(train.front_distance - track.get_length()) < 0.001, "its nose is at the end of the track")


func test_runs_on_when_the_track_grows() -> void:
	var curve := Curve3D.new()
	curve.add_point(Vector3.ZERO)
	curve.add_point(Vector3(60.0, 0.0, 0.0))
	var track := add_track()
	track.use_curve(curve)
	var train := add_train(track)
	train.set_physics_process(false)
	for step in 1200:
		train.advance(STEP)
	check(train.is_stopped(), "the train waits at the end of the laid track")
	var car := train.get_car(3).global_position
	curve.add_point(Vector3(160.0, 0.0, 0.0))
	track.refresh()
	train.advance(STEP)
	check(train.get_car(3).global_position.distance_to(car) < 0.1, "laying track doesn't move the cars")
	for step in 300:
		train.advance(STEP)
	check(train.front_distance > 70.0, "the train runs on when more track is laid")


func test_waits_without_a_track() -> void:
	var train := add_train(null)
	train.advance(1.0)
	check(train.is_stopped(), "a train without a track is stopped")


func test_another_drive_can_move_it() -> void:
	var train := add_train(add_track())
	train.set_physics_process(false)
	train.drive = NTTrainDrive.new(0.0)
	var start := train.front_distance
	train.advance(1.0)
	check(train.front_distance == start and train.get_speed() == 0.0, "a drive without speed keeps the train still")
	train.drive.speed = 2.0
	train.advance(1.0)
	check(absf(train.front_distance - start - 2.0) < 0.001, "a new speed moves it")


## How far the corners of one platform stay clear of the end of the next one. Below zero, they overlap.
func _space_between(train: NTTrain, car: int, other: int) -> float:
	var toward := -1.0 if other > car else 1.0
	var least := INF
	for side: float in [-0.5, 0.5]:
		var corner := train.get_car(car).global_transform * Vector3(toward * train.get_car_length(car) * 0.5, 0.0, side * train.settings.width)
		var seen := train.get_car(other).global_transform.affine_inverse() * corner
		least = minf(least, -toward * seen.x - train.get_car_length(other) * 0.5)
	return least
