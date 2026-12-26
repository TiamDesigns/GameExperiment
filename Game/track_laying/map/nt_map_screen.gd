class_name NTMapScreen
extends Control
## The map on the map table. It shows the land, the track and the options, and passes the player's hands on to the way of laying.
##
## Mouse, keys and controller all move one pointer, so every way works with all of them.

signal closed

const SHADER: Shader = preload("res://track_laying/map/map.gdshader")
const TAB_HEIGHT := 50.0
const STRIP_HEIGHT := 136.0
const MARGIN := 18.0
const STICK_SPEED := 620.0
const FACT_SIZE := 18

var run: NTTrackRun
var train: NTTrain
var ways: Array[NTLayingWay] = []
var way_index := 0
var style: NTMapStyle = preload("res://track_laying/map/survey_paper.tres")

## Pointer in pixels. Tests and controllers set it directly.
var pointer := Vector2(800.0, 450.0)

var _land := ColorRect.new()
var _over := Control.new()
var _material := ShaderMaterial.new()
var _seen_version := -1
var _aiming := false
var _using_stick := false
var _buttons: Dictionary[String, Rect2] = {}
var _track_changed := true


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_STOP
	_material.shader = SHADER
	_land.material = _material
	_land.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(_land)
	_over.mouse_filter = MOUSE_FILTER_IGNORE
	_over.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_over.draw.connect(_draw_over)
	add_child(_over)
	var noise := FastNoiseLite.new()
	noise.frequency = 0.02
	noise.fractal_octaves = 4
	var picture := noise.get_seamless_image(256, 256)
	_material.set_shader_parameter("noise_map", ImageTexture.create_from_image(picture))
	hide()


func start_trip(new_run: NTTrackRun, new_train: NTTrain) -> void:
	run = new_run
	train = new_train
	ways = [NTWayRoutes.new(run), NTWayPieces.new(run), NTWayPencil.new(run), NTWayFlag.new(run)]
	run.plan.extended.connect(func(_length: float) -> void: _track_changed = true)
	run.plan.shortened.connect(func(_length: float) -> void: _track_changed = true)
	_seen_version = -1
	_aiming = false
	_track_changed = true
	_material.set_shader_parameter("ground_map", ImageTexture.create_from_image(run.region.make_ground_image()))
	_material.set_shader_parameter("height_map", ImageTexture.create_from_image(run.region.make_height_image()))
	use_style(style)


func use_style(new_style: NTMapStyle) -> void:
	style = new_style
	for color_name: String in ["ink", "flats", "dunes", "rock", "canyon", "water", "oasis", "hills", "veil", "black_fog"]:
		_material.set_shader_parameter(color_name, style.get(color_name))


func open() -> void:
	show()
	_aiming = false
	_track_changed = true
	pointer = to_screen(run.plan.get_end())
	# The sheet slides onto the table.
	_land.modulate.a = 0.0
	position.y = 60.0
	modulate.a = 0.0
	var tween := create_tween().set_parallel().set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC).set_ignore_time_scale()
	tween.tween_property(self, "position:y", 0.0, 0.25)
	tween.tween_property(self, "modulate:a", 1.0, 0.2)
	tween.tween_property(_land, "modulate:a", 1.0, 0.2)


func close() -> void:
	get_way().refresh()
	hide()
	closed.emit()


func get_way() -> NTLayingWay:
	return ways[way_index]


func use_way(index: int) -> void:
	way_index = posmod(index, ways.size())
	_track_changed = true


## Returns the map's place on the screen. The left side stays free, so the train is always in sight.
func get_map_rect() -> Rect2:
	var room := Vector2(size.x * 0.745, size.y - TAB_HEIGHT - STRIP_HEIGHT - MARGIN * 2.0)
	var fit := minf(room.x / NTRegionMap.SIZE.x, room.y / NTRegionMap.SIZE.y)
	var map_size := NTRegionMap.SIZE * fit
	return Rect2(Vector2(size.x - map_size.x - MARGIN, MARGIN + TAB_HEIGHT), map_size)


