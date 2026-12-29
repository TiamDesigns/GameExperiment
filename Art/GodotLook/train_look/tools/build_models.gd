extends SceneTree
## Wraps every environment model in train_look/env/Models/ in a ready-to-place scene in models/, with the painted look on it.
## Run: godot --headless -s train_look/tools/build_models.gd
## Names after "--" build only those: ... -s train_look/tools/build_models.gd -- House_Yurt Town_Windmill
const R := "res://train_look/"
const SRC := R + "env/Models/"

func _init() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(R + "models"))
	var only := OS.get_cmdline_user_args()
	for f in DirAccess.get_files_at(SRC):
		if f.ends_with(".glb") and (only.is_empty() or f.get_basename().trim_prefix("SM_") in only):
			build(f.get_basename().trim_prefix("SM_"))
	quit()

func build(n: String) -> void:
	var root := Node3D.new()
	root.name = n
	root.set_script(load(R + "nt_look.gd"))
	# The same brass shine the train has at night. 1.35 suits daylight.
	root.set("shine", 1.15)
	root.set("shine_color", Color(1.0, 0.80, 0.52))
	root.set("emission_energy", 1.9)
	var model: Node3D = (load(SRC + "SM_" + n + ".glb") as PackedScene).instantiate()
	root.add_child(model)
	model.owner = root
	# Buildings with rooms get doors that open and people can live in them.
	if model.find_child("Room1", true, false):
		var house := Node3D.new()
		house.name = "House"
		house.set_script(load(R + "nt_house.gd"))
		root.add_child(house)
		house.owner = root
	var ps := PackedScene.new()
	ps.pack(root)
	ResourceSaver.save(ps, R + "models/" + n + ".tscn")
	root.free()
