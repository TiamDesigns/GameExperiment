class_name NTTestSettings
extends RefCounted
## Every slider, switch and choice in the testing area: its name, range and starting value.
##
## To add one: add a line in _init(), then use its id in NTTestingArea._apply(). The panel, saving,
## comparing and the automatic check all read this list.

signal changed(id: String, value: Variant)

const LOOK_FOLDER := "res://testing_area/looks"
const LOOK_FOLDER_EXPORTED := "user://looks"  ## An exported game can't write into res://.

var items: Array[Dictionary] = []
var values: Dictionary[String, Variant] = {}

## The testing area starts from the game's own files, so both always begin the same.
var _game_hero: NTHeroSettings = load("res://heroes/hero_settings.tres")
var _game_camera: NTHeroCameraSettings = load("res://camera/hero_camera_settings.tres")
var _page := ""
var _group := ""


func _init(hero_names: PackedStringArray) -> void:
	_page = "Camera"
	_group = "Position"
	_slider("distance", "Distance", _game_camera.distance, 4, 90, 0.5, "m", "How far the camera is from the hero. The mouse wheel does the same.")
	_slider("down_angle", "Looking down", _game_camera.down_angle_degrees, 5, 89, 1, "°", "0 looks along the ground, 90 looks straight down.")
	_slider("turn", "Turned around the hero", 0, -180, 180, 1, "°", "Drag with the right mouse button to do the same.")
	_slider("fov", "Field of view", _game_camera.field_of_view_degrees, 10, 110, 1, "°", "Measured from side to side. Higher shows more and stretches the edges. Lower flattens the picture.")
	_switch("keep_size", "Keep the hero the same size", false, "While you change the field of view, the distance changes too, so the hero stays the same size. Good for comparing lenses.")
	_switch("flat", "Flat view, no perspective", false, "Things far away stay the same size, as in many strategy games.")
	_slider("aim_height", "Aim height", 0.9, -3, 8, 0.1, "m", "Which height above the hero's feet sits in the middle of the picture.")
	_slider("aim_forward", "Aim ahead of the hero", 0, -10, 10, 0.25, "m", "Moves the hero lower on the screen, so you see more of what is in front.")
	_group = "Following"
	_slider("follow", "Follow speed", _game_camera.follow_speed, 0.5, 30, 0.5, "", "Low drifts behind, high sticks to the hero.")
	_slider("dead_zone", "Free walking space", 0, 0, 8, 0.25, "m", "The hero can move this far before the camera follows.")
	_slider("look_ahead", "Look ahead when moving", 0, 0, 8, 0.25, "m", "The camera leans toward where the hero is going.")
	_switch("steady_jump", "Stay level during jumps", true, "The camera ignores jumps and follows only the ground height.")
	_slider("shake", "Camera shake", 0, 0, 1, 0.05, "", "A constant shake, to feel how strong is too strong.")
	_slider("sway", "Train sway", 0, 0, 1, 0.05, "", "A slow roll, as if the camera rode on the train.")

	_page = "Walls"
	_group = "When something hides the hero"
	_choice("see_mode", "What the wall does", 1, ["Nothing", "Round hole", "Cut the top off", "Fade the whole object", "Camera moves closer"], "What happens to scenery between the camera and the hero.")
	_switch("see_always", "Even when the hero is in view", false, "Keeps the effect open all the time, so you can adjust it anywhere.")
	_slider("see_speed", "Opening speed", 6, 0.5, 30, 0.5, "", "How quickly the wall opens and closes.")
	_slider("left_over", "How much wall stays visible", 0, 0, 0.8, 0.05, "", "0 removes it fully. Higher leaves a see-through ghost.")
	_group = "Round hole"
	_slider("hole_radius", "Hole size", 0.18, 0.03, 0.8, 0.01, "", "Share of the screen's height.")
	_slider("hole_softness", "Soft edge", 0.35, 0, 1, 0.05, "", "0 is a clean circle.")
	_group = "Cut the top off"
	_slider("cut_height", "Cut above the hero's feet", 1.2, 0.2, 6, 0.1, "m", "Everything higher disappears near the hero.")
	_slider("cut_radius", "How far around the hero", 14, 2, 60, 1, "m", "")
	_group = "Colored shape"
	_slider("shape", "Show the hero's shape through walls", 0, 0, 1, 0.05, "", "Works together with any choice above.")
	_color("shape_color", "Shape color", Color("ffd173"))
	_switch("shape_stripes", "Striped", false, "")

	_page = "Lens"
	_group = "Lens"
	_slider("aberration", "Chromatic aberration", 0, 0, 20, 0.25, "px", "Splits red and blue apart toward the corners.")
	_slider("aberration_start", "Where it starts", 0.3, 0, 0.95, 0.05, "", "0 starts in the middle, 0.95 only touches the corners.")
	_slider("bend", "Lens bend", 0, -0.3, 0.3, 0.01, "", "Above 0 bulges outward, below 0 pinches inward.")
	_slider("vignette", "Dark corners", 0, 0, 1, 0.05, "", "")
	_slider("vignette_size", "Dark corners start", 0.6, 0, 1, 0.05, "", "Lower reaches further into the picture.")
	_slider("grain", "Film grain", 0, 0, 0.4, 0.01, "", "")
	_slider("sharpen", "Sharpen", 0, 0, 2, 0.05, "", "")
	_group = "Focus"
	_slider("focus_blur", "Blur what is out of focus", 0, 0, 0.3, 0.01, "", "Real depth blur. The hero always stays sharp.")
	_slider("focus_range", "Sharp area around the hero", 8, 1, 40, 0.5, "m", "")
	_slider("edge_blur", "Miniature blur", 0, 0, 20, 0.5, "px", "Blurs the top and bottom of the screen, so the world looks like a small model.")
	_group = "Ink outline"
	_slider("ink_hero", "Heroes", 3, 0, 8, 0.25, "px", "Tiam's rule is 3 px for heroes and 2 px for scenery, on a 1080p screen.")
	_slider("ink_scenery", "Scenery", 2, 0, 8, 0.25, "px", "")
	_color("ink_color", "Ink color", Color("1a1220"))
	_group = "Picture"
	_choice("smoothing", "Edge smoothing", 2, ["Off", "MSAA 2x", "MSAA 4x", "MSAA 8x", "FXAA", "TAA"], "Removes jagged edges. TAA also smooths the dots in see-through walls, but can smear movement.")
	_slider("render_scale", "Drawing resolution", 1, 0.25, 2, 0.05, "x", "Lower is faster and blurrier.")
	_switch("gray", "Gray check", false, "Shows only light and dark, to see if heroes stand out from the floor.")

	_page = "Light"
	_group = "Sun"
	_slider("sun_height", "Height", 50, 2, 90, 1, "°", "Low gives long shadows.")
	_slider("sun_turn", "Direction", -35, -180, 180, 1, "°", "")
	_slider("sun_energy", "Brightness", 1.5, 0, 5, 0.05, "", "")
	_color("sun_color", "Color", Color("ffeccc"))
	_switch("shadows", "Shadows", true, "")
	_slider("shadow_blur", "Shadow softness", 0.5, 0, 6, 0.1, "", "")
	_group = "Painted light"
	_slider("band_amount", "Hard light bands", 1, 0, 1, 0.05, "", "1 is the three hard steps of Tiam's look, 0 is smooth light.")
	_slider("band_softness", "Band edge", 0.03, 0.005, 0.3, 0.005, "", "")
	_color("shadow_color", "Shadow side color", Color("9c94c9"))
	_slider("shadow_light", "Shadow side brightness", 0.4, 0, 1.5, 0.05, "", "")
	_slider("self_light", "Light painted on heroes", 0.5, 0, 1, 0.05, "", "The hero textures already hold painted light. 1 uses only that, 0 uses only this scene's light.")
	_slider("scenery_saturation", "Scenery color strength", 1, 0, 2, 0.05, "", "Lower makes heroes stand out more.")
	_group = "Surroundings"
	_slider("ambient", "Fill light", 0.45, 0, 2, 0.05, "", "Light that reaches everywhere, even in shadow.")
	_color("ambient_color", "Fill light color", Color("8f87c7"))
	_color("sky_color", "Sky color", Color("8a94b8"))
	_slider("lamps", "Lamps and glowing parts", 0.6, 0, 6, 0.1, "", "")
	_slider("corner_shade", "Corner shading", 0, 0, 6, 0.1, "", "Darkens corners and cracks (SSAO).")
	_switch("bounce", "Bounced light", false, "Light reflects from one surface to another (SDFGI). Heavy on the graphics card.")
	_group = "Fog"
	_slider("fog", "Fog thickness", 0, 0, 0.1, 0.001, "", "")
	_slider("fog_height", "Low fog", 0, 0, 1, 0.02, "", "Fog that lies on the ground.")
	_slider("fog_top", "Low fog reaches up to", 1, -2, 12, 0.25, "m", "")
	_color("fog_color", "Fog color", Color("1c1626"))
	_slider("fog_volume", "Light shafts in fog", 0, 0, 0.1, 0.002, "", "Fog that sun and lamps shine through (volumetric fog). Heavier on the graphics card.")
	_group = "Color"
	_choice("tone", "How bright colors roll off", 0, ["None", "Soft", "Filmic", "ACES", "AgX"], "None keeps the painted colors exactly.")
	_slider("exposure", "Exposure", 1, 0.1, 4, 0.05, "", "")
	_slider("glow", "Glow", 0.3, 0, 3, 0.05, "", "")
	_slider("glow_from", "Glow starts at brightness", 1, 0, 3, 0.05, "", "")
	_slider("contrast", "Contrast", 1, 0.5, 2, 0.02, "", "")
	_slider("saturation", "Color strength", 1, 0, 2, 0.02, "", "")
	_slider("warmth", "Warm or cold", 0, -1, 1, 0.05, "", "")

	_page = "Hero"
	_group = "Who"
	_choice("hero", "Hero", maxi(0, Array(hero_names).find("Mage: Ticket Talisman")), hero_names, "Every .glb file in testing_area/heroes shows up here. Keys [ and ] step through them.")
	_slider("others", "Other heroes nearby", 0, 0, 19, 1, "", "Battles have up to 20 heroes. See if you can still find yours.")
	_switch("others_walk", "They walk around", true, "")
	_group = "Movement, the same numbers as the game"
	_slider("run_speed", "Running speed", _game_hero.run_speed, 0.5, 15, 0.1, "m/s", "")
	_slider("acceleration", "Speeding up and stopping", _game_hero.acceleration, 5, 100, 1, "m/s²", "Low feels heavy and slides, high feels instant.")
	_slider("turn_speed", "Turning speed", _game_hero.turn_speed, 90, 2000, 10, "°/s", "")
	_slider("jump_speed", "Jump strength", _game_hero.jump_speed, 0, 12, 0.1, "m/s", "How fast a jump starts. The text at the top left shows how high that gets.")
	_slider("gravity", "Pull down", _game_hero.gravity, 1, 40, 0.1, "m/s²", "Higher makes jumps shorter and heavier.")
	_slider("air_control", "Steering in the air", _game_hero.air_control, 0, 1, 0.05, "", "")
	_slider("climb_speed", "Climbing speed", _game_hero.climb_speed, 0.5, 10, 0.1, "m/s", "For the ladders on the moving train.")
	_slider("train_speed", "Speed of the moving train", 4, 0, 20, 0.1, "m/s", "")
	_group = "Body movement"
	_slider("bob", "Step bounce", 0.08, 0, 0.4, 0.01, "m", "The models have no walk animation yet, so this only hints at steps.")
	_slider("step_length", "Step length", 1.3, 0.4, 4, 0.1, "m", "")
	_slider("rock", "Side to side rock", 5, 0, 25, 0.5, "°", "")
	_slider("lean", "Lean into movement", 6, 0, 30, 0.5, "°", "")
	_slider("squash", "Squash on landing", 0.15, 0, 0.5, 0.01, "", "")
	_group = "World"
	_slider("time_scale", "Game speed", 1, 0.05, 2, 0.05, "x", "Try the slow motion from the design.")
	_switch("grid", "Measuring grid", false, "Thin lines every 1 m, thick lines every 5 m.")
	_switch("show_town", "Show the town", true, "")
	_switch("show_train", "Show the parked train", true, "")


