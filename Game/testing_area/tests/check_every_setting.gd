extends SceneTree
## Moves every slider, switch and choice and measures how much of the picture changes. Needs a graphics card or a
## software renderer, so it isn't part of the normal tests. Name pages or settings to check only those:
##   godot --path Game --resolution 640x360 -s res://testing_area/tests/check_every_setting.gd -- Camera Lens

## Values that only show while moving. tests/test_testing_area.gd checks those by number.
const NEEDS_MOVEMENT: PackedStringArray = ["follow", "dead_zone", "look_ahead", "steady_jump", "see_speed", "others_walk", "run_speed",
	"acceleration", "turn_speed", "jump_speed", "gravity", "air_control", "climb_speed", "train_speed", "bob", "step_length", "rock", "lean", "squash", "time_scale"]
## Some values only matter together with others, or at a certain place.
const SETUP: Dictionary[String, Dictionary] = {
	"see_mode": {"place": 1}, "see_always": {"see_mode": 2}, "left_over": {"place": 1}, "hole_radius": {"place": 1}, "hole_softness": {"place": 1},
	"cut_height": {"place": 1, "see_mode": 2}, "cut_radius": {"place": 1, "see_mode": 2}, "shape": {"place": 1, "see_mode": 0},
	"shape_color": {"place": 1, "see_mode": 0, "shape": 1.0}, "shape_stripes": {"place": 1, "see_mode": 0, "shape": 1.0},
	"keep_size": {"fov": 30.0}, "aberration_start": {"aberration": 12.0}, "vignette_size": {"vignette": 1.0}, "focus_range": {"focus_blur": 0.2},
	"fog_top": {"fog_height": 0.4}, "fog_color": {"fog": 0.05}, "glow_from": {"glow": 2.0}, "self_light": {"distance": 6.0}, "ink_hero": {"distance": 6.0}, "tone": {"exposure": 1.5},
	"sky_color": {"down_angle": 10.0}, "show_train": {"place": 5},
}

const SETTLE_SECONDS := 0.8
## The hero drops to the floor after a jump to another place, and the camera follows softly.
const LANDING_SECONDS := 3.0

var _area: NTTestingArea


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var pages := OS.get_cmdline_user_args()
	_area = (load("res://testing_area/testing_area.tscn") as PackedScene).instantiate()
	root.add_child(_area)
	(_area.get_node("Interface") as CanvasLayer).visible = false
	var weak := 0
	var count := 0
	for item: Dictionary in _area.settings.items:
		if (not pages.is_empty() and not pages.has(item.page) and not pages.has(item.id)) or NEEDS_MOVEMENT.has(item.id):
			continue
		var setup: Dictionary = SETUP.get(item.id, {})
		_area.settings.reset()
		for id: String in setup:
			if id != "place":
				_area.settings.change(id, setup[id])
		_area.go_to(setup.get("place", 0))
		await create_timer(LANDING_SECONDS).timeout
		var before := await _picture(20 if setup.has("place") else 8)
		# The same picture twice shows how much changes by itself.
		var again := await _picture(3)
		var noise := _difference(before, again)
		before = again
		var most := 0.0
		for value: Variant in _values_to_try(item):
			_area.settings.change(item.id, value)
			most = maxf(most, _difference(before, await _picture(6 if setup.has("place") else 3)))
		count += 1
		var passed := most > maxf(0.02, noise * 2.0)
		weak += int(not passed)
		print("%s  %-22s %-30s changes %6.2f%% of the picture, by itself %.2f%%" % ["ok  " if passed else "WEAK", item.id, item.label, most, noise])
	print("%d checked, %d without a visible effect" % [count, weak])
	quit(1 if weak > 0 else 0)


func _values_to_try(item: Dictionary) -> Array:
	match item.kind:
		"switch":
			return [not item.start]
		"choice":
			# The first options differ most. 8x smoothing looks like 4x on many graphics cards.
			return [0 if item.start > 0 else 1]
		"color":
			return [Color.RED]
	return [item.low, item.high]


## Gives the walls time to open. The first frames after a change can still show the old picture.
func _picture(frames: int) -> Image:
	_area.settings.values.see_speed = 30.0
	for i: int in frames:
		await process_frame
	# A fast graphics card draws those frames before the hero has landed and the walls have opened.
	await create_timer(SETTLE_SECONDS).timeout
	await RenderingServer.frame_post_draw
	return root.get_texture().get_image()


## Share of pixels that changed clearly, in percent.
func _difference(a: Image, b: Image) -> float:
	var one := a.get_data()
	var two := b.get_data()
	@warning_ignore("integer_division")
	var step := one.size() / (a.get_width() * a.get_height())
	var changed := 0
	for i: int in range(0, one.size(), step):
		if absi(one[i] - two[i]) + absi(one[i + 1] - two[i + 1]) + absi(one[i + 2] - two[i + 2]) > 12:
			changed += 1
	return 100.0 * changed / (a.get_width() * a.get_height())
