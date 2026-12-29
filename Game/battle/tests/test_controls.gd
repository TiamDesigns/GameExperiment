extends SceneTree
## Tests the options, gamepad, mouse and swapping in a real figure, without pictures:
## godot --headless --fixed-fps 30 -s battle/tests/test_controls.gd

var _bad := 0
var _count := 0

func _init() -> void:
	_go.call_deferred()

func _is(what: String, got: Variant, want: Variant) -> void:
	_count += 1
	if got != want:
		_bad += 1
		print("FAIL ", what, ": got ", got, ", want ", want)

func _battle() -> NTBattle:
	return current_scene.get_node("Battle")

func _key(k: Key) -> void:
	for down: bool in [true, false]:
		var e := InputEventKey.new()
		e.physical_keycode = k
		e.pressed = down
		Input.parse_input_event(e)
	await create_timer(0.2).timeout

func _pad(b: JoyButton) -> void:
	for down: bool in [true, false]:
		var e := InputEventJoypadButton.new()
		e.button_index = b
		e.pressed = down
		Input.parse_input_event(e)
	await create_timer(0.2).timeout

func _menu() -> void:
	while _battle().hud.menu.is_empty():
		await process_frame
	await create_timer(0.3).timeout

func _go() -> void:
	change_scene_to_file("res://battle/scenes/battle_deck_day.tscn")
	await create_timer(0.5).timeout
	await _menu()
	var b := _battle()
	_is("The level's own camera is gone", root.find_child("ArtCamera", true, false), null)
	_is("The ink lines moved to the battle camera", b.camera.has_node("InkLines"), true)
	_is("Four heroes by default", b.rules.heroes.size(), 4)
	await _pad(JOY_BUTTON_DPAD_DOWN)
	_is("Gamepad moves the menu", b.hud.picked, 1)
	await _pad(JOY_BUTTON_A)
	_is("An action the hero can't pay for stays in the menu", b.hud.menu.is_empty(), false)
	await _pad(JOY_BUTTON_DPAD_UP)
	await _pad(JOY_BUTTON_A)
	_is("Gamepad confirms, then a target is marked", b.hud.marked.size(), 1)
	await _pad(JOY_BUTTON_B)
	_is("Gamepad goes back to the menu", b.hud.menu.is_empty(), false)
	b._on_clicked(0)
	await create_timer(0.2).timeout
	_is("A click picks an action", b.hud.marked.size(), 1)
	# Options, in the middle of a fight.
	await _key(KEY_P)
	_is("Party size goes from four to one", b.rules.heroes.size(), 1)
	await _key(KEY_N)
	_is("Enemy group", b.rules.enemies.size(), 2)
	await _menu()
	await _key(KEY_K)
	b.camera.show_shot("command", b._heroes[0], b._foe_mark)
	_is("Steady view", b.camera.shot_name(), "steady")
	await _key(KEY_L)
	_is("Chinese", b.tr("Battle.Hud.Parry"), "招架")
	await _key(KEY_TAB)
	_is("Test panel", b.hud.panel.size(), 8)
	await _key(KEY_B)
	await create_timer(0.5).timeout
	_is("Next arena", current_scene.scene_file_path.get_file(), "battle_deck_night.tscn")
	_is("Options are kept", [_battle().party.size(), _battle().camera.moves], [1, false])
	_figure()
	print("%d checks, %d failed" % [_count, _bad])
	quit(1 if _bad > 0 else 0)

## A small scene with an AnimationPlayer stands in for a finished character.
func _figure() -> void:
	var top := Node3D.new()
	var player := AnimationPlayer.new()
	top.add_child(player)
	player.owner = top
	var clips := AnimationLibrary.new()
	for n: String in ["idle", "windup", "hurt"]:
		var clip := Animation.new()
		clip.length = 2.0
		clips.add_animation(n, clip)
	player.add_animation_library("", clips)
	var scene := PackedScene.new()
	scene.pack(top)
	var path := "user://figure_test.tscn"
	ResourceSaver.save(scene, path)
	var a := NTBattleActor.new()
	root.add_child(a)
	a.setup({"figures": [path], "height": 1.8, "width": 0.8, "color": "ffffff", "weapon": 1.0})
	_is("The figure is used instead of the stand-in", a._model != null, true)
	a.play("windup", 0.5)
	_is("The windup clip is sped up to end on the hit", a._player.get_playing_speed(), 4.0)
	a.play("cheer")
	_is("A missing clip changes nothing", a._player.current_animation, "windup")
	top.free()
