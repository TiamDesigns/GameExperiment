@tool
extends EditorScenePostImport
## Runs once when Godot imports a model for the testing area. Set it as the model's import script.
##
## - Collision shapes named for Unreal (UCX_...) become hidden Godot collision shapes. Models without any
##   get collision from their own surface, so heroes can't walk through houses.
## - Each corner's averaged direction is stored in the second UV set. The outline shader pushes along it,
##   so the ink line has no gaps on sharp edges.

const MERGE_STEP := 0.001  ## Corners closer than this, in meters, count as the same point.


func _post_import(scene: Node) -> Object:
	var visible_meshes: Array[MeshInstance3D] = []
	var hull_count := 0
	for node: Node in scene.find_children("*", "MeshInstance3D", true, false):
		var mesh_node := node as MeshInstance3D
		if mesh_node.name.begins_with("UCX_"):
			hull_count += 1
			_add_body(scene, mesh_node, mesh_node.mesh.create_convex_shape(true, false))
			mesh_node.get_parent().remove_child(mesh_node)
			mesh_node.free()
		else:
			visible_meshes.append(mesh_node)
	for mesh_node: MeshInstance3D in visible_meshes:
		if hull_count == 0:
			_add_body(scene, mesh_node, mesh_node.mesh.create_trimesh_shape())
		mesh_node.mesh = _with_outline_directions(mesh_node.mesh as ArrayMesh, _place_in_scene(scene, mesh_node).basis.get_scale().x)
	return scene


func _add_body(scene: Node, source: MeshInstance3D, shape: Shape3D) -> void:
	var place := _place_in_scene(scene, source)
	# Physics shapes can't be scaled, so the scale goes into the points instead.
	if shape is ConvexPolygonShape3D:
		var points := (shape as ConvexPolygonShape3D).points
		for i: int in points.size():
			points[i] = place * points[i]
		(shape as ConvexPolygonShape3D).points = points
	elif shape is ConcavePolygonShape3D:
		var faces := (shape as ConcavePolygonShape3D).get_faces()
		for i: int in faces.size():
			faces[i] = place * faces[i]
		(shape as ConcavePolygonShape3D).set_faces(faces)
	var body := scene.get_node_or_null("Collision") as StaticBody3D
	if body == null:
		body = StaticBody3D.new()
		body.name = "Collision"
		scene.add_child(body)
		body.owner = scene
	var holder := CollisionShape3D.new()
	holder.shape = shape
	holder.name = "Shape"
	body.add_child(holder, true)
	holder.owner = scene


func _place_in_scene(scene: Node, node: Node3D) -> Transform3D:
	var place := Transform3D.IDENTITY
	var step: Node = node
	while step != scene:
		place = (step as Node3D).transform * place
		step = step.get_parent()
	return place


## `size` is how many meters one unit of the mesh is. Some models are stored in centimeters.
func _with_outline_directions(mesh: ArrayMesh, size: float) -> ArrayMesh:
	var merge := MERGE_STEP / size
	var sums: Dictionary[Vector3i, Vector3] = {}
	for surface: int in mesh.get_surface_count():
		var arrays := mesh.surface_get_arrays(surface)
		var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
		for t: int in range(0, indices.size(), 3):
			var a := points[indices[t]]
			var b := points[indices[t + 1]]
			var c := points[indices[t + 2]]
			var face := (c - a).cross(b - a).normalized()
			for corner: Array in [[a, b, c], [b, c, a], [c, a, b]]:
				var p: Vector3 = corner[0]
				var angle := ((corner[1] as Vector3) - p).angle_to((corner[2] as Vector3) - p)
				var key := Vector3i((p / merge).round())
				sums[key] = sums.get(key, Vector3.ZERO) + face * angle
	var result := ArrayMesh.new()
	for surface: int in mesh.get_surface_count():
		var arrays := mesh.surface_get_arrays(surface)
		var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var normals: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
		var directions := PackedVector2Array()
		directions.resize(points.size())
		for i: int in points.size():
			var direction: Vector3 = sums.get(Vector3i((points[i] / merge).round()), normals[i])
			# Two back-to-back faces cancel out. Their own direction works better there.
			directions[i] = (direction.normalized() if direction.length() > 0.05 else normals[i]).octahedron_encode()
		arrays[Mesh.ARRAY_TEX_UV2] = directions
		result.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		result.surface_set_material(surface, mesh.surface_get_material(surface))
		result.surface_set_name(surface, mesh.surface_get_name(surface))
	return result
