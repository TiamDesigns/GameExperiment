extends NTTest
## Checks the parts of the testing area that need no picture: places, movement values, the camera and saved looks.

var area: NTTestingArea


func _open() -> void:
	area = add((load("res://testing_area/testing_area.tscn") as PackedScene).instantiate()) as NTTestingArea
	await steps(5)


func test_every_place_has_a_floor() -> void:
	await _open()
	for i: int in NTTestingArea.PLACES.size():
		area.go_to(i)
		await steps(60)
		var height := area.hero.global_position.y
		var should: float = maxf(NTTestingArea.PLACES[i].at.y, 0.5)
		check(area.hero.is_standing(), "the hero stands at %s" % NTTestingArea.PLACES[i].name)
		check(height > should - 1.5 and height < 8.0, "%s is at the right height, not %.2f m" % [NTTestingArea.PLACES[i].name, height])


func test_camera_jumps_with_the_hero() -> void:
	await _open()
	await steps(60)
	# Keys arrive between physics steps, when the hero's smoothed position is still the old one.
	await root.get_tree().process_frame
	await root.get_tree().process_frame
	area.go_to(1)
	await root.get_tree().process_frame
	var offsets: Array[Vector3] = []
	for i: int in 400:
		await root.get_tree().process_frame
		offsets.append(area.camera.global_position - area.hero.global_position)
	var worst := 0.0
	for offset: Vector3 in offsets:
		var off := offset - offsets[-1]
		worst = maxf(worst, Vector2(off.x, off.z).length())
	note("at most %.3f m from its place" % worst)
	check(worst < 0.05, "the camera doesn't glide over from the old place")


func test_walls_are_noticed() -> void:
	await _open()
	for place: Array in [[0, false], [1, true], [2, true], [3, true], [5, false], [7, true]]:
		area.go_to(place[0])
		await steps(40)
		check(area.is_hidden == place[1], "%s: hidden is %s" % [NTTestingArea.PLACES[place[0]].name, place[1]])


func test_camera_moves_in_front_of_the_wall() -> void:
	await _open()
	area.settings.change("see_mode", 4)
	area.go_to(1)
	await steps(120)
	var distance := area.camera.global_position.distance_to(area.hero.global_position)
	note("%.1f m instead of 25 m" % distance)
	check(distance < 20.0, "the camera came closer")


func test_movement_sliders_reach_the_hero() -> void:
	await _open()
	area.go_to(6)
	await steps(40)
	var speeds: Array[float] = []
	for speed: float in [3.0, 9.0]:
		area.settings.change("run_speed", speed)
		for i: int in 25:
			area.hero.run_toward(Vector3.BACK)
			await steps()
		speeds.append(area.hero.get_run_speed())
		await steps(30)
	check(absf(speeds[0] - 3.0) < 0.1 and absf(speeds[1] - 9.0) < 0.1, "running speed follows the slider: %s" % [speeds])
	var heights: Array[float] = []
	for strength: float in [4.2, 8.0]:
		area.settings.change("jump_speed", strength)
		var floor_height := area.hero.global_position.y
		var top := 0.0
		area.hero.jump_or_let_go()
		for i: int in 90:
			await steps()
			top = maxf(top, area.hero.global_position.y - floor_height)
		heights.append(top)
	note("jumps reach %.2f m and %.2f m" % heights)
	check(absf(heights[0] - 0.64) < 0.1 and absf(heights[1] - 2.34) < 0.2, "jump height follows the slider: %s" % [heights])


func test_follow_values_change_how_far_the_camera_trails() -> void:
	await _open()
	var trails: Array[float] = []
	for values: Dictionary in [{"follow": 2.0}, {"follow": 20.0}, {"follow": 20.0, "dead_zone": 4.0}, {"follow": 20.0, "look_ahead": 4.0}]:
		area.settings.reset()
		for id: String in values:
			area.settings.change(id, values[id])
		area.go_to(6)
		await steps(20)
		for i: int in 60:
			area.hero.run_toward(Vector3.LEFT)
			await steps()
		trails.append(area.camera.global_position.x - area.hero.global_position.x)
	note("slow %.2f, fast %.2f, free space %.2f, look ahead %.2f m" % trails)
	check(trails[0] > trails[1] + 1.0, "a slower camera trails further")
	check(trails[2] > trails[1] + 3.0, "free walking space holds the camera back")
	check(trails[3] < trails[1] - 1.0, "looking ahead moves the camera in front")


func test_hero_rides_the_moving_train() -> void:
	await _open()
	area.settings.change("train_speed", 8.0)
	area.go_to(8)
	await steps(60)
	var start := area.hero.global_position
	await steps(120)
	var moved := area.hero.global_position.distance_to(start)
	note("carried %.1f m in 2 seconds" % moved)
	check(area.hero.is_standing() and moved > 13.0, "the hero is carried along")


