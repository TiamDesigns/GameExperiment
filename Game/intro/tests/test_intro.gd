extends NTTest
## Checks the choices of the intro, the turns of two players, going back, the text, and what the next scene gets.

const TEXT_FILE := "res://intro/text/intro_text.csv"


func test_solo_player_takes_one_hero() -> void:
	var pick := NTHeroPick.new(4, 1)
	check(not pick.take(), "nobody can be taken before being called forward")
	pick.move(1)
	check(pick.shown == 1, "right looks at the second hero")
	pick.move(-1)
	pick.move(-1)
	check(pick.shown == 3, "left goes around to the last hero")
	check(pick.call_forward(2), "a click calls a hero forward")
	pick.look_at_hero(0)
	check(pick.shown == 2, "the mouse doesn't change the hero who was called forward")
	check(pick.take() and pick.step == NTHeroPick.Step.READY and pick.taken == [2], "one hero is enough for one player")
	pick.move(1)
	check(pick.taken == [2] and pick.shown == 2 and not pick.call_forward(0), "nothing changes once everybody is ready")


func test_two_players_never_share_a_hero() -> void:
	for first in 4:
		var pick := NTHeroPick.new(4, 2)
		pick.call_forward(first)
		pick.take()
		check(pick.get_player() == 1 and pick.step == NTHeroPick.Step.LOOKING, "it is player 2's turn")
		check(pick.shown != first, "player 2 starts at a free hero")
		check(not pick.call_forward(first), "player 2 can't call the hero of player 1")
		pick.look_at_hero(first)
		check(pick.shown != first, "the mouse skips a taken hero")
		for direction: int in [1, -1]:
			for step in 9:
				pick.move(direction)
				check(pick.shown != first, "the keys skip a taken hero")
		pick.call_forward(pick.shown)
		pick.move(1)
		check(pick.shown != first and pick.take(), "player 2 takes another hero")
		check(pick.step == NTHeroPick.Step.READY and pick.taken.size() == 2 and pick.taken[0] != pick.taken[1], "there are two different heroes")


func test_back_undoes_one_step_at_a_time() -> void:
	var pick := NTHeroPick.new(4, 2)
	pick.call_forward(1)
	pick.take()
	pick.call_forward(3)
	pick.take()
	check(pick.go_back() and pick.step == NTHeroPick.Step.CALLED and pick.shown == 3 and pick.taken == [1], "player 2 chooses again")
	check(pick.go_back() and pick.step == NTHeroPick.Step.LOOKING and pick.get_player() == 1, "player 2 looks along the row")
	check(pick.go_back() and pick.step == NTHeroPick.Step.CALLED and pick.shown == 1 and pick.taken.is_empty(), "player 1 chooses again")
	check(pick.go_back() and not pick.go_back(), "then there is nothing left to undo")


func test_settings_are_complete() -> void:
	var last_fog := 0.0
	for id in NTIntroSettings.get_difficulty_ids():
		var run := NTRunChoice.new()
		run.difficulty = id
		check(run.get_fog_speed() > last_fog and run.get_enemy_strength() > 0.0 and run.get_fuel() > 0.0, "%s has its numbers and is harder than the one before" % id)
		last_fog = run.get_fog_speed()
	check(NTIntroSettings.get_difficulty(NTRunChoice.new().difficulty)["fog_speed"] == 1.0, "a scene without the intro gets the normal numbers")
	check(NTIntroSettings.get_hero_ids() == ["warrior", "rogue", "mage", "priest"], "there are four heroes")
	check(ResourceLoader.exists(NTIntroSettings.get_next_scene()), "the next scene exists")
	note("next scene: %s" % NTIntroSettings.get_next_scene())


func test_every_word_has_both_languages() -> void:
	NTIntroText.load_words()
	var english := load("res://intro/text/intro_text.en.translation") as Translation
	var chinese := load("res://intro/text/intro_text.zh.translation") as Translation
	var file := FileAccess.open(TEXT_FILE, FileAccess.READ)
	file.get_csv_line()
	var keys: Array[String] = []
	while not file.eof_reached():
		var row := file.get_csv_line()
		if row.size() < 3:
			continue
		keys.append(row[0])
		check(row[1] != "" and row[2] != "", "%s is written in both languages" % row[0])
		check(english.get_message(row[0]) == row[1] and chinese.get_message(row[0]) == row[2], "%s is imported" % row[0])
	for id in NTIntroSettings.get_hero_ids():
		for word: String in ["Name", "Title", "Quote", "Good", "Bad", "Resource"]:
			check("Intro.Hero.%s.%s" % [id.capitalize(), word] in keys, "%s has a %s" % [id, word])
	for id in NTIntroSettings.get_difficulty_ids():
		check("Intro.Difficulty.%s.Line" % id.capitalize() in keys, "%s says what it changes" % id)


