@tool
class_name NTFurnaceFire
extends Node3D
## The live fire in the engine's pit: flames, sparks and a flickering light over the painted coal.
## It also colors everything the furnace lights, so the pit, the engine's windows and the spirit light always agree:
## orange normally, and blue with the spirit light only during a perfect burn.
## Put it on the coal, with its Z along the train.

## Half the width (X) and length (Z) of the coal bed.
const HALF_SIZE := Vector2(1.2, 2.8)
const BIG_FLAMES := 13
const SMALL_FLAMES := 30
const SPARKS := 26
const FLAME: Shader = preload("res://train_look/shaders/nt_flame.gdshader")
const WARM := Color(1.0, 0.50, 0.16)
const BLUE := Color(0.20, 0.55, 1.0)

## Higher makes the flames taller and brighter. 0 puts the fire out and leaves the windows dark.
@export_range(0.0, 1.5) var level := 1.0:
	set(value):
		level = value
		_dirty = true
## 0 is a normal orange fire. 1 is the blue perfect burn, which also brings the spirit light under the train.
@export_range(0.0, 1.0) var perfect := 0.0:
	set(value):
		perfect = value
		_dirty = true
## The nodes with nt_look.gd that paint the train.
@export var painters: Array[Node3D] = []
## A node with wisps and blue lamps that only show during a perfect burn. It can be empty.
@export var spirit_light: Node3D
## Lets B switch the perfect burn on and off, for looking at it in a scene without a game.
@export var has_test_key := false

var _dirty := true
var _time := 0.0
var _wanted := -1.0
var _flames := ShaderMaterial.new()
var _light := OmniLight3D.new()


func _ready() -> void:
	_flames.shader = FLAME
	var mesh := MeshInstance3D.new()
	mesh.mesh = _make_mesh()
	mesh.material_override = _flames
	mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mesh.extra_cull_margin = 4.0
	add_child(mesh)
	_light.position.y = 1.0
	_light.omni_range = 9.0
	_light.omni_attenuation = 1.4
	add_child(_light)


func _process(delta: float) -> void:
	_time += delta
	if _wanted >= 0.0:
		perfect = move_toward(perfect, _wanted, delta * 1.5)
	# Three waves that never line up look like a real flicker. A perfect burn is steady.
	var flicker := 0.10 * sin(_time * 11.0) + 0.08 * sin(_time * 17.3 + 1.0) + 0.06 * sin(_time * 29.1 + 2.0)
	_light.light_energy = level * 3.2 * (1.0 + flicker * (1.0 - 0.75 * perfect))
	if not _dirty:
		return
	_dirty = false
	_flames.set_shader_parameter("level", level)
	_flames.set_shader_parameter("perfect", perfect)
	_light.light_color = WARM.lerp(BLUE, perfect)
	_light.visible = level > 0.01
	for painter in painters:
		if is_instance_valid(painter):
			painter.set("furnace_level", clampf(level, 0.0, 1.0))
			painter.set("perfect_burn", perfect)
	if spirit_light:
		_show_spirit_light()


func _unhandled_input(event: InputEvent) -> void:
	var key := event as InputEventKey
	if has_test_key and key and key.pressed and not key.echo and key.physical_keycode == KEY_B:
		_wanted = 0.0 if _wanted > 0.5 else 1.0


func _show_spirit_light() -> void:
	spirit_light.visible = perfect > 0.0
	for part in spirit_light.get_children():
		if part is OmniLight3D:
			if not part.has_meta(&"full_energy"):
				part.set_meta(&"full_energy", (part as OmniLight3D).light_energy)
			(part as OmniLight3D).light_energy = float(part.get_meta(&"full_energy")) * perfect
		elif part is MeshInstance3D:
			var wisps := (part as MeshInstance3D).material_override as ShaderMaterial
			if wisps:
				wisps.set_shader_parameter("strength", perfect)


## Every flame and spark in one mesh, so the fire costs one draw.
func _make_mesh() -> Mesh:
	var random := RandomNumberGenerator.new()
	random.seed = 11
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var count := 0
	for index in BIG_FLAMES + SMALL_FLAMES + SPARKS:
		var is_big := index < BIG_FLAMES
		var is_spark := index >= BIG_FLAMES + SMALL_FLAMES
		# The big ones stand in a row down the middle, and the small ones lick up all over the bed.
		var along := (index + 0.5) / BIG_FLAMES * 2.0 - 1.0 if is_big else random.randf_range(-1.0, 1.0)
		var side := random.randf_range(-0.7, 0.7) if is_big else random.randf_range(-0.95, 0.95)
		var at := Vector3(side * HALF_SIZE.x, 0.0, along * HALF_SIZE.y * 0.9)
		var size := random.randf_range(0.55, 1.0) * (1.0 - 0.35 * absf(along)) if is_big else random.randf_range(0.0, 0.32)
		tool.set_color(Color(random.randf(), random.randf() if is_spark else size, 1.0 if is_spark else 0.0))
		for corner: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(0, 1), Vector2(1, 1)]:
			tool.set_uv(corner)
			tool.add_vertex(at)
		for corner: int in [0, 1, 2, 2, 1, 3]:
			tool.add_index(count + corner)
		count += 4
	return tool.commit()
