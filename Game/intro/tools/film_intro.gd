extends SceneTree
## Plays the whole intro by itself with real key presses and saves pictures of it.
##
## godot --path Game --resolution 1920x1080 -s res://intro/tools/film_intro.gd -- FOLDER [still]
## With "still" it jumps through the flight, which is faster. Add --write-movie FILE.avi --fixed-fps 60 before -s for a clip.

var _folder := ""
var _intro: NTIntro
var _shots := 0


func _initialize() -> void:
	_play.call_deferred()


func _play() -> void:
	# An error would otherwise leave the window open for good.
	create_timer(80.0).timeout.connect(quit.bind(1))
	_folder = OS.get_cmdline_user_args()[0]
	var is_still := "still" in OS.get_cmdline_user_args()
	TranslationServer.set_locale("en")
	_intro = (load("res://intro/intro.tscn") as PackedScene).instantiate() as NTIntro
	_intro.goes_on = false
	root.add_child(_intro)
	current_scene = _intro
	await _wait(3.5)
	await _shoot("title")
	await _press("ui_accept")
	await _wait(1.5)
	await _shoot("menu")
	# Up from Begin to the players, right to co-op, then back down.
	await _press("ui_up")
	await _press("ui_right")
	await _press("ui_accept")
	await _wait(0.6)
	await _press("ui_down")
	await _wait(0.4)
	await _press("ui_accept")
	if is_still:
		var camera := _intro.get_node("Camera") as NTIntroCamera
		for step in 8:
			_intro._flight.pause()
			camera.way = 0.15 + step * 0.115
			await _wait(0.15)
			await _shoot("flight%d" % (step + 1))
		_intro._flight.play()
		_intro._flight.custom_step(20.0)
		await _wait(1.2)
	else:
		await _until(NTIntro.Part.HEROES)
		await _wait(1.5)
	await _shoot("row")
	await _press("ui_accept")
	await _wait(2.0)
	await _shoot("warrior")
	for hero: String in ["rogue", "mage", "priest"]:
		await _press("ui_right")
		await _wait(1.8)
		await _shoot(hero)
	await _press("ui_accept")
	await _wait(1.8)
	await _shoot("second_player")
	await _press("ui_right")
	await _press("ui_accept")
	await _wait(1.6)
	await _press("ui_accept")
	await _wait(1.8)
	await _shoot("ready")
	if is_still:
		TranslationServer.set_locale("zh")
		await _press("ui_cancel")
		await _wait(1.6)
		await _shoot("chinese_hero")
		await _press("ui_accept")
		await _wait(0.8)
	await _press("ui_accept")
	await _wait(4.5)
	await _shoot("depart")
	await _wait(1.6)
	await _shoot("out")
	await _wait(2.4)
	print("Chosen: %s, %d players, %s. Next: %s" % [NTRunChoice.current.difficulty, NTRunChoice.current.player_count, NTRunChoice.current.heroes, _intro.next_scene])
	quit()


func _press(action: String) -> void:
	for is_down: bool in [true, false]:
		var event := InputEventAction.new()
		event.action = action
		event.pressed = is_down
		Input.parse_input_event(event)
		await process_frame
		await process_frame


func _wait(seconds: float) -> void:
	await create_timer(seconds).timeout


func _until(part: NTIntro.Part) -> void:
	while _intro.part != part:
		await process_frame


func _shoot(title: String) -> void:
	_shots += 1
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("%s/%02d_%s.png" % [_folder, _shots, title])
