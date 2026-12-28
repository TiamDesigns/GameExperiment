class_name NTIntroScreen
extends Control
## Everything written on the screen: the title, the menu, the page about a hero, and the hints.
##
## Labels hold text keys, so Godot translates them by itself when the language changes.

signal begin_pressed
signal quit_pressed
signal language_pressed
signal take_pressed
signal depart_pressed
signal back_pressed
signal difficulty_chosen(id: String)
signal players_chosen(count: int)

const PALE := Color(0.92, 0.93, 0.96)
const QUIET := Color(0.68, 0.74, 0.84)
const BRASS := Color(0.93, 0.70, 0.36)
const SHADE := Color(0.012, 0.016, 0.03)
const FADE_SECONDS := 0.5

var _title := Control.new()
var _press := Label.new()
var _menu := VBoxContainer.new()
var _select := Control.new()
var _page := VBoxContainer.new()
var _ready_box := VBoxContainer.new()
var _hint := Label.new()
var _dark := ColorRect.new()
var _shade_left := TextureRect.new()
var _shade_right := TextureRect.new()
var _shade_bottom := TextureRect.new()
var _shade_top := TextureRect.new()
var _difficulty_line := Label.new()
var _players_line := Label.new()
var _turn := Label.new()
var _heading := Label.new()
var _begin: Button
var _take: Button
var _depart: Button
var _difficulties: Dictionary[String, Button] = {}
var _players: Dictionary[int, Button] = {}
var _words: Dictionary[String, Label] = {}
var _tags: Array[Label] = []
var _fades: Dictionary[Control, Tween] = {}


func _ready() -> void:
	# The words have to be there before the first label is made.
	NTIntroText.load_words()
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	theme = _make_theme()
	_shade_left = _add_shade(SIDE_LEFT, 0.56, 0.72)
	_shade_right = _add_shade(SIDE_RIGHT, 0.56, 0.93)
	_shade_bottom = _add_shade(SIDE_BOTTOM, 0.13, 0.75)
	_shade_top = _add_shade(SIDE_TOP, 0.24, 0.62)
	_build_title()
	_build_menu()
	_build_select()
	_hint.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE, Control.PRESET_MODE_MINSIZE, 26)
	_hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_hint.add_theme_font_size_override("font_size", 17)
	_hint.add_theme_color_override("font_color", QUIET)
	add_child(_hint)
	_dark.color = Color.BLACK
	_dark.set_anchors_preset(Control.PRESET_FULL_RECT)
	_dark.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_dark)
	for part: Control in [_press, _menu, _select, _page, _ready_box, _shade_right, _shade_bottom, _shade_top, _hint]:
		part.visible = false
		part.modulate.a = 0.0


## Shows only the name of the game and the call to press a key.
func show_title() -> void:
	_fade(_title, true)
	_fade(_shade_left, true)
	_fade(_press, true)
	_fade(_menu, false)
	_fade(_select, false)
	_fade(_shade_right, false)
	_fade(_shade_top, false)
	_fade(_shade_bottom, false)
	_fade(_hint, false)


func show_menu() -> void:
	show_title()
	_fade(_press, false)
	_fade(_menu, true)
	_set_hint("Intro.Hint.Menu")
	_begin.grab_focus()


## Hides everything while the camera flies.
func show_flight() -> void:
	for part: Control in [_title, _press, _menu, _select, _shade_left, _shade_right, _shade_bottom, _shade_top, _hint]:
		_fade(part, false)
	get_viewport().gui_release_focus()


