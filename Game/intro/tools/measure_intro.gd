extends SceneTree
## Measures frames per second at the title, in the flight and at the heroes.
##
## godot --path Game --resolution 1920x1080 --disable-vsync -s res://intro/tools/measure_intro.gd

const SECONDS := 5.0


func _initialize() -> void:
	_measure.call_deferred()


func _measure() -> void:
	var before := Time.get_ticks_msec()
	var intro := (load("res://intro/intro.tscn") as PackedScene).instantiate() as NTIntro
	intro.goes_on = false
	root.add_child(intro)
	print("loading: %d ms" % (Time.get_ticks_msec() - before))
	var camera := intro.get_node("Camera") as NTIntroCamera
	for place: Array in [["title", 0.0], ["top of the wall", 0.29], ["at the opening", 0.62], ["heroes", 1.0]]:
		camera.way = place[1]
		await create_timer(1.0).timeout
		var times: Array[float] = []
		var last := Time.get_ticks_usec()
		var end := last + int(SECONDS * 1000000.0)
		while last < end:
			await process_frame
			var now := Time.get_ticks_usec()
			times.append((now - last) / 1000.0)
			last = now
		times.sort()
		print("%s: %.0f frames per second, slowest 1%% take %.1f ms, %d draw calls" % [place[0], times.size() / SECONDS, times[int(times.size() * 0.99)], RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)])
	print("%s, %s" % [RenderingServer.get_video_adapter_name(), root.size])
	quit()
