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
	check(train.get_car_count() == 5, "there is an engine and four carriages")
	check(worst_offset < 0.4, "every car stays within 40 cm of the line")
	check(worst_angle < 10.0, "every car faces along the track")
	check(worst_step < 2.0 * train.settings.speed * STEP, "no car jumps, even where the loop closes")
	check(left > 45.0 and right > 45.0, "the track bends both ways")


func test_settings_decide_the_cars() -> void:
	var track := add_track()
	track.set_track_points([Vector3.ZERO, Vector3(150.0, 0.0, 0.0)], false)
	var settings := NTTrainSettings.new()
	settings.carriage_count = 6
	var train := add_train(track, settings)
	check(train.get_car_count() == 7, "the settings decide how many cars there are")
	for car in range(1, train.get_car_count()):
		var spacing := train.get_car(car - 1).global_position.distance_to(train.get_car(car).global_position)
		check(absf(spacing - 16.8) < 0.01, "there is one gap in front of car %d" % car)


func test_model_has_the_sizes_the_code_uses() -> void:
	var track := add_track()
	track.set_track_points([Vector3.ZERO, Vector3(100.0, 0.0, 0.0)], false)
	var train := add_train(track)
	var least := INF
	var most := -INF
	var widest := 0.0
	for part in train.find_children("*", "MeshInstance3D", true, false):
		var box := (part as MeshInstance3D).global_transform * (part as MeshInstance3D).get_aabb()
		# The spirit light lies flat on the ground around the train.
		if box.size.y < 0.05:
			continue
		least = minf(least, box.position.x)
		most = maxf(most, box.end.x)
		widest = maxf(widest, maxf(-box.position.z, box.end.z))
	note("the train is %.1f m long and %.1f m wide" % [most - least, widest * 2.0])
	check(absf(most - train.front_distance) < 0.1, "the tip of the prow is where the train says it is")
	check(absf(most - least - train.get_train_length()) < 0.5, "the model is as long as the train says it is")
	for car in train.get_car_count():
		var deck := _find_floor(train, train.get_platform_transform(car) * Vector3(4.0, 1.0, 3.0))
		check(absf(deck - train.settings.platform_height) < 0.1, "the deck of car %d is as high as the settings say" % car)


func test_cars_never_touch_in_a_sharp_bend() -> void:
	# A full circle with the smallest radius that the track promises, and the test loop.
	var circle := PackedVector3Array()
	for index in 72:
		circle.append(Vector3(cos(TAU * index / 72.0), 0.0, sin(TAU * index / 72.0)) * NTTrack.SMALLEST_RADIUS)
	for line: PackedVector3Array in [circle, NTTrack.make_test_loop()]:
		var track := add_track()
		track.set_track_points(line, true)
		var train := add_train(track)
		train.set_physics_process(false)
		var least := INF
		for frame in ceili(track.get_length() / 0.5):
			train.drive = NTTrainDrive.new(0.5 / STEP)
			train.advance(STEP)
			for car in range(1, train.get_car_count()):
				least = minf(least, _space_between(train, car))
		note("the hulls stay at least %.0f cm apart on a line of %.0f m" % [least * 100.0, track.get_length()])
		check(least > 0.0, "the cars never touch")


func test_wheels_stay_on_the_rails() -> void:
	var track := add_track()
	var train := add_train(track)
	train.set_physics_process(false)
	var worst := 0.0
	for frame in 200:
		train.drive = NTTrainDrive.new(3.0 / STEP)
		train.advance(STEP)
		for wheels in train._wheels:
			# Every wheel set should be on one of the two sets of tracks, measured straight across from the line.
			var closest := track._curve.get_closest_point(wheels.global_position)
			var across := Vector2(wheels.global_position.x - closest.x, wheels.global_position.z - closest.z).length()
			worst = maxf(worst, absf(across - NTTrack.TRACK_OFFSET))
	note("the wheels are at most %.1f cm beside the middle of their track" % (worst * 100.0))
	check(train._wheels.size() == 40, "every car has eight sets of wheels")
	check(worst < 0.05, "the wheels stay on the rails in every bend")