## Shows the state of the hero selection. Heroes are the ids in the order of the row.
func show_pick(pick: NTHeroPick, heroes: Array[String], player_count: int) -> void:
	_fade(_select, true)
	_fade(_shade_top, true)
	var is_called := pick.step == NTHeroPick.Step.CALLED
	var is_ready := pick.step == NTHeroPick.Step.READY
	_fade(_page, is_called)
	_fade(_shade_right, is_called)
	_fade(_ready_box, is_ready)
	_heading.text = "Intro.Select.Ready" if is_ready else "Intro.Select.Heading"
	_turn.visible = player_count > 1 and not is_ready
	_turn.text = "Intro.Select.Player%d" % (pick.get_player() + 1)
	_set_hint("Intro.Hint." + ("Ready" if is_ready else "Called" if is_called else "Looking"))
	if is_called:
		var hero := heroes[pick.shown]
		for word: String in ["Name", "Title", "Quote", "Good", "Bad", "Resource"]:
			_words[word].text = "Intro.Hero.%s.%s" % [hero.capitalize(), word]
		_words["Name"].add_theme_color_override("font_color", NTIntroSettings.get_accent(hero).lerp(Color.WHITE, 0.25))
		_words["Resource"].add_theme_color_override("font_color", NTIntroSettings.get_accent(hero).lerp(Color.WHITE, 0.25))
		_take.grab_focus()
	elif is_ready:
		_depart.grab_focus()
	else:
		get_viewport().gui_release_focus()


## Puts the names above the heroes. A tag with no text is hidden.
func set_tag(index: int, key: String, at: Vector2, color: Color) -> void:
	while _tags.size() <= index:
		var tag := Label.new()
		tag.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		tag.add_theme_font_size_override("font_size", 26)
		tag.add_theme_constant_override("outline_size", 8)
		tag.add_theme_color_override("font_outline_color", SHADE)
		_select.add_child(tag)
		_tags.append(tag)
	var label := _tags[index]
	label.visible = key != ""
	label.text = key
	label.add_theme_color_override("font_color", color)
	label.reset_size()
	label.position = at - Vector2(label.size.x * 0.5, label.size.y)


## Marks what is chosen in the menu and shows the line that explains it.
func set_choices(difficulty: String, player_count: int) -> void:
	for id in _difficulties:
		_difficulties[id].set_pressed_no_signal(id == difficulty)
	for count in _players:
		_players[count].set_pressed_no_signal(count == player_count)
	_difficulty_line.text = "Intro.Difficulty.%s.Line" % difficulty.capitalize()
	_players_line.text = "Intro.Players.%s.Line" % ("Solo" if player_count == 1 else "Coop")


## Fades the whole picture to or from black.
func fade_dark(to_dark: bool, seconds: float) -> void:
	_dark.visible = true
	create_tween().tween_property(_dark, "color:a", 1.0 if to_dark else 0.0, seconds)


func _build_title() -> void:
	_title.set_anchors_preset(Control.PRESET_FULL_RECT)
	_title.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_title)
	var words := VBoxContainer.new()
	words.position = Vector2(104.0, 96.0)
	words.add_theme_constant_override("separation", 2)
	_title.add_child(words)
	var game_name := _add_label(words, "Intro.Title.Name", 84, PALE)
	game_name.add_theme_constant_override("shadow_offset_y", 3)
	game_name.add_theme_color_override("font_shadow_color", Color(SHADE, 0.7))
	_add_label(words, "Intro.Title.Tagline", 23, QUIET)
	_press.text = "Intro.Title.Press"
	_press.position = Vector2(106.0, 284.0)
	_press.add_theme_font_size_override("font_size", 26)
	_press.add_theme_color_override("font_color", BRASS)
	_title.add_child(_press)


func _build_menu() -> void:
	_menu.position = Vector2(106.0, 292.0)
	_menu.custom_minimum_size.x = 560.0
	_menu.add_theme_constant_override("separation", 6)
	add_child(_menu)
	_add_label(_menu, "Intro.Difficulty.Heading", 18, QUIET)
	var row := _add_row(_menu)
	var group := ButtonGroup.new()
	for id in NTIntroSettings.get_difficulty_ids():
		var button := _add_choice(row, "Intro.Difficulty." + id.capitalize(), group)
		button.pressed.connect(func() -> void: difficulty_chosen.emit(id))
		_difficulties[id] = button
	_set_line(_difficulty_line, _menu)
	_add_gap(_menu, 14.0)
	_add_label(_menu, "Intro.Players.Heading", 18, QUIET)
	row = _add_row(_menu)
	group = ButtonGroup.new()
	for count: int in [1, 2]:
		var button := _add_choice(row, "Intro.Players.Solo" if count == 1 else "Intro.Players.Coop", group)
		button.pressed.connect(func() -> void: players_chosen.emit(count))
		_players[count] = button
	_set_line(_players_line, _menu)
	_add_gap(_menu, 22.0)
	_begin = _add_button(_menu, "Intro.Menu.Begin", 34)
	_begin.pressed.connect(begin_pressed.emit)
	_add_gap(_menu, 6.0)
	row = _add_row(_menu)
	_add_button(row, "Intro.Menu.Language", 20).pressed.connect(language_pressed.emit)
	_add_button(row, "Intro.Menu.Quit", 20).pressed.connect(quit_pressed.emit)