func to_screen(at: Vector2) -> Vector2:
	var rect := get_map_rect()
	return rect.position + at * rect.size.x / NTRegionMap.SIZE.x


func to_region(at: Vector2) -> Vector2:
	var rect := get_map_rect()
	return (at - rect.position) * NTRegionMap.SIZE.x / rect.size.x


func _process(delta: float) -> void:
	if not visible or run == null:
		return
	var stick := Input.get_vector("move_left", "move_right", "move_up", "move_down")
	if stick != Vector2.ZERO:
		_using_stick = true
		# Time runs slowly here, but the pointer must not.
		_move_pointer((pointer + stick * STICK_SPEED * delta / maxf(Engine.time_scale, 0.05)).clamp(Vector2.ZERO, size))
	if _seen_version != run.region.seen_version:
		_seen_version = run.region.seen_version
		_material.set_shader_parameter("seen_map", ImageTexture.create_from_image(run.region.make_seen_image()))
		if not (get_way() is NTWayPencil):
			_track_changed = true
	if _track_changed:
		_track_changed = false
		get_way().refresh()
		_move_pointer(pointer)
	var rect := get_map_rect()
	_land.position = rect.position
	_land.size = rect.size
	_material.set_shader_parameter("fog_x", run.fog_x)
	_over.queue_redraw()
	queue_redraw()


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion:
		_using_stick = false
		_move_pointer((event as InputEventMouseMotion).position)
	elif event is InputEventMouseButton:
		var button := event as InputEventMouseButton
		if button.button_index == MOUSE_BUTTON_LEFT:
			_move_pointer(button.position)
			if button.pressed:
				press()
			else:
				release()
		elif button.button_index == MOUSE_BUTTON_RIGHT and button.pressed:
			flip()
	else:
		return
	accept_event()


func _input(event: InputEvent) -> void:
	if not visible or run == null or event.is_echo():
		return
	if event.is_action_pressed("jump"):
		press()
	elif event.is_action_released("jump"):
		release()
	elif event.is_action_pressed("use") or _is_key(event, KEY_ESCAPE):
		close()
	elif event.is_action_pressed("return_to_train"):
		take_back()
	elif event.is_action_pressed("zoom_in"):
		change_option(-1)
	elif event.is_action_pressed("zoom_out"):
		change_option(1)
	elif _is_key(event, KEY_F) or _is_pad(event, JOY_BUTTON_B):
		flip()
	elif _is_key(event, KEY_G) or _is_pad(event, JOY_BUTTON_DPAD_UP):
		aim_flare()
	elif _is_key(event, KEY_1) or _is_key(event, KEY_2) or _is_key(event, KEY_3):
		_choose((event as InputEventKey).physical_keycode - KEY_1)
	else:
		return
	get_viewport().set_input_as_handled()


func press() -> void:
	for id in _buttons:
		if _buttons[id].has_point(pointer):
			_press_button(id)
			return
	if not get_map_rect().has_point(pointer):
		return
	if _aiming:
		_aiming = false
		run.fire_flare(to_region(pointer))
		return
	get_way().press()


func release() -> void:
	get_way().release()


func flip() -> void:
	_aiming = false
	get_way().flip()


func change_option(step: int) -> void:
	get_way().change_option(step)


func take_back() -> void:
	run.plan.take_back(run.get_safe_distance())


func aim_flare() -> void:
	_aiming = not _aiming and run.flares > 0


func _move_pointer(at: Vector2) -> void:
	pointer = at
	if get_map_rect().has_point(at):
		get_way().point_at(to_region(at))
	elif get_way() is NTWayRoutes:
		for index in 3:
			if _buttons.has("card%d" % index) and _buttons["card%d" % index].has_point(at):
				_choose(index)


