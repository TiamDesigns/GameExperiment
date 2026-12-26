class_name NTTestPanel
extends PanelContainer
## The slider panel on the right side. It builds itself from NTTestSettings.

signal go_to(place: int)
signal message(text: String)

const LABEL_COLOR := Color("cfc6da")
const CHANGED_COLOR := Color("ffd173")

var settings: NTTestSettings

var _refresh: Dictionary[String, Callable] = {}
var _looks: OptionButton
var _look_name: LineEdit


## True while the person types a number or name, so letters don't walk the hero.
static func is_typing(viewport: Viewport) -> bool:
	return viewport.gui_get_focus_owner() is LineEdit


func build(new_settings: NTTestSettings, places: PackedStringArray) -> void:
	settings = new_settings
	theme = _make_theme()
	set_anchors_and_offsets_preset(Control.PRESET_RIGHT_WIDE)
	offset_left = -470
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 8)
	add_child(column)
	column.add_child(_place_row(places))
	var tabs := TabContainer.new()
	tabs.size_flags_vertical = Control.SIZE_EXPAND_FILL
	tabs.get_tab_bar().focus_mode = Control.FOCUS_NONE
	column.add_child(tabs)
	var page: VBoxContainer
	var group := ""
	for item: Dictionary in settings.items:
		if tabs.get_child_count() == 0 or tabs.get_child(-1).name != item.page:
			page = _add_page(tabs, item.page)
			group = ""
		if item.group != group:
			group = item.group
			var title := Label.new()
			title.text = group.to_upper()
			title.add_theme_font_size_override("font_size", 13)
			title.add_theme_color_override("font_color", Color("9a8fb0"))
			title.custom_minimum_size.y = 30
			title.vertical_alignment = VERTICAL_ALIGNMENT_BOTTOM
			page.add_child(title)
		page.add_child(_add_row(item))
	column.add_child(_look_box())
	settings.changed.connect(func(id: String, _value: Variant) -> void: _refresh[id].call())


func _add_page(tabs: TabContainer, title: String) -> VBoxContainer:
	var scroll := ScrollContainer.new()
	scroll.name = title
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	tabs.add_child(scroll)
	var page := VBoxContainer.new()
	page.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	page.add_theme_constant_override("separation", 2)
	scroll.add_child(page)
	return page


func _add_row(item: Dictionary) -> Control:
	var id: String = item.id
	var row := HBoxContainer.new()
	row.custom_minimum_size.y = 30
	row.tooltip_text = item.tip
	var label := Label.new()
	label.text = item.label
	label.custom_minimum_size.x = 190
	label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	label.clip_text = true
	label.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	label.mouse_filter = Control.MOUSE_FILTER_PASS
	label.tooltip_text = item.label + ("\n" + item.tip if item.tip != "" else "")
	row.add_child(label)

	var show_value: Callable
	match item.kind:
		"slider":
			var slider := HSlider.new()
			slider.min_value = item.low
			slider.max_value = item.high
			slider.step = item.step
			slider.custom_minimum_size.x = 118
			slider.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			slider.focus_mode = Control.FOCUS_NONE
			slider.scrollable = false
			var typed := LineEdit.new()
			typed.custom_minimum_size.x = 74
			typed.alignment = HORIZONTAL_ALIGNMENT_RIGHT
			typed.select_all_on_focus = true
			slider.value_changed.connect(func(value: float) -> void: settings.change(id, value))
			var accept := func() -> void:
				var text := typed.text.strip_edges().get_slice(" ", 0).replace(",", ".")
				if text.is_valid_float():
					settings.change(id, text.to_float())
				_refresh[id].call()
			typed.text_submitted.connect(func(_text: String) -> void: typed.release_focus())
			typed.focus_exited.connect(accept)
			row.add_child(slider)
			row.add_child(typed)
			show_value = func() -> void:
				slider.set_value_no_signal(settings.values[id])
				if not typed.has_focus():
					typed.text = (str(snappedf(settings.number(id), 0.001)) + " " + item.unit).strip_edges()
		"switch":
			var check := CheckButton.new()
			check.focus_mode = Control.FOCUS_NONE
			check.toggled.connect(func(on: bool) -> void: settings.change(id, on))
			row.add_child(check)
			show_value = func() -> void: check.set_pressed_no_signal(settings.values[id])
		"choice":
			var menu := OptionButton.new()
			menu.focus_mode = Control.FOCUS_NONE
			menu.custom_minimum_size.x = 190
			menu.clip_text = true
			for option: String in item.options:
				menu.add_item(option)
			menu.item_selected.connect(func(index: int) -> void: settings.change(id, index))
			row.add_child(menu)
			show_value = func() -> void: menu.select(settings.values[id])
		"color":
			var picker := ColorPickerButton.new()
			picker.custom_minimum_size = Vector2(74, 24)
			picker.focus_mode = Control.FOCUS_NONE
			picker.edit_alpha = false
			picker.color_changed.connect(func(color: Color) -> void: settings.change(id, color))
			row.add_child(picker)
			show_value = func() -> void: picker.color = settings.values[id]

	var back := Button.new()
	back.text = "↺"
	back.flat = true
	back.focus_mode = Control.FOCUS_NONE
	back.custom_minimum_size.x = 26
	back.tooltip_text = "Back to the starting value"
	back.pressed.connect(func() -> void: settings.change(id, item.start))
	row.add_child(back)

	_refresh[id] = func() -> void:
		show_value.call()
		var is_changed: bool = settings.values[id] != item.start
		label.add_theme_color_override("font_color", CHANGED_COLOR if is_changed else LABEL_COLOR)
		back.modulate.a = 1.0 if is_changed else 0.0
		back.mouse_filter = Control.MOUSE_FILTER_STOP if is_changed else Control.MOUSE_FILTER_IGNORE
	_refresh[id].call()
	return row


