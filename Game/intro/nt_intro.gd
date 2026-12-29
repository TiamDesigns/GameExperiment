class_name NTIntro
extends Node3D
## The start of the game: title, difficulty and players, the flight down the wall into the hangar, and choosing heroes.
##
## Mouse, keyboard and controller all work at any moment. What was chosen ends up in NTRunChoice.current.

enum Part {TITLE, MENU, FLIGHT, HEROES, DEPARTING}

const ROW_GAP := 2.15
const DEPART_SPEED := 26.0

var part := Part.TITLE
var choice := NTRunChoice.new()
var pick: NTHeroPick
## Turn this off to stay here at the end, such as in a test.
var goes_on := true
## The scene that comes next. It is known once the train departs.
var next_scene := ""

var _heroes: Array[NTIntroHero] = []
var _ids: Array[String] = []
var _flight: Tween

@onready var _place: NTIntroPlace = $Place
@onready var _camera: NTIntroCamera = $Camera
@onready var _screen: NTIntroScreen = $Screen/Words


func _ready() -> void:
	_add_controller_buttons()
	_ids = NTIntroSettings.get_hero_ids()
	var row := Node3D.new()
	row.transform = NTIntroPlace.get_den()
	add_child(row)
	for index in _ids.size():
		var hero := NTIntroHero.new()
		hero.setup(_ids[index], Vector3((index - (_ids.size() - 1) * 0.5) * ROW_GAP, 0.02, 0.0))
		row.add_child(hero)
		_heroes.append(hero)
	_screen.begin_pressed.connect(begin)
	_screen.quit_pressed.connect(func() -> void: get_tree().quit())
	_screen.language_pressed.connect(_change_language)
	_screen.take_pressed.connect(func() -> void: pick.take())
	_screen.back_pressed.connect(go_back)
	_screen.depart_pressed.connect(depart)
	_screen.difficulty_chosen.connect(func(id: String) -> void:
		choice.difficulty = id
		_screen.set_choices(choice.difficulty, choice.player_count))
	_screen.players_chosen.connect(func(count: int) -> void:
		choice.player_count = count
		_screen.set_choices(choice.difficulty, choice.player_count))
	_screen.set_choices(choice.difficulty, choice.player_count)
	_screen.show_title()
	_screen.fade_dark(false, 2.0)


func _process(_delta: float) -> void:
	var snow := _place.get_node("Snowfall") as Node3D
	snow.global_position = _camera.global_position - _camera.global_basis.z * 12.0 + Vector3.UP * 3.0
	# It never snows inside the hangar.
	snow.global_position.x = maxf(snow.global_position.x, 24.0)
	for index in _heroes.size():
		_show_hero(index)


func _unhandled_input(event: InputEvent) -> void:
	match part:
		Part.TITLE:
			var is_press := event is InputEventKey or event is InputEventMouseButton or event is InputEventJoypadButton or event is InputEventAction
			if is_press and event.is_pressed() and not event.is_echo():
				part = Part.MENU
				_screen.show_menu()
				get_viewport().set_input_as_handled()
		Part.FLIGHT:
			if event.is_action_pressed("ui_accept") or (event is InputEventMouseButton and event.is_pressed()):
				_flight.set_speed_scale(3.0)
				get_viewport().set_input_as_handled()
		Part.MENU:
			_move_with_letters(event)
		Part.HEROES:
			_choose_heroes(event)


## Flies down to the heroes with the difficulty and players that are chosen now.
func begin() -> void:
	if part != Part.MENU:
		return
	pick = NTHeroPick.new(_ids.size(), choice.player_count)
	pick.changed.connect(_show_pick)
	_screen.show_flight()
	_fly(1.0, NTIntroSettings.get_seconds("descent"), func() -> void:
		part = Part.HEROES
		_show_pick())


## Undoes the last step of choosing heroes, or flies back up to the title.
func go_back() -> void:
	if part != Part.HEROES or pick.go_back():
		return
	_screen.show_flight()
	_fly(0.0, NTIntroSettings.get_seconds("return"), func() -> void:
		part = Part.MENU
		_screen.show_menu())


## Keeps what was chosen for the run, starts the train and goes on to the next scene.
func depart() -> void:
	if part != Part.HEROES or pick.step != NTHeroPick.Step.READY:
		return
	part = Part.DEPARTING
	choice.heroes.clear()
	for hero in pick.taken:
		choice.heroes.append(_ids[hero])
	NTRunChoice.current = choice
	next_scene = NTIntroSettings.get_next_scene()
	_screen.show_flight()
	_camera.closeness = 0.0
	for hero in _heroes:
		hero.is_called = false
		hero.is_looked_at = false
		if hero.is_taken:
			hero.board()
	var seconds := NTIntroSettings.get_seconds("depart")
	var tween := create_tween()
	tween.tween_property(_place.train.drive, "speed", DEPART_SPEED, seconds).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
	get_tree().create_timer(seconds * 0.74).timeout.connect(_screen.fade_dark.bind(true, seconds * 0.24))
	tween.tween_callback(func() -> void:
		if goes_on and next_scene != "":
			get_tree().change_scene_to_file(next_scene))