func _press_button(id: String) -> void:
	if id.begins_with("way"):
		use_way(id.trim_prefix("way").to_int())
	elif id.begins_with("card"):
		_choose(id.trim_prefix("card").to_int())
		if get_way() is NTWayRoutes:
			get_way().press()
	elif id == "take_back":
		take_back()
	elif id == "flare":
		aim_flare()
	elif id == "close":
		close()


func _choose(index: int) -> void:
	var way := get_way()
	if way is NTWayRoutes:
		var routes := way.get_proposals()
		if index < routes.size():
			way.change_option(index - routes.find(way.get_chosen()))
	elif way is NTWayPieces:
		(way as NTWayPieces).choose(index)
	elif way is NTWayFlag and (way as NTWayFlag).careful != (index == 0):
		way.flip()


func _draw() -> void:
	if run == null:
		return
	var rect := get_map_rect()
	var board := Rect2(rect.position - Vector2(10.0, TAB_HEIGHT + 4.0), rect.size + Vector2(20.0, TAB_HEIGHT + STRIP_HEIGHT + 10.0))
	draw_rect(board, style.panel)
	draw_rect(board, style.panel.lightened(0.25), false, 2.0)


func _draw_over() -> void:
	if run == null:
		return
	_buttons.clear()
	_draw_map()
	_draw_tabs()
	_draw_strip()
	_draw_legend()
	if _using_stick:
		_over.draw_arc(pointer, 12.0, 0.0, TAU, 24, style.panel, 6.0, true)
		_over.draw_arc(pointer, 12.0, 0.0, TAU, 24, style.highlight, 3.0, true)


func _draw_map() -> void:
	var rect := get_map_rect()
	_over.draw_rect(rect, style.panel, false, 3.0)

	var laid := _to_screen_line(run.plan.get_live_points())
	_draw_rails(laid, style.rail, true)

	# Options that aren't chosen stay thin, so the chosen one is clear without its color.
	var way := get_way()
	var sketch := _to_screen_line(way.get_sketch())
	if sketch.size() > 1:
		_over.draw_polyline(sketch, Color(style.ink, 0.35), 9.0, true)
	var chosen := way.get_chosen()
	for proposal in way.get_proposals():
		if proposal != chosen and proposal.line.size() > 1:
			_draw_dashes(_to_screen_line(proposal.line), style.paper, 10.0)
			_draw_dashes(_to_screen_line(proposal.line), style.ink, 5.0)
	if chosen != null and chosen.line.size() > 1:
		var color := style.good if chosen.is_legal() else style.bad
		var line := _to_screen_line(chosen.line)
		_over.draw_polyline(line, Color(style.paper, 0.9), 15.0, true)
		_draw_rails(line, color, false)

	var time := Time.get_ticks_msec() / 1000.0
	for site in run.region.sites:
		var at := to_screen(site.at)
		if site.visited:
			_over.draw_circle(at, 7.0, Color(style.ink, 0.5), false, 2.0, true)
			_over.draw_line(at + Vector2(-3.0, 0.0), at + Vector2(0.0, 3.0), Color(style.ink, 0.6), 2.0, true)
			_over.draw_line(at + Vector2(0.0, 3.0), at + Vector2(5.0, -4.0), Color(style.ink, 0.6), 2.0, true)
		elif run.region.is_seen(site.at):
			NTMapIcons.draw_site(_over, site.kind, at, 13.0, style)
		elif site.hinted:
			_over.draw_circle(at, 13.0, Color(style.paper, 0.92), true, -1.0, true)
			_over.draw_circle(at, 13.0, style.ink, false, 2.0, true)
			_write_middle("?", at, 20, style.ink, true)

	NTMapIcons.draw_town(_over, to_screen(run.region.town), 20.0, style)
	_write_middle(NTTrackText.say("Track.Hud.Town"), to_screen(run.region.town) + Vector2(0.0, 44.0), 19, style.ink, true, style.paper)
	_draw_train()

	if chosen != null and chosen.line.size() > 1:
		if way is NTWayFlag:
			NTMapIcons.draw_flag(_over, to_screen((way as NTWayFlag).get_flag()), style.good if chosen.is_legal() else style.bad)
		if not chosen.is_legal():
			_write_bubble(NTTrackText.say(NTTrackProposal.PROBLEM_KEYS[chosen.problem]), to_screen(chosen.get_end()))
	elif way is NTWayPencil:
		# Shows where to start drawing.
		_over.draw_arc(to_screen(run.plan.get_end()), 13.0 + 3.0 * sin(time * 4.0), 0.0, TAU, 32, style.good, 4.0, true)
	if _aiming:
		var radius := run.settings.flare_sight * rect.size.x / NTRegionMap.SIZE.x
		_over.draw_circle(pointer, radius, Color(style.highlight, 0.25), true, -1.0, true)
		_over.draw_circle(pointer, radius, style.ink, false, 2.5, true)


