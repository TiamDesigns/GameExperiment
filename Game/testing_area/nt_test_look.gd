class_name NTTestLook
extends RefCounted
## Gives models the painted light and ink outline, and passes slider values on to all of them.

const PAINT := preload("res://testing_area/shaders/paint.gdshader")
const INK := preload("res://testing_area/shaders/ink.gdshader")
const SILHOUETTE := preload("res://testing_area/shaders/silhouette.gdshader")

## Glowing materials have no texture. Colors and strengths come from GLOWS in nt_look.py.
const GLOWS: Dictionary[String, Color] = {
	"glowamber": Color("ffb347"), "glowteal": Color("5fe6f0"), "glowdim": Color("1b4046"),
	"glowdimviolet": Color("382946"), "glowviolet": Color("c58bff"), "glowmist": Color("227f8d"), "glowfire": Color("ff7a32"),
}

## Tiam's own paint for the train. It stays as it is, only the see-through part is added.
const TRAIN_PAINT := preload("res://train_look/shaders/nt_paint.gdshader")

var scenery_paint: Array[ShaderMaterial] = []
var train_paint: Array[ShaderMaterial] = []
var hero_paint: Array[ShaderMaterial] = []
var hero_ink: Array[ShaderMaterial] = []
var hero_shape: Array[ShaderMaterial] = []

var _train_shader: Shader
var _made: Dictionary[Material, ShaderMaterial] = {}


## Replaces every material under `root`. Models that share a material keep sharing one.
func dress(root: Node, is_hero: bool) -> void:
	for node: Node in root.find_children("*", "MeshInstance3D", true, false):
		var mesh_node := node as MeshInstance3D
		for surface: int in mesh_node.mesh.get_surface_count():
			var source := mesh_node.get_active_material(surface) as BaseMaterial3D
			if source != null:
				mesh_node.set_surface_override_material(surface, _paint_for(source, is_hero))


func set_on(materials: Array[ShaderMaterial], parameter: StringName, value: Variant) -> void:
	for material: ShaderMaterial in materials:
		material.set_shader_parameter(parameter, value)


## Lets the walls of a train open like the scenery. Call it once the train has painted itself.
func open_train(train: Node) -> void:
	var shader := _see_through_train_paint()
	if shader == null:
		return
	for node: Node in train.find_children("*", "MeshInstance3D", true, false):
		var mesh_node := node as MeshInstance3D
		for surface: int in mesh_node.mesh.get_surface_count() if mesh_node.mesh != null else 0:
			var source := mesh_node.get_active_material(surface) as ShaderMaterial
			if source == null or source.shader != TRAIN_PAINT:
				continue
			if not _made.has(source):
				var paint := source.duplicate() as ShaderMaterial
				paint.shader = shader
				_made[source] = paint
				train_paint.append(paint)
			mesh_node.set_surface_override_material(surface, _made[source])


## Tiam's shader with three lines added, so that later changes to it arrive here by themselves.
func _see_through_train_paint() -> Shader:
	if _train_shader != null:
		return _train_shader
	var code := TRAIN_PAINT.code
	var changes: Dictionary[String, String] = {
		"void vertex() {": "#include \"res://testing_area/shaders/see_through.gdshaderinc\"\nvarying vec3 see_world;\nvoid vertex() { see_world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;",
		"void fragment() {": """void fragment() {
	float solid = IN_SHADOW_PASS ? 1.0 : solidness(see_world, VERTEX.z, SCREEN_UV, VIEWPORT_SIZE, VIEW_MATRIX, PROJECTION_MATRIX);
	if (solid < 1.0 && solid <= dither_step(FRAGCOORD.xy)) discard;""",
		"ROUGHNESS = mix(0.55, 1.0, object_id);": "ROUGHNESS = solid < 1.0 ? 0.2 : mix(0.55, 1.0, object_id);",
	}
	for part: String in changes:
		if code.count(part) != 1:
			push_warning("Tiam's train paint has changed, so walls can't open in the train.")
			return null
		code = code.replace(part, changes[part])
	for file: String in ["nt_light.gdshaderinc", "nt_noise.gdshaderinc"]:
		code = code.replace("\"%s\"" % file, "\"res://train_look/shaders/%s\"" % file)
	_train_shader = Shader.new()
	_train_shader.code = code
	return _train_shader


## For the values that everything a hero can be behind shares.
func set_see_through(parameter: StringName, value: Variant) -> void:
	set_on(scenery_paint, parameter, value)
	set_on(train_paint, parameter, value)


func _paint_for(source: BaseMaterial3D, is_hero: bool) -> ShaderMaterial:
	if _made.has(source):
		return _made[source]
	var paint := ShaderMaterial.new()
	paint.shader = PAINT
	paint.set_shader_parameter(&"is_scenery", not is_hero)
	var glow_name := source.resource_name.trim_prefix("M_").get_slice(".", 0)
	if GLOWS.has(glow_name):
		paint.set_shader_parameter(&"tint", GLOWS[glow_name])
		paint.set_shader_parameter(&"glow_color", GLOWS[glow_name])
	elif source.albedo_texture != null:
		paint.set_shader_parameter(&"paint", source.albedo_texture)
	else:
		paint.set_shader_parameter(&"tint", source.albedo_color)
	if source.emission_enabled and source.emission_texture != null:
		paint.set_shader_parameter(&"glow_map", source.emission_texture)
	if is_hero:
		# The lines around scenery are drawn over the whole picture by the camera, as in the game.
		var ink := ShaderMaterial.new()
		ink.shader = INK
		ink.set_shader_parameter(&"is_scenery", false)
		paint.next_pass = ink
		var shape := ShaderMaterial.new()
		shape.shader = SILHOUETTE
		ink.next_pass = shape
		hero_paint.append(paint)
		hero_ink.append(ink)
		hero_shape.append(shape)
	else:
		scenery_paint.append(paint)
	_made[source] = paint
	return paint
