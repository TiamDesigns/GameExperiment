extends SceneTree
## Saves a picture of each style. Needs a screen or xvfb. Add --fixed-fps 8 for style 0, so its smoke has over four seconds to rise.
## godot --resolution 1600x1168 -s style_test/tools/take_pictures.gd -- <folder> <styles, such as 0,1,2> <picture, game or both>

func _init() -> void:
	_run()

func _run() -> void:
	await process_frame
	var args := OS.get_cmdline_user_args()
	var test: Node3D = (load("res://style_test/style_test.tscn") as PackedScene).instantiate()
	test.style = int(args[1].split(",")[0])
	test.game_camera = args[2] == "game"
	root.add_child(test)
	for which in args[1].split(","):
		for view in (["picture", "game"] if args[2] == "both" else [args[2]]):
			test.game_camera = view == "game"
			test.show_style(int(which))
			# Today's look uses particle smoke, which needs time to rise. The others are ready at once.
			for i in (36 if which == "0" else 5):
				await process_frame
			root.get_texture().get_image().save_png("%s/%s_%s.png" % [args[0], which, view])
	quit()