func test_co_op_from_title_to_departure() -> void:
	var intro := await _open()
	await _press(intro, "ui_accept")
	check(intro.part == NTIntro.Part.MENU, "any key opens the menu")
	await _press(intro, "ui_up")
	await _press(intro, "ui_right")
	await _press(intro, "ui_accept")
	check(intro.choice.player_count == 2, "the keys choose two players")
	await _click_button(intro, "Intro.Difficulty.Endless")
	check(intro.choice.difficulty == "endless", "a click chooses the difficulty")
	await _click_button(intro, "Intro.Menu.Begin")
	await _land(intro)
	check(intro.part == NTIntro.Part.HEROES, "Begin flies down to the heroes")

	await _click_hero(intro, 2)
	check(intro.pick.step == NTHeroPick.Step.CALLED and intro.pick.shown == 2, "a click calls the Mage forward")
	await _press(intro, "ui_accept")
	check(intro.pick.taken == [2] and intro.pick.get_player() == 1, "player 1 has the Mage")
	await _press(intro, "move_right")
	var second := intro.pick.shown
	await _press(intro, "ui_accept")
	await _press(intro, "ui_accept")
	check(intro.pick.step == NTHeroPick.Step.READY and second != 2, "player 2 has another hero")
	await _press(intro, "ui_accept")
	check(intro.part == NTIntro.Part.DEPARTING, "Depart starts the train")
	var run := NTRunChoice.current
	check(run == intro.choice and run.difficulty == "endless" and run.player_count == 2, "the next scene can read the difficulty and players")
	check(run.heroes == ["mage", NTIntroSettings.get_hero_ids()[second]], "and the heroes, player 1 first")
	await steps(90)
	var train := (intro.get_node("Place") as NTIntroPlace).train
	check(train.get_speed() > 0.1, "the train rolls")
	NTRunChoice.current = NTRunChoice.new()


func test_back_returns_to_the_title() -> void:
	var intro := await _open()
	await _press(intro, "ui_accept")
	intro.begin()
	await _land(intro)
	await _press(intro, "ui_accept")
	await _press(intro, "ui_cancel")
	check(intro.part == NTIntro.Part.HEROES and intro.pick.step == NTHeroPick.Step.LOOKING, "the first Back returns to the row")
	await _press(intro, "ui_cancel")
	check(intro.part == NTIntro.Part.FLIGHT, "the second Back flies up the wall")
	await _land(intro)
	check(intro.part == NTIntro.Part.MENU and (intro.get_node("Camera") as NTIntroCamera).way == 0.0, "and ends at the menu")


func test_controller_buttons_work() -> void:
	var intro := await _open()
	for index in 2:
		await _press_controller(intro, JOY_BUTTON_A)
	check(intro.part == NTIntro.Part.FLIGHT, "A opens the menu and then begins")
	await _land(intro)
	await _press_controller(intro, JOY_BUTTON_DPAD_RIGHT)
	await _press_controller(intro, JOY_BUTTON_A)
	check(intro.pick.step == NTHeroPick.Step.CALLED and intro.pick.shown == 1, "the pad looks at the Rogue and calls them forward")
	await _press_controller(intro, JOY_BUTTON_B)
	check(intro.pick.step == NTHeroPick.Step.LOOKING, "B goes back")


func test_stand_ins_stand_on_the_ground() -> void:
	for id in NTIntroSettings.get_hero_ids():
		var size := NTHeroStandIn.make(id).get_aabb()
		note("%s: %.2f m high, %.2f m wide" % [id, size.end.y, size.size.x])
		check(absf(size.position.y) < 0.06, "%s has their feet at 0" % id)
		check(size.end.y > 1.6 and size.end.y < 2.6, "%s is as tall as a person" % id)


func _open() -> NTIntro:
	var intro := (load("res://intro/intro.tscn") as PackedScene).instantiate() as NTIntro
	intro.goes_on = false
	add(intro)
	await steps(3)
	return intro


## Skips the rest of a flight.
func _land(intro: NTIntro) -> void:
	intro._flight.custom_step(30.0)
	await steps(120)


func _press(intro: NTIntro, action: String) -> void:
	for is_down: bool in [true, false]:
		var event: InputEvent
		if action.begins_with("move_"):
			# The letters have to arrive as real keys.
			event = InputMap.action_get_events(action)[0].duplicate() as InputEvent
			event.set("device", 0)
			event.set("pressed", is_down)
		else:
			event = InputEventAction.new()
			(event as InputEventAction).action = action
			(event as InputEventAction).pressed = is_down
		await _send(intro, event)


func _press_controller(intro: NTIntro, button: JoyButton) -> void:
	for is_down: bool in [true, false]:
		var event := InputEventJoypadButton.new()
		event.button_index = button
		event.pressed = is_down
		await _send(intro, event)


func _click_button(intro: NTIntro, key: String) -> void:
	for button: Button in intro.find_children("*", "Button", true, false):
		if button.text == key:
			await _click(intro, button.get_global_rect().get_center())
			return
	check(false, "there is a button called %s" % key)


func _click_hero(intro: NTIntro, index: int) -> void:
	var camera := intro.get_node("Camera") as Camera3D
	await _click(intro, camera.unproject_position(intro._heroes[index].get_space().get_center()))


func _click(intro: NTIntro, at: Vector2) -> void:
	var move := InputEventMouseMotion.new()
	move.position = at
	move.global_position = at
	await _send(intro, move)
	for is_down: bool in [true, false]:
		var event := InputEventMouseButton.new()
		event.button_index = MOUSE_BUTTON_LEFT
		event.position = at
		event.global_position = at
		event.pressed = is_down
		await _send(intro, event)


func _send(intro: NTIntro, event: InputEvent) -> void:
	intro.get_viewport().push_input(event, true)
	await steps(2)
