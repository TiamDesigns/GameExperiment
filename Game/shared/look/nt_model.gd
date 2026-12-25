class_name NTModel
## Puts models from Art/ into the game with the game's look, their simple collision and their attachment points.
##
## In a model file, a mesh called UCX_... is a collision shape and an empty called SOCKET_... is an attachment point.
## The material M_Some_Name uses the pictures T_Some_Name_D.png (color) and T_Some_Name_E.png (glow, optional) next to the model.

## Models are made with Z up. This turns that into Godot's Y up, which the attachment points still need.
const MODEL_TO_GAME := Basis(Vector3.RIGHT, Vector3.FORWARD, Vector3.UP)

static var _models: Dictionary[String, NTModel] = {}
static var _materials: Dictionary[String, ShaderMaterial] = {}

var _meshes: Array[Mesh] = []
var _mesh_places: Array[Transform3D] = []
var _mesh_materials: Array[ShaderMaterial] = []
var _shapes: Array[ConvexPolygonShape3D] = []
var _sockets: Dictionary[String, Transform3D] = {}


## Adds a model to a parent and returns the new node. If the parent is a physics body, the collision goes on it too.
## The place is in the parent's space. Use is_solid = false for something nobody should bump into.
static func add_to(parent: Node3D, scene: PackedScene, place := Transform3D.IDENTITY, is_solid := true) -> Node3D:
	var model := _read(scene)
	var looks := Node3D.new()
	looks.transform = place
	parent.add_child(looks)
	for index in model._meshes.size():
		var instance := MeshInstance3D.new()
		instance.mesh = model._meshes[index]
		instance.transform = model._mesh_places[index]
		instance.material_override = model._mesh_materials[index]
		looks.add_child(instance)
	if is_solid and parent is CollisionObject3D:
		for shape in model._shapes:
			var solid := CollisionShape3D.new()
			solid.shape = shape
			solid.transform = place
			parent.add_child(solid)
	return looks


## Returns an attachment point in the model's space, without the "SOCKET_" in its name.
## Reports an error and returns the origin if the model doesn't have it.
static func get_socket(scene: PackedScene, socket: String) -> Transform3D:
	var model := _read(scene)
	if not model._sockets.has(socket):
		push_error("%s has no attachment point called %s." % [scene.resource_path, socket])
	return model._sockets.get(socket, Transform3D.IDENTITY)


## Reads a model once and keeps it, because every car uses the same parts.
static func _read(scene: PackedScene) -> NTModel:
	var path := scene.resource_path
	if not _models.has(path):
		var model := NTModel.new()
		var root := scene.instantiate()
		model._collect(root, Transform3D.IDENTITY, path.get_base_dir())
		root.free()
		_models[path] = model
	return _models[path]


func _collect(node: Node, above: Transform3D, folder: String) -> void:
	var place := above * (node as Node3D).transform if node is Node3D else above
	var node_name := String(node.name)
	if node is MeshInstance3D:
		var mesh := (node as MeshInstance3D).mesh
		if node_name.begins_with("UCX_"):
			# The points take the place and scale with them, so the shape itself needs neither.
			var shape := ConvexPolygonShape3D.new()
			shape.points = place * (mesh.create_convex_shape() as ConvexPolygonShape3D).points
			_shapes.append(shape)
		else:
			_meshes.append(mesh)
			_mesh_places.append(place)
			_mesh_materials.append(_get_material(mesh.surface_get_material(0).resource_name, folder))
	elif node_name.begins_with("SOCKET_"):
		_sockets[node_name.trim_prefix("SOCKET_")] = Transform3D(place.basis.orthonormalized() * MODEL_TO_GAME.inverse(), place.origin)
	for child in node.get_children():
		_collect(child, place, folder)


static func _get_material(material_name: String, folder: String) -> ShaderMaterial:
	var picture := folder.path_join("T_" + material_name.trim_prefix("M_"))
	if not _materials.has(picture):
		var glow := picture + "_E.png"
		_materials[picture] = NTLook.textured_material(load(picture + "_D.png"), load(glow) if ResourceLoader.exists(glow) else null)
	return _materials[picture]
