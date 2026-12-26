class_name NTTestHill
## A straight line over one hill, with the ground under it, for trying the climbing rules.

const STEEPEST := 0.1
const LENGTH := 560.0
const SPACING := 10.0
## The slope up starts and ends here, and the one down does the same, in meters along the line.
const UP := Vector2(120.0, 270.0)
const DOWN := Vector2(330.0, 480.0)
## The slope gets steeper over this many meters.
const BEND := 40.0
const FUEL_DISTANCES: Array[float] = [150.0, 210.0, 290.0]
const HALF_WIDTH := 22.0
const COLOR := Color(0.62, 0.46, 0.3)


## Lays the line on a track and adds the ground to a level. The middle of the hill is the middle of the level.
static func build(level: Node3D, track: NTTrack) -> void:
	var line := Curve3D.new()
	line.bake_interval = 0.1
	# The track works out what is up by itself, and on a straight slope Godot prints rounding errors about it.
	line.up_vector_enabled = false
	var height := 0.0
	for index in int(LENGTH / SPACING) + 1:
		var handle := Vector3(1.0, _get_slope(index * SPACING), 0.0) * SPACING / 3.0
		line.add_point(Vector3(index * SPACING - LENGTH * 0.5, height, 0.0), -handle, handle)
		for meter in int(SPACING):
			height += _get_slope(index * SPACING + meter + 0.5)
	track.use_curve(line)
	level.add_child(_make_ground(track))


static func _get_slope(distance: float) -> float:
	return STEEPEST * (_get_share(distance, UP) - _get_share(distance, DOWN))


static func _get_share(distance: float, from_to: Vector2) -> float:
	return minf(clampf((distance - from_to.x) / BEND, 0.0, 1.0), clampf((from_to.y - distance) / BEND, 0.0, 1.0))


static func _make_ground(track: NTTrack) -> StaticBody3D:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	# Without groups that share corners, every face gets its own flat light.
	tool.set_smooth_group(-1)
	var count := int(track.get_length() / 2.0)
	var rows: Array[PackedVector3Array] = []
	for index in count + 1:
		var top := track.get_point_at(track.get_length() * index / count) + Vector3.DOWN * NTTrain.RAIL_ABOVE_GROUND
		# The sides go out twice as far as they go down, so heroes can run up them.
		var spread := HALF_WIDTH + (top.y + 1.0) * 2.5
		rows.append(PackedVector3Array([
			Vector3(top.x, -1.24, -spread), Vector3(top.x, top.y, -HALF_WIDTH),
			Vector3(top.x, top.y, HALF_WIDTH), Vector3(top.x, -1.24, spread)]))
	for index in count:
		for side in 3:
			var near := rows[index]
			var far := rows[index + 1]
			for corner: Vector3 in [near[side], far[side], far[side + 1], near[side], far[side + 1], near[side + 1]]:
				tool.add_vertex(corner)
	tool.generate_normals()
	var mesh := tool.commit()

	var ground := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	shape.shape = mesh.create_trimesh_shape()
	ground.add_child(shape)
	var picture := MeshInstance3D.new()
	picture.mesh = mesh
	var material := StandardMaterial3D.new()
	material.albedo_color = COLOR
	material.roughness = 1.0
	picture.material_override = material
	ground.add_child(picture)
	return ground