func test_the_walls_of_both_trains_can_open() -> void:
	await _open()
	check(area.look.train_paint.size() > 0, "the train has paint that can open")
	for train: NTTrain in [area.get_node("ParkedTrain"), area.get_node("MovingTrain")]:
		for node: Node in train.find_children("*", "MeshInstance3D", true, false):
			var mesh_node := node as MeshInstance3D
			for surface: int in mesh_node.mesh.get_surface_count():
				var paint := mesh_node.get_active_material(surface) as ShaderMaterial
				check(paint == null or paint.shader != NTTestLook.TRAIN_PAINT, "%s of %s can open" % [mesh_node.name, train.name])
	area.go_to(7)
	area.settings.change("see_mode", 3)
	await steps(60)
	check(area._faded.keys().any(func(model: Node3D) -> bool: return model.get_parent() == area.get_node("ParkedTrain")), "the car in front of the hero fades")


func test_hero_can_climb_the_parked_train() -> void:
	await _open()
	var train := area.get_node("ParkedTrain") as NTTrain
	area.go_to(5)
	area.hero.global_position = train.get_ladder_point(NTLadder.new(0, true, true), -NTTrain.RAIL_ABOVE_GROUND + 0.02, 0.6)
	area.hero.velocity = Vector3.ZERO
	await steps(20)
	check(area.hero.train == train, "the hero knows the parked train")
	area.hero.use_action()
	await steps(20)
	check(area.hero.is_climbing(), "the hero climbs its ladder")
	check(train.get_speed() == 0.0, "the train stands still")


func test_free_camera_takes_the_keys() -> void:
	await _open()
	area.camera.set_free(true)
	await steps(3)
	check(not area.hero.controls_enabled, "the hero lets go of the keys")
	area.go_to(0)
	await steps(3)
	check(not area.camera.is_free and area.hero.controls_enabled, "going somewhere gives them back")


func test_looks_save_and_load() -> void:
	await _open()
	area.settings.change("distance", 31.5)
	area.settings.change("fog_color", Color("336699"))
	area.settings.change("hero", 2)
	var text := area.settings.to_text()
	area.settings.reset()
	check(area.settings.from_text(text) and area.settings.to_text() == text, "a copied look comes back the same")
	check(not area.settings.from_text("hello") and area.settings.to_text() == text, "other text changes nothing")
	area.settings.reset()
	check(area.settings.to_text() == "{}", "start values leave nothing changed")
	for look_name: String in NTTestSettings.look_names():
		var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(NTTestSettings.LOOK_FOLDER.path_join(look_name + ".json")))
		for id: String in data:
			check(not area.settings.item(id).is_empty(), "%s uses a real setting: %s" % [look_name, id])
		check(area.settings.load_look(look_name), "%s loads" % look_name)


func test_others_come_and_go() -> void:
	await _open()
	area.settings.change("others", 19)
	await steps(30)
	check(root.get_tree().get_nodes_in_group("hero").size() == 20, "20 heroes stand together")
	area.settings.change("others", 0)
	await steps(2)
	check(root.get_tree().get_nodes_in_group("hero").size() == 1, "and leave again")


func _press(key: Key) -> void:
	var event := InputEventKey.new()
	event.physical_keycode = key
	event.keycode = key
	event.pressed = true
	root.get_viewport().push_input(event)
	await steps(2)


func test_keys_and_mouse_do_what_the_screen_says() -> void:
	await _open()
	await _press(KEY_F)
	check(area.camera.is_free, "F starts the free camera")
	await _press(KEY_F)
	check(not area.camera.is_free, "F again goes back")
	var hero_before: int = area.settings.values.hero
	await _press(KEY_BRACKETRIGHT)
	var count := (area.settings.item("hero").options as PackedStringArray).size()
	check(int(area.settings.values.hero) == (hero_before + 1) % count, "] goes to the next hero of %d" % count)
	await _press(KEY_H)
	check(not area.panel.visible, "H hides the panel")
	await _press(KEY_H)
	await _press(KEY_7)
	check(area.hero.global_position.distance_to(NTTestingArea.PLACES[6].at) < 1.5, "7 goes to the jump course")

	await _press(KEY_C)
	area.settings.change("distance", 40.0)
	await _press(KEY_C)
	check(area.settings.number("distance") == 25.0, "C goes back to the kept values")
	await _press(KEY_C)
	check(area.settings.number("distance") == 40.0, "C returns to the changed values")

	var wheel := InputEventMouseButton.new()
	wheel.button_index = MOUSE_BUTTON_WHEEL_UP
	wheel.pressed = true
	wheel.position = Vector2(300, 400)
	root.get_viewport().push_input(wheel)
	await steps(2)
	check(area.settings.number("distance") < 40.0, "the wheel zooms in")


func test_typing_a_number_does_not_move_the_hero() -> void:
	await _open()
	await steps(40)
	var box := area.panel.find_children("*", "LineEdit", true, false)[0] as LineEdit
	box.grab_focus()
	await steps(3)
	check(not area.hero.controls_enabled, "the hero ignores keys while a number is typed")
	box.text = "42"
	box.text_submitted.emit("42")
	await steps(3)
	check(area.settings.number("distance") == 42.0, "the typed number is used")
	check(area.hero.controls_enabled, "the hero listens again")
