extends SceneTree
## Measures every frame while the train pulls into the town, then saves the numbers.
## Arguments after --: width height scale output_folder [seconds_per_run]
## Plays the 36 second arrival twice. The first run includes work Godot does only once, the second is the steady speed.
## Then it stands a hero in the station yard and measures 10 seconds from the 25 m game camera.

const SCENE := "res://train_look/scenes/town_arrival.tscn"
var _rows: PackedStringArray = ["part,seconds,frame_ms,gpu_ms,cpu_ms"]
var _summary := {}


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var a := OS.get_cmdline_user_args()
	var size := Vector2i(int(a[0]), int(a[1]))
	var scale := float(a[2])
	var folder: String = a[3]
	var length := float(a[4]) if a.size() > 4 else 36.0
	var label := "%dx%d_scale%.1f" % [size.x, size.y, scale]
	Engine.max_fps = 0
	root.borderless = true
	root.mode = Window.MODE_WINDOWED
	root.size = size
	root.position = DisplayServer.screen_get_position()
	root.scaling_3d_scale = scale
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	RenderingServer.viewport_set_measure_render_time(root.get_viewport_rid(), true)
	change_scene_to_file(SCENE)
	await process_frame
	await process_frame
	var town := current_scene
	for run: int in 2:
		town.set("_t", 0.0)
		await _measure("arrival_%d" % (run + 1), length)
		if run == 1:
			await _picture(folder.path_join(label + "_end.jpg"))
	town.set("_t", 12.0)
	await create_timer(0.2).timeout
	await _picture(folder.path_join(label + "_arriving.jpg"))
	town.set("_t", 40.0)
	town.set("film", false)
	(town.get_node("ArtCamera") as Camera3D).call("game_view")
	await create_timer(2.0).timeout
	await _measure("game_camera", 10.0 if length > 30.0 else length)
	await _picture(folder.path_join(label + "_game_camera.jpg"))
	var picture := Vector2(root.get_texture().get_image().get_size())
	_summary["setup"] = {
		"asked_size": str(size), "window_size": str(root.size), "picture_size": str(picture), "scale_3d": root.scaling_3d_scale,
		"rendered_3d_size": str(Vector2i((picture * root.scaling_3d_scale).round())), "msaa_3d": root.msaa_3d, "screen_aa": root.screen_space_aa,
		"screen_size": str(DisplayServer.screen_get_size()), "screen_refresh": DisplayServer.screen_get_refresh_rate(),
		"vsync_mode": DisplayServer.window_get_vsync_mode(), "graphics_card": RenderingServer.get_video_adapter_name(),
		"driver": RenderingServer.get_video_adapter_api_version(), "driver_info": str(OS.get_video_adapter_driver_info()),
		"processor": OS.get_processor_name(), "godot": Engine.get_version_info().string,
		"video_memory_mb": RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) / 1048576.0,
		"draw_calls": RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME),
		"triangles": RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME),
	}
	FileAccess.open(folder.path_join(label + ".json"), FileAccess.WRITE).store_string(JSON.stringify(_summary, "  "))
	FileAccess.open(folder.path_join(label + "_frames.csv"), FileAccess.WRITE).store_string("\n".join(_rows) + "\n")
	print("SPEED ", label, " ", JSON.stringify(_summary))
	quit()


func _picture(path: String) -> void:
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_jpg(path, 0.85)


func _measure(part: String, length: float) -> void:
	var view := root.get_viewport_rid()
	await process_frame
	var start := Time.get_ticks_usec()
	var last := start
	var times: Array[float] = []
	var gpu := 0.0
	var cpu := 0.0
	var per_second := {}
	while last - start < length * 1000000.0:
		await process_frame
		var now := Time.get_ticks_usec()
		var ms := (now - last) / 1000.0
		last = now
		var at := (now - start) / 1000000.0
		var frame_gpu := RenderingServer.viewport_get_measured_render_time_gpu(view)
		var frame_cpu := RenderingServer.viewport_get_measured_render_time_cpu(view)
		times.append(ms)
		gpu += frame_gpu
		cpu += frame_cpu
		per_second[int(at)] = per_second.get(int(at), 0) + 1
		_rows.append("%s,%.4f,%.3f,%.3f,%.3f" % [part, at, ms, frame_gpu, frame_cpu])
	var total := (last - start) / 1000.0
	per_second.erase(int((last - start) / 1000000.0))
	var slow := times.duplicate()
	slow.sort()
	slow.reverse()
	var worst_1 := slow.slice(0, maxi(1, slow.size() / 100))
	var sum: float = worst_1.reduce(func(x: float, y: float) -> float: return x + y, 0.0)
	_summary[part] = {
		"frames": times.size(), "average_fps": times.size() * 1000.0 / total, "slowest_1_percent_fps": worst_1.size() * 1000.0 / sum,
		"slowest_second_fps": per_second.values().min() if not per_second.is_empty() else 0,
		"slowest_second_at": per_second.find_key(per_second.values().min()) if not per_second.is_empty() else -1,
		"slowest_frame_ms": slow[0], "frames_over_16_7_ms": slow.filter(func(x: float) -> bool: return x > 16.7).size(),
		"average_gpu_ms": gpu / times.size(), "average_render_cpu_ms": cpu / times.size(),
	}