func _draw_train() -> void:
	var line := PackedVector2Array()
	var length := train.get_train_length()
	for step in 7:
		line.append(to_screen(run.plan.get_point_at(maxf(run.nose - length * (6 - step) / 6.0, 0.0))))
	NTMapIcons.draw_train(_over, line, style)


func _draw_tabs() -> void:
	var rect := get_map_rect()
	var gap := 8.0
	var width := (rect.size.x - gap * 3.0) / 4.0
	for index in ways.size():
		var tab := Rect2(rect.position + Vector2(index * (width + gap), -TAB_HEIGHT + 4.0), Vector2(width, TAB_HEIGHT - 12.0))
		_draw_button("way%d" % index, tab, "%d  %s" % [index + 1, NTTrackText.say(ways[index].get_text_key() + ".Name")], index == way_index, 22)


func _draw_strip() -> void:
	var rect := get_map_rect()
	var top := rect.end.y + 8.0
	var buttons_width := 200.0
	var right := rect.end.x - buttons_width
	var can_take_back := run.plan.can_take_back(run.get_safe_distance())
	_draw_button("take_back", Rect2(right, top, buttons_width, 36.0), NTTrackText.say("Track.Button.TakeBack"), false, 19, can_take_back)
	_draw_button("flare", Rect2(right, top + 42.0, buttons_width, 36.0), NTTrackText.say("Track.Button.FlareAim") if _aiming else NTTrackText.say("Track.Button.Flare", {"n": run.flares}), _aiming, 19, run.flares > 0)
	_draw_button("close", Rect2(right, top + 84.0, buttons_width, 36.0), NTTrackText.say("Track.Button.Close"), false, 19)

	var way := get_way()
	var area := Rect2(rect.position.x, top, right - rect.position.x - 10.0, 90.0)
	_write(NTTrackText.say(way.get_text_key() + ".Hint"), Vector2(area.position.x + 2.0, top + 115.0), 19, Color(style.panel_text, 0.85))
	if way is NTWayRoutes:
		var routes := way.get_proposals()
		for index in routes.size():
			var card := _get_card(area, index, 3)
			_draw_card(index, card, routes[index] == way.get_chosen())
			_write(NTTrackText.say(routes[index].name_key), card.position + Vector2(12.0, 27.0), 21, _on_card(routes[index] == way.get_chosen()), true)
			_write_facts(routes[index], card, _on_card(routes[index] == way.get_chosen()))
	elif way is NTWayPieces:
		var pieces := way as NTWayPieces
		for index in NTWayPieces.HAND:
			var chosen := index == pieces.get_chosen_index()
			var card := _get_card(area, index, 3)
			_draw_card(index, card, chosen)
			_write(NTTrackText.say("Track.Piece." + pieces.hand[index]), card.position + Vector2(12.0, 27.0), 21, _on_card(chosen), true)
			_draw_piece_picture(pieces.hand[index], chosen and pieces.is_flipped(), Rect2(card.position + Vector2(card.size.x - 104.0, 6.0), Vector2(94.0, 46.0)), _on_card(chosen))
			if chosen and way.get_chosen() != null:
				_write_facts(way.get_chosen(), card, _on_card(true))
	elif way is NTWayFlag:
		for index in 2:
			var chosen := (way as NTWayFlag).careful == (index == 0)
			var card := _get_card(area, index, 2)
			_draw_card(index, card, chosen)
			_write(NTTrackText.say("Track.Order.Careful" if index == 0 else "Track.Order.Straight"), card.position + Vector2(12.0, 27.0), 21, _on_card(chosen), true)
			if chosen and way.get_chosen() != null:
				_write_facts(way.get_chosen(), card, _on_card(true))
	elif way.get_chosen() != null:
		_over.draw_rect(area, style.highlight)
		_write(NTTrackText.say("Track.Way.Pencil.Name"), area.position + Vector2(12.0, 27.0), 21, _on_card(true), true)
		_write_facts(way.get_chosen(), area, _on_card(true))


