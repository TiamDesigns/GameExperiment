class_name NTModel
## Puts models from Art/ into the game with the game's look, their simple collision and their attachment points.
##
## In a model file, a mesh called UCX_... is a collision shape and an empty called SOCKET_... is an attachment point.
## Godot's own .glb files are turned to face +X. Their collision shapes come from Godot's import, their attachment points are called
## Socket_..., and they keep their own materials, which train_look/nt_look.gd paints.
## In an .fbx file, the material M_Some_Name uses the pictures T_Some_Name_D.png (color) and T_Some_Name_E.png (glow, optional) next to the model.

## The .glb files face -Z, and in the game the front is +X.
const GLB_TO_GAME := Basis(Vector3.BACK, Vector3.UP, Vector3.LEFT)
## The .fbx models are made with Z up. This turns that into Godot's Y up, which the attachment points still need.
const MODEL_TO_GAME := Basis(Vector3.RIGHT, Vector3.FORWARD, Vector3.UP)

static var _models: Dictionary[String, NTModel] = {}
static var _materials: Dictionary[String, ShaderMaterial] = {}

var _meshes: Array[Mesh] = []
var _mesh_places: Array[Transform3D] = []
var _mesh_materials: Array[ShaderMaterial] = []
var _shapes: Array[ConvexPolygonShape3D] = []
var _sockets: Dictionary[String, Transform3D] = {}
## Turns the directions of an attachment point into the game's.
var _to_game := Basis.IDENTITY


## Adds a model to a parent and returns the new node. If the parent is a physics body, the collision goes on it too.
## The place is in the parent's space. Use is_solid = false for something nobody should bump into.
## The meshes go under looks_parent if there is one. It has to sit in the same place as the parent.
static func add_to(parent: Node3D, scene: PackedScene, place := Transform3D.IDENTITY, is_solid := true, looks_parent: Node3D = null) -> Node3D:
	var model := _read(scene)
	var looks := Node3D.new()
	looks.transform = place
	(looks_parent if looks_parent != null else parent).add_child(looks)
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
		var is_glb := path.ends_with(".glb")
		model._to_game = GLB_TO_GAME if is_glb else MODEL_TO_GAME.inverse()
		model._collect(root, Transform3D(GLB_TO_GAME, Vector3.ZERO) if is_glb else Transform3D.IDENTITY, path.get_base_dir())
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
			var material := mesh.surface_get_material(0) as BaseMaterial3D
			_mesh_materials.append(null if material.albedo_texture != null else _get_material(material.resource_name, folder))
	elif node is CollisionShape3D and (node as CollisionShape3D).shape is ConvexPolygonShape3D:
		var shape := ConvexPolygonShape3D.new()
		shape.points = place * ((node as CollisionShape3D).shape as ConvexPolygonShape3D).points
		_shapes.append(shape)
	elif node_name.to_upper().begins_with("SOCKET_"):
		_sockets[node_name.substr("SOCKET_".length())] = Transform3D(place.basis.orthonormalized() * _to_game.inverse(), place.origin)
	for child in node.get_children():
		_collect(child, place, folder)


static func _get_material(material_name: String, folder: String) -> ShaderMaterial:
	var picture := folder.path_join("T_" + material_name.trim_prefix("M_"))
	if not _materials.has(picture):
		var glow := picture + "_E.png"
		_materials[picture] = NTLook.textured_material(load(picture + "_D.png"), load(glow) if ResourceLoader.exists(glow) else null)
	return _materials[picture]
