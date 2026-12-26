extends SceneTree
## Measures frames per second at every place and saves a picture of each. Run it on the PC you want to know about:
##   godot --path Game --resolution 1920x1080 -s res://testing_area/tests/measure_speed.gd -- FOLDER_FOR_PICTURES

const SECONDS := 4.0


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	var folder := OS.get_cmdline_user_args()[0] if not OS.get_cmdline_user_args().is_empty() else ""
	var area := (load("res://testing_area/testing_area.tscn") as PackedScene).instantiate() as NTTestingArea
	root.add_child(area)
	print("%s, %s" % [RenderingServer.get_video_adapter_name(), DisplayServer.window_get_size()])
	await _measure(area, 0, "start values", folder)
	for i: int in range(1, NTTestingArea.PLACES.size()):
		await _measure(area, i, "start values", folder)
	area.settings.change("others", 19)
	await _measure(area, 5, "20 heroes", folder)
	for look_name: String in NTTestSettings.look_names():
		area.settings.load_look(look_name)
		await _measure(area, 0, look_name, folder)
	area.settings.reset()
	area.settings.change("bounce", true)
	area.settings.change("fog_volume", 0.02)
	area.settings.change("corner_shade", 2.0)
	area.settings.change("focus_blur", 0.1)
	await _measure(area, 0, "all heavy effects", folder)
	quit()


func _measure(area: NTTestingArea, place: int, title: String, folder: String) -> void:
	area.go_to(place)
	# The first second loads shaders and lets the walls open.
	await create_timer(1.0).timeout
	var worst := 0.0
	var frames := 0
	var start := Time.get_ticks_usec()
	var last := start
	while Time.get_ticks_usec() - start < SECONDS * 1000000.0:
		await process_frame
		var now := Time.get_ticks_usec()
		worst = maxf(worst, (now - last) / 1000.0)
		last = now
		frames += 1
	var place_name: String = NTTestingArea.PLACES[place].name
	print("%-14s %-24s %5.0f frames per second, slowest frame %.1f ms" % [place_name, title, frames * 1000000.0 / (last - start), worst])
	if folder != "":
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg(folder.path_join(("%s - %s.jpg" % [place_name, title]).validate_filename()), 0.85)
