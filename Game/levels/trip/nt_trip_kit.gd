class_name NTTripKit
extends Node3D
## Hands out finished models with the painted look, for placing many at once. Every model is read and painted one time.

const PAINTER: GDScript = preload("res://train_look/nt_look.gd")
const MODELS := "res://train_look/env/Models/SM_%s.glb"

var _models: Dictionary[String, Array] = {}


## Adds many copies of a model to a parent. Places are in the parent's space.
func add_many(parent: Node3D, model: String, places: Array[Transform3D], seen_from := 0.0, has_shadow := true) -> void:
	if places.is_empty():
		return
	for part: Array in _get_model(model):
		var many := MultiMesh.new()
		many.transform_format = MultiMesh.TRANSFORM_3D
		many.mesh = part[0]
		many.instance_count = places.size()
		for index in places.size():
			many.set_instance_transform(index, places[index] * (part[1] as Transform3D))
		var instance := MultiMeshInstance3D.new()
		instance.multimesh = many
		instance.visibility_range_end = seen_from
		if not has_shadow:
			instance.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		parent.add_child(instance)


## Adds one copy, with a solid body if it should stop heroes.
func add_one(parent: Node3D, model: String, place: Transform3D, is_solid := true) -> void:
	add_many(parent, model, [place])
	if not is_solid:
		return
	var body := StaticBody3D.new()
	body.transform = place
	for part: Array in _get_model(model):
		var shape := CollisionShape3D.new()
		shape.shape = part[2]
		shape.transform = part[1]
		body.add_child(shape)
	parent.add_child(body)


## Returns the meshes of a model, each with its place and a simple solid shape.
func _get_model(model: String) -> Array:
	if not _models.has(model):
		var painter := PAINTER.new() as Node3D
		painter.set("emission_energy", 1.9)
		painter.set("soft_paint", true)
		var scene := (load(MODELS % model) as PackedScene).instantiate() as Node3D
		painter.add_child(scene)
		# The painter does its work when it enters the tree.
		add_child(painter)
		var parts: Array = []
		for picture: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
			var mesh := picture.mesh.duplicate() as Mesh
			for surface in mesh.get_surface_count():
				mesh.surface_set_material(surface, picture.get_active_material(surface))
			var place := Transform3D.IDENTITY
			var node: Node = picture
			while node != painter:
				place = (node as Node3D).transform * place
				node = node.get_parent()
			parts.append([mesh, place, picture.mesh.create_convex_shape(true, true)])
		remove_child(painter)
		painter.queue_free()
		_models[model] = parts
	return _models[model]