func item(id: String) -> Dictionary:
	for entry: Dictionary in items:
		if entry.id == id:
			return entry
	return {}


func number(id: String) -> float:
	return float(values[id])


## Clamps to the slider's range, so a hand-edited look file can't break the scene.
func change(id: String, value: Variant) -> void:
	var entry := item(id)
	if entry.is_empty():
		push_warning("Unknown testing area setting: %s" % id)
		return
	match entry.kind:
		"slider":
			value = clampf(float(value), entry.low, entry.high)
		"choice":
			value = clampi(int(value), 0, entry.options.size() - 1)
		"switch":
			value = bool(value)
		"color":
			value = value if value is Color else Color(str(value))
	if values[id] == value:
		return
	values[id] = value
	changed.emit(id, value)


func reset() -> void:
	for entry: Dictionary in items:
		change(entry.id, entry.start)


## Only what differs from the start, so a look stays short and readable. The hero is stored by name.
func to_text() -> String:
	var out := {}
	for entry: Dictionary in items:
		var value: Variant = values[entry.id]
		if value == entry.start:
			continue
		if value is Color:
			value = "#" + (value as Color).to_html(false)
		elif entry.id == "hero":
			value = entry.options[value]
		elif value is float:
			value = snappedf(value, 0.0001)
		out[entry.id] = value
	return JSON.stringify(out, "\t")