func test_climbs_and_rolls_back_down_a_hill() -> void:
	var track := add_track()
	track.set_track_points(make_hill(), false)
	var train := add_train(track)
	train.set_physics_process(false)
	check(absf(train.get_slope()) < 0.001, "the start is level")
	train.drive.speed = 10.0
	var steepest := 0.0
	while train.front_distance < 260.0:
		train.advance(STEP)
		steepest = maxf(steepest, train.drive.slope)
	note("the whole train was on a slope of up to %.0f%%" % (steepest * 100.0))
	check(steepest > 0.09 and steepest < 0.11, "the drive hears how steep the track is")
	check(train.get_car(0).global_position.y > 5.0, "the engine is up on the hill")
	check(train.get_car(0).global_basis.y.y > 0.99, "the cars tilt with the track and stay upright")
	var drive := RollingDrive.new()
	train.drive = drive
	train.advance(1.0)
	check(absf(train.front_distance - 257.0) < 3.1 and train.get_speed() == -3.0, "a drive below zero rolls the train back")
	for step in 6000:
		train.advance(STEP)
	check(absf(train.front_distance - train.get_train_length()) < 0.001, "it stops with its last car at the start of the track")
	check(train.get_speed() == 0.0 and drive.stops > 0 and drive.track_behind == 0.0, "the drive hears that the train can't roll further")
	train.drive = NTTrainDrive.new(4.0)
	train.advance(1.0)
	check(train.front_distance > train.get_train_length() + 3.9, "it can drive forward again")


func test_stops_when_the_track_runs_out() -> void:
	var track := add_track()
	track.set_track_points([Vector3.ZERO, Vector3(100.0, 0.0, 0.0)], false)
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
	curve.add_point(Vector3(100.0, 0.0, 0.0))
	var track := add_track()
	track.use_curve(curve)
	var train := add_train(track)
	train.set_physics_process(false)
	for step in 1200:
		train.advance(STEP)
	check(train.is_stopped(), "the train waits at the end of the laid track")
	var car := train.get_car(3).global_position
	curve.add_point(Vector3(200.0, 0.0, 0.0))
	track.refresh()
	train.advance(STEP)
	check(train.get_car(3).global_position.distance_to(car) < 0.1, "laying track doesn't move the cars")
	for step in 300:
		train.advance(STEP)
	check(train.front_distance > 110.0, "the train runs on when more track is laid")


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


## How far the hull of a car stays clear of the car in front, seen from above at its widest height.
func _space_between(train: NTTrain, car: int) -> float:
	var least := INF
	var hulls: Array[PackedVector2Array] = []
	for index: int in [car, car - 1]:
		var hull := PackedVector2Array()
		for corner: Vector2 in [Vector2(8.0, -1.5), Vector2(8.0, 1.5), Vector2(6.63, 6.6), Vector2(-6.63, 6.6), Vector2(-8.0, 1.5), Vector2(-8.0, -1.5), Vector2(-6.63, -6.6), Vector2(6.63, -6.6)]:
			var point := train.get_car(index).global_transform * Vector3(corner.x, 0.0, corner.y)
			hull.append(Vector2(point.x, point.z))
		hulls.append(hull)
	if not Geometry2D.intersect_polygons(hulls[0], hulls[1]).is_empty():
		return -1.0
	for a in 8:
		for b in 8:
			var points := Geometry2D.get_closest_points_between_segments(hulls[0][a], hulls[0][(a + 1) % 8], hulls[1][b], hulls[1][(b + 1) % 8])
			least = minf(least, points[0].distance_to(points[1]))
	return least


## Returns the height of the highest collision below a point.
func _find_floor(train: NTTrain, from: Vector3) -> float:
	var highest := -INF
	for shape in train.find_children("*", "CollisionShape3D", true, false):
		var solid := (shape as CollisionShape3D).shape
		if not solid is ConvexPolygonShape3D:
			continue
		var box := AABB()
		var points := (solid as ConvexPolygonShape3D).points
		for index in points.size():
			var point := (shape as CollisionShape3D).global_transform * points[index]
			box = AABB(point, Vector3.ZERO) if index == 0 else box.expand(point)
		if from.x > box.position.x and from.x < box.end.x and from.z > box.position.z and from.z < box.end.z:
			highest = maxf(highest, box.end.y)
	return highest


class RollingDrive extends NTTrainDrive:
	var stops := 0

	func advance(delta: float) -> float:
		return -3.0 * delta

	func get_speed() -> float:
		return -3.0

	func stop_moving() -> void:
		stops += 1
