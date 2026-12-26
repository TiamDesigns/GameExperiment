extends SceneTree
## Wraps every environment model in train_look/env/Models/ in a ready-to-place scene in models/, with the painted look on it.
## Run: godot --headless -s train_look/tools/build_models.gd
const R := "res://train_look/"
const SRC := R + "env/Models/"

func _init() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(R + "models"))
	for f in DirAccess.get_files_at(SRC):
		if f.ends_with(".glb"):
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
	var ps := PackedScene.new()
	ps.pack(root)
	ResourceSaver.save(ps, R + "models/" + n + ".tscn")
	root.free()