## Returns false and changes nothing if the text isn't a look.
func from_text(text: String) -> bool:
	var parser := JSON.new()
	if parser.parse(text) != OK or not parser.data is Dictionary:
		return false
	var data: Dictionary = parser.data
	for entry: Dictionary in items:
		var value: Variant = data.get(entry.id, entry.start)
		if entry.id == "hero":
			# A look without a hero keeps the one on screen.
			var index := Array(entry.options).find(data.get("hero", ""))
			value = index if index >= 0 else values.hero
		change(entry.id, value)
	return true


static func look_folder() -> String:
	return LOOK_FOLDER_EXPORTED if OS.has_feature("template") else LOOK_FOLDER


static func look_names() -> PackedStringArray:
	var names := PackedStringArray()
	for folder: String in [LOOK_FOLDER, LOOK_FOLDER_EXPORTED]:
		if not DirAccess.dir_exists_absolute(folder):
			continue
		for file: String in DirAccess.get_files_at(folder):
			if file.ends_with(".json") and not names.has(file.get_basename()):
				names.append(file.get_basename())
	names.sort()
	return names


func save_look(look_name: String) -> Error:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(look_folder()))
	var file := FileAccess.open(look_folder().path_join(look_name.validate_filename() + ".json"), FileAccess.WRITE)
	if file == null:
		return FileAccess.get_open_error()
	file.store_string(to_text() + "\n")
	return OK


func load_look(look_name: String) -> bool:
	for folder: String in [look_folder(), LOOK_FOLDER]:
		var path := folder.path_join(look_name + ".json")
		if FileAccess.file_exists(path):
			return from_text(FileAccess.get_file_as_string(path))
	return false


func _add(entry: Dictionary) -> void:
	entry.merge({"page": _page, "group": _group})
	items.append(entry)
	values[entry.id] = entry.start


func _slider(id: String, label: String, start: float, low: float, high: float, step: float, unit: String, tip: String) -> void:
	_add({"id": id, "label": label, "kind": "slider", "start": start, "low": low, "high": high, "step": step, "unit": unit, "tip": tip})


func _switch(id: String, label: String, start: bool, tip: String) -> void:
	_add({"id": id, "label": label, "kind": "switch", "start": start, "tip": tip})


func _choice(id: String, label: String, start: int, options: PackedStringArray, tip: String) -> void:
	_add({"id": id, "label": label, "kind": "choice", "start": start, "options": options, "tip": tip})


func _color(id: String, label: String, start: Color) -> void:
	_add({"id": id, "label": label, "kind": "color", "start": start, "tip": ""})