func _place_row(places: PackedStringArray) -> Control:
	var box := HFlowContainer.new()
	for i: int in places.size():
		var button := _button("%d %s" % [i + 1, places[i]], "Go there. Key %d does the same." % (i + 1))
		button.pressed.connect(func() -> void: go_to.emit(i))
		box.add_child(button)
	return box


func _look_box() -> Control:
	var box := VBoxContainer.new()
	var first := HBoxContainer.new()
	_looks = OptionButton.new()
	_looks.focus_mode = Control.FOCUS_NONE
	_looks.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_looks.clip_text = true
	_looks.tooltip_text = "Saved looks: every slider value under one name"
	_looks.item_selected.connect(func(index: int) -> void:
		if index > 0 and settings.load_look(_looks.get_item_text(index)):
			message.emit("Loaded “%s”" % _looks.get_item_text(index)))
	first.add_child(_looks)
	var start := _button("Start values", "Puts every slider back")
	start.pressed.connect(func() -> void:
		settings.reset()
		_looks.select(0))
	first.add_child(start)
	box.add_child(first)

	var second := HBoxContainer.new()
	_look_name = LineEdit.new()
	_look_name.placeholder_text = "Name this look"
	_look_name.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	second.add_child(_look_name)
	var save := _button("Save", "Saves every changed slider as a small text file in testing_area/looks")
	save.pressed.connect(_save)
	_look_name.text_submitted.connect(func(_text: String) -> void: _save())
	second.add_child(save)
	var copy := _button("Copy", "Copies the changed values as text, to send to someone")
	copy.pressed.connect(func() -> void:
		DisplayServer.clipboard_set(settings.to_text())
		message.emit("Copied. Paste it in a message or in another testing area."))
	second.add_child(copy)
	var paste := _button("Paste", "Uses values that someone copied")
	paste.pressed.connect(func() -> void:
		message.emit("Values pasted" if settings.from_text(DisplayServer.clipboard_get()) else "The clipboard has no copied values"))
	second.add_child(paste)
	box.add_child(second)
	_list_looks("")
	return box


func _save() -> void:
	_look_name.release_focus()
	var look := _look_name.text.strip_edges().validate_filename()
	if look == "":
		message.emit("Type a name first")
		return
	var result := settings.save_look(look)
	message.emit("Saved “%s”" % look if result == OK else "Couldn't save: %s" % error_string(result))
	_list_looks(look)


func _list_looks(chosen: String) -> void:
	_looks.clear()
	_looks.add_item("Saved looks…")
	for look: String in NTTestSettings.look_names():
		_looks.add_item(look)
		if look == chosen:
			_looks.select(_looks.item_count - 1)


func _button(text: String, tip: String) -> Button:
	var button := Button.new()
	button.text = text
	button.tooltip_text = tip
	button.focus_mode = Control.FOCUS_NONE
	return button


func _make_theme() -> Theme:
	var made := Theme.new()
	made.default_font_size = 15
	var back := StyleBoxFlat.new()
	back.bg_color = Color(0.085, 0.065, 0.11, 0.94)
	back.set_content_margin_all(12)
	made.set_stylebox("panel", "PanelContainer", back)
	var empty := StyleBoxEmpty.new()
	empty.content_margin_top = 6
	made.set_stylebox("panel", "TabContainer", empty)
	for state: Array in [["normal", "2b2338"], ["hover", "3b3050"], ["pressed", "54416f"]]:
		var box := StyleBoxFlat.new()
		box.bg_color = Color(state[1] as String)
		box.set_corner_radius_all(4)
		box.content_margin_left = 9
		box.content_margin_right = 9
		box.content_margin_top = 4
		box.content_margin_bottom = 4
		for kind: String in ["Button", "OptionButton"]:
			made.set_stylebox(state[0], kind, box)
		if state[0] == "normal":
			made.set_stylebox("normal", "LineEdit", box)
	var track := StyleBoxFlat.new()
	track.bg_color = Color("40354f")
	track.set_corner_radius_all(3)
	track.content_margin_top = 3
	track.content_margin_bottom = 3
	made.set_stylebox("slider", "HSlider", track)
	var filled := track.duplicate() as StyleBoxFlat
	filled.bg_color = Color("9d83c9")
	made.set_stylebox("grabber_area", "HSlider", filled)
	made.set_stylebox("grabber_area_highlight", "HSlider", filled)
	return made