func _fly(to: float, seconds: float, then: Callable) -> void:
	part = Part.FLIGHT
	_flight = create_tween()
	_flight.tween_property(_camera, "way", to, seconds).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	_flight.tween_callback(then)


func _choose_heroes(event: InputEvent) -> void:
	if event is InputEventMouseMotion:
		pick.look_at_hero(_find_hero((event as InputEventMouseMotion).position))
	elif event is InputEventMouseButton and event.is_pressed() and (event as InputEventMouseButton).button_index == MOUSE_BUTTON_LEFT:
		pick.call_forward(_find_hero((event as InputEventMouseButton).position))
	elif event.is_action_pressed("ui_left") or event.is_action_pressed("move_left"):
		pick.move(-1)
	elif event.is_action_pressed("ui_right") or event.is_action_pressed("move_right"):
		pick.move(1)
	elif event.is_action_pressed("ui_cancel"):
		go_back()
	elif event.is_action_pressed("ui_accept") and pick.step == NTHeroPick.Step.LOOKING:
		pick.call_forward(pick.shown)
	else:
		return
	get_viewport().set_input_as_handled()


## The arrow keys and the stick already move between buttons. This lets W, A, S and D do it too.
func _move_with_letters(event: InputEvent) -> void:
	if not event is InputEventKey or not event.is_pressed():
		return
	var focused := get_viewport().gui_get_focus_owner()
	if focused == null:
		return
	var ways: Dictionary[String, Side] = {"move_left": SIDE_LEFT, "move_right": SIDE_RIGHT, "move_up": SIDE_TOP, "move_down": SIDE_BOTTOM}
	for action in ways:
		if event.is_action_pressed(action):
			var next := focused.find_valid_focus_neighbor(ways[action])
			if next != null:
				next.grab_focus()


## Returns the hero under a point on the screen, or -1. The one in front wins.
func _find_hero(point: Vector2) -> int:
	var found := -1
	for index in _heroes.size():
		var space := _heroes[index].get_space()
		if _camera.is_position_behind(space.get_center()):
			continue
		var area := Rect2(_camera.unproject_position(space.get_center()), Vector2.ZERO)
		for corner in 8:
			area = area.expand(_camera.unproject_position(space.get_endpoint(corner)))
		if area.has_point(point) and (found < 0 or _heroes[index].position.z > _heroes[found].position.z):
			found = index
	return found


func _show_pick() -> void:
	_screen.show_pick(pick, _ids, choice.player_count)
	var is_called := pick.step == NTHeroPick.Step.CALLED
	_camera.closeness = 1.0 if is_called else 0.0
	_camera.hero_side = _heroes[pick.shown].position.x
	for index in _heroes.size():
		var hero := _heroes[index]
		hero.is_taken = index in pick.taken
		hero.is_called = is_called and index == pick.shown
		hero.is_looked_at = pick.step == NTHeroPick.Step.LOOKING and index == pick.shown
		hero.is_behind = is_called or (pick.step == NTHeroPick.Step.READY and not hero.is_taken)


## Writes a name above the hero that is looked at, and the player's above a hero that is taken.
func _show_hero(index: int) -> void:
	var key := ""
	var hero := _heroes[index]
	if part == Part.HEROES and pick.step != NTHeroPick.Step.CALLED:
		if index in pick.taken:
			key = "Intro.Select.Player%d" % (pick.taken.find(index) + 1) if choice.player_count > 1 else "Intro.Hero.%s.Name" % hero.hero.capitalize()
		elif hero.is_looked_at:
			key = "Intro.Hero.%s.Name" % hero.hero.capitalize()
	var color := NTIntroSettings.get_accent(hero.hero).lerp(Color.WHITE, 0.35)
	_screen.set_tag(index, key, _camera.unproject_position(hero.global_position + Vector3.UP * 2.5), color)


func _change_language() -> void:
	TranslationServer.set_locale("en" if TranslationServer.get_locale().begins_with("zh") else "zh")


## Godot's own actions for choosing and going back have no controller buttons.
static func _add_controller_buttons() -> void:
	var buttons: Dictionary[String, JoyButton] = {"ui_accept": JOY_BUTTON_A, "ui_cancel": JOY_BUTTON_B}
	for action in buttons:
		var press := InputEventJoypadButton.new()
		press.device = -1
		press.button_index = buttons[action]
		if not InputMap.action_has_event(action, press):
			InputMap.action_add_event(action, press)
