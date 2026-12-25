extends SceneTree
## Turns every GLB in src/ into a ready-to-place scene in models/, with the shared painted materials.
## Run: godot --headless -s train_look/tools/build_models.gd
const R := "res://train_look/"
const GLOW := {
	"glowamber": ["ffa53c", 2.4], "glowfire": ["ff6a1e", 3.0], "glowteal": ["35d8ff", 2.6], "glowdim": ["3b8f9c", 0.8],
	"glowviolet": ["c58bff", 1.6], "glowdimviolet": ["7d5a9c", 0.8], "glowmist": ["1f9fc8", 1.3]}
var paint: Shader = load(R + "shaders/nt_paint.gdshader")
var glow: Shader = load(R + "shaders/nt_glow.gdshader")
var cache := {}

func _init() -> void:
	for d in ["models", "meshes", "materials"]: DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(R + d))
	for f in DirAccess.get_files_at(R + "src"):
		if f.ends_with(".glb"):
			build(f.get_basename())
	quit()

func material(slot: String, model: String) -> Material:
	var key := slot
	if cache.has(key): return cache[key]
	var m := ShaderMaterial.new()
	for g in GLOW:
		if slot.ends_with(g) and slot.contains("glow"):
			m.shader = glow
			m.set_shader_parameter("glow_color", Color(GLOW[g][0]))
			m.set_shader_parameter("energy", GLOW[g][1])
	if m.shader == null:
		m.shader = paint
		var base := R + "textures/T_" + model
		if slot.begins_with("M_Train_"):
			base = R + "textures/T_Train_" + slot.trim_prefix("M_Train_")
			m.set_shader_parameter("glint", 0.35)
		if ResourceLoader.exists(base + "_D.png"): m.set_shader_parameter("albedo_tex", load(base + "_D.png"))
		else: push_warning("no texture for " + slot + " at " + base)
		if ResourceLoader.exists(base + "_E.png"): m.set_shader_parameter("emission_tex", load(base + "_E.png"))
		m.set_shader_parameter("leaves", slot.begins_with("M_Foliage"))
	var p := R + "materials/" + slot + ".tres"
	ResourceSaver.save(m, p)
	cache[key] = load(p)
	return cache[key]

func build(n: String) -> void:
	var src: Node = (load(R + "src/" + n + ".glb") as PackedScene).instantiate()
	var root := Node3D.new()
	root.name = n
	var count := 0
	for mi: MeshInstance3D in src.find_children("*", "MeshInstance3D", true, false):
		var o := MeshInstance3D.new()
		o.name = mi.name
		var mesh: ArrayMesh = mi.mesh.duplicate()
		var t := mi.transform
		var par := mi.get_parent()
		while par is Node3D:
			t = (par as Node3D).transform * t
			par = par.get_parent()
		o.transform = t
		for s in mi.mesh.get_surface_count():
			var slot: String = mi.mesh.surface_get_material(s).resource_name
			mesh.surface_set_material(s, material(slot, n.trim_prefix("SM_")))
		var mp := R + "meshes/" + n + ("" if count == 0 else "_%d" % count) + ".res"
		count += 1
		ResourceSaver.save(mesh, mp, ResourceSaver.FLAG_COMPRESS)
		o.mesh = load(mp)
		root.add_child(o)
		o.owner = root
	var ps := PackedScene.new()
	ps.pack(root)
	ResourceSaver.save(ps, R + "models/" + n + ".tscn")
	src.free(); root.free()
