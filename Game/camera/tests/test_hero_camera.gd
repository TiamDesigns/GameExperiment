extends NTTest


func test_keeps_a_running_hero_near_the_middle() -> void:
	add_ground()
	add_train(add_track())
	var hero := add_hero(Vector3(70.0, 0.0, 0.0))
	var camera := add(preload("res://camera/hero_camera.tscn").instantiate()) as NTHeroCamera
	await steps(10)
	check(absf(camera.global_position.distance_to(hero.global_position + Vector3.UP * 0.9) - 25.0) < 0.1, "the camera is 25 m from the hero")
	var rotation := camera.global_rotation
	var worst := 0.0
	for step in 480:
		# Turn around every second, which is the hardest movement to follow.
		@warning_ignore("integer_division")
		hero.run_toward(Vector3.RIGHT if step / 60 % 2 == 0 else Vector3.BACK)
		await steps()
		var seen := camera.global_transform.affine_inverse() * (hero.global_position + Vector3.UP * 0.9)
		var half_width := tan(deg_to_rad(camera.fov * 0.5)) * -seen.z
		worst = maxf(worst, maxf(absf(seen.x) / half_width, absf(seen.y) / (half_width * 9.0 / 16.0)))
	note("the hero got at most %.0f%% of the way from the middle of the screen to its edge" % (worst * 100.0))
	check(worst < 0.25, "the hero stays near the middle")
	check(camera.global_rotation.is_equal_approx(rotation), "the camera never turns")


func test_zoom_stops_at_its_limits() -> void:
	add_hero(Vector3.ZERO)
	var camera := add(preload("res://camera/hero_camera.tscn").instantiate()) as NTHeroCamera
	camera.add_zoom_steps(20.0)
	check(is_equal_approx(camera.wanted_distance, camera.settings.closest_distance), "zooming in stops at the closest distance")
	camera.add_zoom_steps(-40.0)
	check(is_equal_approx(camera.wanted_distance, camera.settings.furthest_distance), "zooming out stops at the furthest distance")


func test_settings_change_the_view_while_running() -> void:
	add_hero(Vector3.ZERO)
	var camera := preload("res://camera/hero_camera.tscn").instantiate() as NTHeroCamera
	camera.settings = NTHeroCameraSettings.new()
	add(camera)
	camera.settings.field_of_view_degrees = 40.0
	camera.settings.down_angle_degrees = 70.0
	await steps(3)
	check(is_equal_approx(camera.fov, 40.0), "the field of view changes")
	check(absf(rad_to_deg(camera.global_rotation.x) + 70.0) < 0.1, "the angle changes")