func _build_select() -> void:
	_select.set_anchors_preset(Control.PRESET_FULL_RECT)
	_select.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_select)
	var top := VBoxContainer.new()
	top.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE, Control.PRESET_MODE_MINSIZE, 34)
	top.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_select.add_child(top)
	for label: Label in [_heading, _turn]:
		label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		label.add_theme_constant_override("outline_size", 8)
		label.add_theme_color_override("font_outline_color", Color(SHADE, 0.7))
		top.add_child(label)
	_heading.add_theme_font_size_override("font_size", 38)
	_turn.add_theme_font_size_override("font_size", 24)
	_turn.add_theme_color_override("font_color", BRASS)

	# A click beside the words must not reach a hero behind them.
	_page.mouse_filter = Control.MOUSE_FILTER_STOP
	_page.anchor_left = 1.0
	_page.anchor_right = 1.0
	_page.anchor_top = 0.5
	_page.anchor_bottom = 0.5
	_page.offset_left = -640.0
	_page.offset_right = -96.0
	_page.offset_top = -270.0
	_page.grow_vertical = Control.GROW_DIRECTION_END
	_page.add_theme_constant_override("separation", 4)
	_select.add_child(_page)
	_words["Name"] = _add_label(_page, "", 58, PALE)
	_words["Title"] = _add_label(_page, "", 28, PALE)
	_add_gap(_page, 6.0)
	_words["Quote"] = _add_label(_page, "", 22, QUIET, true)
	_add_gap(_page, 12.0)
	for part: Array in [["Intro.Hero.GoodAt", "Good"], ["Intro.Hero.StrugglesWith", "Bad"], ["Intro.Hero.Resource", "Resource"]]:
		_add_label(_page, part[0] as String, 17, BRASS)
		_words[part[1]] = _add_label(_page, "", 21, PALE, true)
		_add_gap(_page, 6.0)
	_add_gap(_page, 8.0)
	_take = _add_button(_page, "Intro.Select.Take", 30)
	_take.pressed.connect(take_pressed.emit)
	_add_button(_page, "Intro.Select.Back", 20).pressed.connect(back_pressed.emit)

	_ready_box.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM, Control.PRESET_MODE_MINSIZE, 74)
	_ready_box.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_ready_box.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_select.add_child(_ready_box)
	_depart = _add_button(_ready_box, "Intro.Select.Depart", 40)
	_depart.pressed.connect(depart_pressed.emit)
	var back := _add_button(_ready_box, "Intro.Select.Back", 20)
	back.pressed.connect(back_pressed.emit)
	for button: Button in [_depart, back]:
		button.size_flags_horizontal = Control.SIZE_SHRINK_CENTER


func _set_hint(key: String) -> void:
	_hint.text = key
	_fade(_shade_bottom, true)
	_fade(_hint, true)


func _fade(part: Control, is_shown: bool) -> void:
	if _fades.has(part) and _fades[part] != null:
		_fades[part].kill()
	# A part that is fading out can't be clicked or chosen with the keys any more.
	for button: Button in part.find_children("*", "Button", true, false):
		button.focus_mode = Control.FOCUS_ALL if is_shown else Control.FOCUS_NONE
		button.disabled = not is_shown
	if is_shown:
		part.visible = true
	var tween := create_tween()
	tween.tween_property(part, "modulate:a", 1.0 if is_shown else 0.0, FADE_SECONDS)
	if not is_shown:
		tween.tween_callback(part.hide)
	_fades[part] = tween