## Says what the colors mean, below the view of the train.
func _draw_legend() -> void:
	var box := Rect2(MARGIN, size.y - 290.0, 350.0, 272.0)
	_over.draw_rect(box, Color(style.panel, 0.93))
	var row := 0
	for ground: String in ["Flats", "Dunes", "Rock", "Canyon", "Water", "Hills", "Oasis"]:
		var swatch := Rect2(box.position + Vector2(14.0, 13.0 + row * 28.0), Vector2(30.0, 20.0))
		_over.draw_rect(swatch, style.get(ground.to_lower()))
		_over.draw_rect(swatch, style.panel_text, false, 1.5)
		_write(NTTrackText.say("Track.Legend." + ground), swatch.position + Vector2(42.0, 17.0), 18, style.panel_text)
		row += 1
	for key: String in ["Unknown", "Faded"]:
		_write(NTTrackText.say("Track.Legend." + key), box.position + Vector2(14.0, 30.0 + row * 28.0), 18, style.panel_text)
		row += 1


func _get_card(area: Rect2, index: int, count: int) -> Rect2:
	var width := (area.size.x - 8.0 * (count - 1)) / count
	return Rect2(area.position + Vector2(index * (width + 8.0), 0.0), Vector2(width, area.size.y))


func _draw_card(index: int, card: Rect2, chosen: bool) -> void:
	_buttons["card%d" % index] = card
	_over.draw_rect(card, style.highlight if chosen else style.panel.lightened(0.14))
	_over.draw_rect(card, style.highlight if chosen else style.panel.lightened(0.35), false, 2.0)


func _on_card(chosen: bool) -> Color:
	return style.panel if chosen else style.panel_text


func _write_facts(proposal: NTTrackProposal, card: Rect2, color: Color) -> void:
	var facts := NTTrackText.describe(proposal)
	var lines := PackedStringArray([""])
	for fact in facts:
		var longer := fact if lines[lines.size() - 1] == "" else lines[lines.size() - 1] + " · " + fact
		if NTTrackText.MEDIUM.get_string_size(longer, HORIZONTAL_ALIGNMENT_LEFT, -1, FACT_SIZE).x > card.size.x - 20.0:
			lines.append(fact)
		else:
			lines[lines.size() - 1] = longer
	for index in mini(lines.size(), 2):
		_write(lines[index], card.position + Vector2(12.0, 52.0 + index * 24.0), FACT_SIZE, color)


