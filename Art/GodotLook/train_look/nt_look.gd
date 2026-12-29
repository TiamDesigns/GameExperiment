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
## The blue light under the train at its brightest. It only shows during a perfect burn. 0 turns it off for good.
@export_range(0.0, 4.0) var aura_strength := 1.0
## How bright the engine's furnace burns. 0 leaves its windows and coal dark.
@export_range(0.0, 1.0) var furnace_level := 1.0:
	set(value):
		furnace_level = value
		_show_furnace()
## 0 is a normal orange fire. 1 is a perfect burn: blue windows and coal, and the blue light under the train.
@export_range(0.0, 1.0) var perfect_burn := 0.0:
	set(value):
		perfect_burn = value
		_show_furnace()

const AURA := preload("res://train_look/shaders/nt_aura.gdshader")
const WISP := preload("res://train_look/shaders/nt_wisp.gdshader")
const SOFT := "res://train_look/soft/"
const PAINT := preload("res://train_look/shaders/nt_paint.gdshader")
## The materials whose metal map marks what the furnace lights: the engine, and the boiler with its fire grille.
const FURNACES: Array[String] = ["M_Train_Engine", "M_Train_DeckParts"]
const LEAVES := preload("res://train_look/shaders/nt_leaves.gdshader")
const VEIL := preload("res://train_look/shaders/nt_veil.gdshader")
var _made := {}
var _furnaces: Array[ShaderMaterial] = []
## Every part of the light under the train, and its materials.
var _spirit_light: Array[MeshInstance3D] = []
var _spirit_materials: Array[ShaderMaterial] = []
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
				_spirit_light.append(mi)
				continue
			if glow and glow.shader == WISP:
				_spirit_light.append(mi)
				_spirit_materials.append(glow)
				continue
			var old := mi.get_active_material(s) as BaseMaterial3D
			if old:
				mi.set_surface_override_material(s, _painted(old))
	_show_furnace()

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
		if FURNACES.any(func(part: String) -> bool: return part in old.resource_name):
			m.set_shader_parameter("has_furnace", true)
			_furnaces.append(m)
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
	_spirit_materials.append(m)
	_made[old] = m
	return m

## Passes the state of the fire on to the painted engine and the light under the train.
func _show_furnace() -> void:
	for m in _furnaces:
		m.set_shader_parameter("furnace_level", furnace_level)
		m.set_shader_parameter("perfect_burn", perfect_burn)
	for mi in _spirit_light:
		mi.visible = aura_strength * perfect_burn > 0.0
	for m in _spirit_materials:
		m.set_shader_parameter("strength", aura_strength * perfect_burn)