## Darkens one side of the picture, so the words on it can be read.
func _add_shade(side: Side, reach: float, strength: float) -> TextureRect:
	var colors := Gradient.new()
	colors.offsets = [0.0, 0.55, 1.0]
	colors.colors = [Color(SHADE, strength), Color(SHADE, strength * 0.82), Color(SHADE, 0.0)]
	var picture := GradientTexture2D.new()
	picture.gradient = colors
	var from := {SIDE_LEFT: Vector2(0.0, 0.5), SIDE_RIGHT: Vector2(1.0, 0.5), SIDE_TOP: Vector2(0.5, 0.0), SIDE_BOTTOM: Vector2(0.5, 1.0)}
	picture.fill_from = from[side]
	picture.fill_to = Vector2.ONE - picture.fill_from
	var shade := TextureRect.new()
	shade.texture = picture
	shade.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	shade.anchor_right = reach if side == SIDE_LEFT else 1.0
	shade.anchor_left = 1.0 - reach if side == SIDE_RIGHT else 0.0
	shade.anchor_bottom = reach if side == SIDE_TOP else 1.0
	shade.anchor_top = 1.0 - reach if side == SIDE_BOTTOM else 0.0
	add_child(shade)
	return shade


func _add_label(parent: Node, key: String, size_px: int, color: Color, wraps := false) -> Label:
	var label := Label.new()
	label.text = key
	label.add_theme_font_size_override("font_size", size_px)
	label.add_theme_color_override("font_color", color)
	if wraps:
		label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		label.custom_minimum_size.x = 540.0
	parent.add_child(label)
	return label


func _set_line(label: Label, parent: Node) -> void:
	label.add_theme_font_size_override("font_size", 20)
	label.add_theme_color_override("font_color", PALE)
	parent.add_child(label)


func _add_row(parent: Node) -> HBoxContainer:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 14)
	parent.add_child(row)
	return row


func _add_gap(parent: Node, height: float) -> void:
	var gap := Control.new()
	gap.custom_minimum_size.y = height
	parent.add_child(gap)


func _add_choice(parent: Node, key: String, group: ButtonGroup) -> Button:
	var button := _add_button(parent, key, 25)
	button.toggle_mode = true
	button.button_group = group
	return button


func _add_button(parent: Node, key: String, size_px: int) -> Button:
	var button := Button.new()
	button.text = key
	button.add_theme_font_size_override("font_size", size_px)
	button.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	# The mouse and the keys share one marker, so there are never two.
	button.mouse_entered.connect(func() -> void:
		if not button.disabled:
			button.grab_focus())
	parent.add_child(button)
	return button


static func _make_theme() -> Theme:
	var look := Theme.new()
	# Fonts that are already on the PC, so the repo needs no font files. The Chinese ones are used for Chinese characters.
	var font := SystemFont.new()
	font.font_names = ["Palatino Linotype", "Palatino", "Georgia", "Noto Serif", "serif"]
	var chinese := SystemFont.new()
	chinese.font_names = ["Noto Serif SC", "Noto Serif CJK SC", "Source Han Serif SC", "STZhongsong", "SimSun", "Microsoft YaHei"]
	font.fallbacks = [chinese]
	look.default_font = font
	look.default_font_size = 22
	var empty := _make_box(Color(SHADE, 0.0), Color(BRASS, 0.0))
	var chosen := _make_box(Color(BRASS, 0.16), Color(BRASS, 0.55))
	var focus := _make_box(Color(SHADE, 0.0), BRASS)
	for state: String in ["normal", "hover", "disabled"]:
		look.set_stylebox(state, "Button", empty)
	for state: String in ["pressed", "hover_pressed"]:
		look.set_stylebox(state, "Button", chosen)
	look.set_stylebox("focus", "Button", focus)
	look.set_color("font_color", "Button", QUIET)
	look.set_color("font_disabled_color", "Button", QUIET)
	for state: String in ["font_hover_color", "font_focus_color", "font_pressed_color", "font_hover_pressed_color"]:
		look.set_color(state, "Button", Color(1.0, 0.90, 0.72))
	return look


static func _make_box(fill: Color, line: Color) -> StyleBoxFlat:
	var box := StyleBoxFlat.new()
	box.bg_color = fill
	box.border_color = line
	box.border_width_bottom = 2
	box.content_margin_left = 12.0
	box.content_margin_right = 12.0
	box.content_margin_top = 3.0
	box.content_margin_bottom = 5.0
	return box
