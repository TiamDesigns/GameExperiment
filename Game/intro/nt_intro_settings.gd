class_name NTIntroSettings
## Reads intro_settings.json: the difficulties, the heroes, the scene after the intro and how long the camera moves take.

const FILE := "res://intro/intro_settings.json"

static var _values: Dictionary = {}


static func get_values() -> Dictionary:
	if _values.is_empty():
		_values = JSON.parse_string(FileAccess.get_file_as_string(FILE))
	return _values


static func get_seconds(what: String) -> float:
	return float(get_values()[what + "_seconds"])


static func get_difficulty_ids() -> Array[String]:
	return _get_ids("difficulties")


static func get_hero_ids() -> Array[String]:
	return _get_ids("heroes")


## Returns the numbers of a difficulty, or an empty dictionary if there is no such difficulty.
## fog_speed, enemy_strength and fuel multiply the game's normal values.
static func get_difficulty(id: String) -> Dictionary:
	return _find("difficulties", id)


static func get_accent(hero: String) -> Color:
	return Color(_find("heroes", hero)["accent"] as String)


## Returns the finished model of a hero, or null if it isn't on this PC. The * in the settings stands for the name of a design.
static func load_hero_model(hero: String) -> PackedScene:
	var pattern := _find("heroes", hero)["model"] as String
	for file in ResourceLoader.list_directory(pattern.get_base_dir()):
		if file.match(pattern.get_file()):
			return load(pattern.get_base_dir().path_join(file)) as PackedScene
	return null


## Returns the first scene in the list that exists, so the intro works before and after the whole trip is merged.
static func get_next_scene() -> String:
	for scene: String in get_values()["next_scenes"]:
		if ResourceLoader.exists(scene):
			return scene
	return ""


static func _get_ids(list: String) -> Array[String]:
	var ids: Array[String] = []
	for entry: Dictionary in get_values()[list]:
		ids.append(entry["id"] as String)
	return ids


static func _find(list: String, id: String) -> Dictionary:
	for entry: Dictionary in get_values()[list]:
		if entry["id"] == id:
			return entry
	return {}
