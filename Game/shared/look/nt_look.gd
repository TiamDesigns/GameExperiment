class_name NTLook
## Makes placeholder shapes and materials in the game's look, until the real models are used.

const TOON: Shader = preload("res://shared/look/toon.gdshader")
const OUTLINE: Shader = preload("res://shared/look/outline.gdshader")
const SCENERY_LINE_PIXELS := 2.0
## Heroes and enemies get a thicker line, so they stand out.
const HERO_LINE_PIXELS := 3.0

static var _materials: Dictionary[String, ShaderMaterial] = {}


## Returns a material with light bands and an outline. The same color and width share one material.
static func material(color: Color, line_pixels := SCENERY_LINE_PIXELS) -> ShaderMaterial:
	var key := "%s %s" % [color.to_html(), line_pixels]
	if not _materials.has(key):
		var toon := _make_material(line_pixels)
		toon.set_shader_parameter("color", color)
		_materials[key] = toon
	return _materials[key]


## Returns a new material with the pictures of a model. The glow can be null.
static func textured_material(color_texture: Texture2D, glow_texture: Texture2D, line_pixels := SCENERY_LINE_PIXELS) -> ShaderMaterial:
	var toon := _make_material(line_pixels)
	toon.set_shader_parameter("color_texture", color_texture)
	if glow_texture != null:
		toon.set_shader_parameter("glow_texture", glow_texture)
	return toon


static func _make_material(line_pixels: float) -> ShaderMaterial:
	var toon := ShaderMaterial.new()
	toon.shader = TOON
	if line_pixels > 0.0:
		var outline := ShaderMaterial.new()
		outline.shader = OUTLINE
		outline.set_shader_parameter("width_pixels", line_pixels)
		toon.next_pass = outline
	return toon


## Adds a box to a parent. The center and size are in meters.
static func add_box(parent: Node3D, center: Vector3, size: Vector3, color: Color, line_pixels := SCENERY_LINE_PIXELS) -> MeshInstance3D:
	var mesh := BoxMesh.new()
	mesh.size = size
	return add_mesh(parent, mesh, center, color, line_pixels)


## Adds any mesh to a parent. The center is in meters.
static func add_mesh(parent: Node3D, mesh: Mesh, center: Vector3, color: Color, line_pixels := SCENERY_LINE_PIXELS) -> MeshInstance3D:
	var instance := MeshInstance3D.new()
	instance.mesh = mesh
	instance.material_override = material(color, line_pixels)
	instance.position = center
	parent.add_child(instance)
	return instance
