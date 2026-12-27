@tool
class_name NTLook
extends Node3D
## Gives every ordinary model below this node the painted look: stepped light, tinted shadows and ink-ready surfaces.
## Put any imported .glb under it. Textures and glow maps are kept. Models that already use a shader are left alone.

## Higher gives metal a stronger painted glint.
@export_range(0.0, 2.0) var glint := 0.35
## Higher pushes painted light and dark strokes apart.
@export_range(0.5, 2.0) var contrast := 1.0
@export_range(0.0, 2.0) var saturation := 1.0
@export var tint := Color.WHITE
## Higher makes painted-on lamps and fires brighter.
@export_range(0.0, 16.0) var emission_energy := 2.5
## Higher makes the engine's amber glass look more brightly lit by the fire behind it.
@export_range(0.0, 8.0) var glass_glow := 0.0

## Higher makes bronze and polished steel shine more. It uses the model's metal map, or the bronze color if there is none.
@export_range(0.0, 3.0) var shine := 0.0
## Color of the sky or lamplight that metal reflects.
@export var shine_color := Color(1.0, 0.86, 0.62)
## Higher adds more dark streaks and rust to steel. Brass and wood stay clean.
@export_range(0.0, 2.0) var weather := 0.0
## Uses the calmer copies of the color textures in soft/, where bricks, planks and stains are mostly painted out. Textures without a copy stay as they are.
@export var soft_paint := false
## The blue light under the train. 0 turns it off.
@export_range(0.0, 4.0) var aura_strength := 1.0

const AURA := preload("res://train_look/shaders/nt_aura.gdshader")
const SOFT := "res://train_look/soft/"
const PAINT := preload("res://train_look/shaders/nt_paint.gdshader")
const LEAVES := preload("res://train_look/shaders/nt_leaves.gdshader")
const VEIL := preload("res://train_look/shaders/nt_veil.gdshader")
var _made := {}
static var _count := 0
## This object's number for the ink pass, 0 to 1. Lines are drawn between objects with different numbers.
var _object_id := 1.0

func _ready() -> void:
	# Golden ratio steps keep objects placed one after another far apart in number.
	_count += 1
	_object_id = fposmod(_count * 0.618034, 1.0)
	for mi: MeshInstance3D in find_children("*", "MeshInstance3D", true, false):
		if mi.mesh == null:
			continue
		for s in mi.mesh.get_surface_count():
			var glow := mi.get_active_material(s) as ShaderMaterial
			if glow and glow.get_shader_parameter("aura_texture"):
				mi.set_surface_override_material(s, _aura(glow))
				mi.visible = aura_strength > 0.0
				continue
			var old := mi.get_active_material(s) as BaseMaterial3D
			if old:
				mi.set_surface_override_material(s, _painted(old))

func _painted(old: BaseMaterial3D) -> ShaderMaterial:
	if _made.has(old):
		return _made[old]
	var m := ShaderMaterial.new()
	if old.resource_name == "M_Env_Veil":
		# The sheet of light inside a gateway.
		m.shader = VEIL
		_made[old] = m
		return m
	if old.transparency == BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR:
		# Cut-out leaves: shared texture, tinted by the model's vertex colors.
		m.shader = LEAVES
		m.set_shader_parameter("object_id", _object_id)
		m.set_shader_parameter("albedo_tex", old.albedo_texture)
		m.set_shader_parameter("tint", old.albedo_color * tint)
		m.set_shader_parameter("contrast", contrast)
		m.set_shader_parameter("saturation", saturation)
		_made[old] = m
		return m
	m.shader = PAINT
	m.set_shader_parameter("object_id", _object_id)
	m.set_shader_parameter("albedo_tex", _softened(old.albedo_texture) if soft_paint else old.albedo_texture)
	m.set_shader_parameter("tint", old.albedo_color * tint)
	if old.emission_enabled:
		m.set_shader_parameter("emission_tex", old.emission_texture)
	m.set_shader_parameter("emission_energy", emission_energy)
	m.set_shader_parameter("glass_glow", glass_glow)
	m.set_shader_parameter("glint", glint)
	m.set_shader_parameter("shine", shine)
	m.set_shader_parameter("shine_color", shine_color)
	if old.metallic_texture:
		m.set_shader_parameter("metal_tex", old.metallic_texture)
		m.set_shader_parameter("has_metal_map", true)
	elif old.resource_name.begins_with("M_Painted_") or old.resource_name.begins_with("M_Env_"):
		# Environment models without a map have no metal, so their warm wood must not be taken for bronze.
		m.set_shader_parameter("has_metal_map", true)
	m.set_shader_parameter("weather", weather)
	m.set_shader_parameter("contrast", contrast)
	m.set_shader_parameter("saturation", saturation)
	_made[old] = m
	return m

func _softened(texture: Texture2D) -> Texture2D:
	if texture == null:
		return null
	var soft := SOFT + texture.resource_path.get_file().get_basename() + ".jpg"
	return load(soft) if ResourceLoader.exists(soft) else texture

func _aura(old: ShaderMaterial) -> ShaderMaterial:
	if _made.has(old):
		return _made[old]
	var m := ShaderMaterial.new()
	m.shader = AURA
	m.set_shader_parameter("aura_texture", old.get_shader_parameter("aura_texture"))
	m.set_shader_parameter("strength", aura_strength)
	_made[old] = m
	return m
