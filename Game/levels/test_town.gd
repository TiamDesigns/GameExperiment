extends Node3D
## TiamDesigns's night town with the game's train standing in it, to walk through with a hero.
##
## The town comes from train_look/scenes/night_town.tscn. The game's own train, track and camera take the place of the ones in that scene.

const TOWN: PackedScene = preload("res://train_look/scenes/night_town.tscn")
const REPLACED: Array[String] = ["Train", "Track", "Effects", "ArtCamera"]
const WORLD_LAYER := 1
## Heroes walk through plants, flat planks and far hills.
const NOT_SOLID: Array[String] = ["Plant", "Planks", "Hills", "GrassTufts"]

@onready var _hero: NTHero = $Hero
@onready var _train: NTTrain = $Train
@onready var _goals_label: Label = $Panel/Margin/Goals
@onready var _prompt: Label = $Prompt


func _ready() -> void:
	_add_town()
	_hero.global_position = _train.get_ladder_point(NTLadder.new(0, true, true), -NTTrain.RAIL_ABOVE_GROUND + 0.02, 3.0)
	_hero.reset_physics_interpolation()
	($HeroCamera as NTHeroCamera).jump_to_targets()
	_goals_label.text = "%s\n%s" % [tr("Test.Town.Title"), tr("Test.Heroes.Controls")]


func _process(_delta: float) -> void:
	var action := _hero.get_action_text()
	_prompt.visible = action != ""
	if _prompt.visible:
		_prompt.text = "E: " + tr(action)
		var head := _hero.get_global_transform_interpolated().origin + Vector3.UP * 2.4
		_prompt.position = get_viewport().get_camera_3d().unproject_position(head) - Vector2(_prompt.size.x * 0.5, _prompt.size.y)


func _add_town() -> void:
	var town := TOWN.instantiate() as Node3D
	for part in REPLACED:
		town.get_node(part).free()
	for light in town.get_node("SpiritAura").get_children():
		if not light is OmniLight3D:
			light.free()
	# The scene was made for a train that faces -Z.
	town.basis = NTModel.GLB_TO_GAME
	add_child(town)
	_make_solid(town.get_node("Ground") as MeshInstance3D)
	for thing in town.get_node("Town").get_children():
		if NOT_SOLID.any(func(start: String) -> bool: return thing.name.begins_with(start)):
			continue
		if thing is MeshInstance3D:
			_make_solid(thing as MeshInstance3D)
		for mesh: MeshInstance3D in thing.find_children("*", "MeshInstance3D", true, false):
			_make_solid(mesh)


## The town models have no collision yet, so this uses the shape of everything except leaves.
func _make_solid(picture: MeshInstance3D) -> void:
	var corners := PackedVector3Array()
	for surface in picture.mesh.get_surface_count():
		var material := picture.mesh.surface_get_material(surface) as BaseMaterial3D
		if material != null and material.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED:
			continue
		var arrays := picture.mesh.surface_get_arrays(surface)
		var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		if arrays[Mesh.ARRAY_INDEX] == null:
			corners.append_array(points)
			continue
		for index: int in arrays[Mesh.ARRAY_INDEX]:
			corners.append(points[index])
	if corners.is_empty():
		return
	var shape := ConcavePolygonShape3D.new()
	shape.backface_collision = true
	shape.set_faces(corners)
	var solid := CollisionShape3D.new()
	solid.shape = shape
	var body := StaticBody3D.new()
	body.collision_layer = WORLD_LAYER
	body.add_child(solid)
	picture.add_child(body)