func _draw_piece_picture(shape: String, flipped: bool, box: Rect2, color: Color) -> void:
	var line := NTWayPieces.make_line(shape, flipped, Vector2.ZERO, 0.0)
	var frame := Rect2(Vector2.ZERO, Vector2.ZERO)
	for point in line:
		frame = frame.expand(point)
	# The same scale for all of them, so a long piece looks long.
	var fit := minf(box.size.x / 420.0, box.size.y / maxf(frame.size.y, 1.0))
	var picture := PackedVector2Array()
	for point in line:
		picture.append(box.get_center() + (point - frame.get_center()) * fit)
	_over.draw_polyline(picture, color, 4.0, true)
	_over.draw_circle(picture[0], 5.0, color, true, -1.0, true)


func _draw_button(id: String, box: Rect2, words: String, active: bool, font_size: int, enabled := true) -> void:
	if enabled:
		_buttons[id] = box
	var hovered := enabled and box.has_point(pointer)
	_over.draw_rect(box, style.highlight if active else style.panel.lightened(0.28 if hovered else 0.14))
	var color := style.panel if active else style.panel_text
	_write_middle(words, box.get_center(), font_size, Color(color, 1.0 if enabled else 0.4), active)


## The train rides on two tracks beside each other, so the map shows both, with ties across them.
func _draw_rails(line: PackedVector2Array, color: Color, laid: bool) -> void:
	if line.size() < 2:
		return
	var half := 6.0 if laid else 7.5
	var left := PackedVector2Array()
	var right := PackedVector2Array()
	for index in line.size():
		var along := line[mini(index + 1, line.size() - 1)] - line[maxi(index - 1, 0)]
		var across := along.normalized().orthogonal()
		left.append(line[index] - across * half * 0.45)
		right.append(line[index] + across * half * 0.45)
		if index % 2 == 0:
			_over.draw_line(line[index] - across * half, line[index] + across * half, color, 2.0, true)
	_over.draw_polyline(left, color, 2.0 if laid else 3.0, true)
	_over.draw_polyline(right, color, 2.0 if laid else 3.0, true)


func _draw_dashes(line: PackedVector2Array, color: Color, width: float) -> void:
	for index in range(0, line.size() - 2, 4):
		_over.draw_polyline(line.slice(index, index + 3), color, width, true)


func _to_screen_line(line: PackedVector2Array) -> PackedVector2Array:
	var rect := get_map_rect()
	var fit := rect.size.x / NTRegionMap.SIZE.x
	return Transform2D(0.0, Vector2.ONE * fit, 0.0, rect.position) * line


func _write(words: String, at: Vector2, font_size: int, color: Color, bold := false) -> void:
	_over.draw_string(NTTrackText.BOLD if bold else NTTrackText.MEDIUM, at, words, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, color)


func _write_middle(words: String, middle: Vector2, font_size: int, color: Color, bold := false, halo := Color.TRANSPARENT) -> void:
	var font := NTTrackText.BOLD if bold else NTTrackText.MEDIUM
	var width := font.get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x
	var at := middle + Vector2(-width * 0.5, font_size * 0.36)
	if halo.a > 0.0:
		_over.draw_string_outline(font, at, words, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, 8, halo)
	_over.draw_string(font, at, words, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, color)


func _write_bubble(words: String, at: Vector2) -> void:
	var width := NTTrackText.BOLD.get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, 17).x + 24.0
	var rect := get_map_rect()
	var box := Rect2(at + Vector2(-width * 0.5, -58.0), Vector2(width, 32.0))
	box.position = box.position.clamp(rect.position + Vector2.ONE * 6.0, rect.end - box.size - Vector2.ONE * 6.0)
	_over.draw_rect(box, style.panel)
	_write_middle(words, box.get_center(), 17, style.panel_text, true)


func _is_key(event: InputEvent, key: Key) -> bool:
	return event is InputEventKey and event.is_pressed() and (event as InputEventKey).physical_keycode == key


func _is_pad(event: InputEvent, button: JoyButton) -> bool:
	return event is InputEventJoypadButton and event.is_pressed() and (event as InputEventJoypadButton).button_index == button
