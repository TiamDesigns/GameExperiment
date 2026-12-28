class_name NTShapeMaker
extends RefCounted
## Builds one mesh out of simple shapes: boxes, tubes that follow a line, and shapes turned like on a lathe.
## Every point keeps a color, its place on the piece in meters (UV), and how much it glows and sways (UV2).

var color := Color.WHITE
var glow := 0.0
var sway := 0.0

var _points := PackedVector3Array()
var _normals := PackedVector3Array()
var _colors := PackedColorArray()
var _uvs := PackedVector2Array()
var _uv2s := PackedVector2Array()


func paint(new_color: Color, new_glow := 0.0, new_sway := 0.0) -> NTShapeMaker:
	color = new_color
	glow = new_glow
	sway = new_sway
	return self


## Returns everything made so far as one mesh.
func make_mesh(material: Material = null) -> ArrayMesh:
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = _points
	arrays[Mesh.ARRAY_NORMAL] = _normals
	arrays[Mesh.ARRAY_COLOR] = _colors
	arrays[Mesh.ARRAY_TEX_UV] = _uvs
	arrays[Mesh.ARRAY_TEX_UV2] = _uv2s
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	mesh.surface_set_material(0, material)
	return mesh


func add_to(parent: Node3D, material: Material, casts_shadow := true) -> MeshInstance3D:
	var picture := MeshInstance3D.new()
	picture.mesh = make_mesh(material)
	if not casts_shadow:
		picture.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(picture)
	return picture


## Adds a flat four-cornered face. The corners go around it, and the face looks the way of out.
## Each corner can have a color of its own, which blends over the face.
func quad(corners: Array[Vector3], out: Vector3, size := Vector2.ONE, colors: Array[Color] = []) -> void:
	var normal := (corners[1] - corners[0]).cross(corners[2] - corners[0]).normalized()
	if normal.dot(out) < 0.0:
		normal = -normal
	var uvs: Array[Vector2] = [Vector2.ZERO, Vector2(size.x, 0.0), size, Vector2(0.0, size.y)]
	smooth_quad(corners, [normal, normal, normal, normal], uvs, colors)


## Adds a face whose corners each have their own direction, so it looks round.
func smooth_quad(corners: Array[Vector3], normals: Array[Vector3], uvs: Array[Vector2], colors: Array[Color] = []) -> void:
	for order: Array in [[0, 1, 2], [0, 2, 3]]:
		var cross := (corners[order[1]] - corners[order[0]]).cross(corners[order[2]] - corners[order[0]])
		# Godot shows the side on which the corners go clockwise.
		if cross.dot(normals[order[0]] + normals[order[1]] + normals[order[2]]) > 0.0:
			order = [order[0], order[2], order[1]]
		for index: int in order:
			_points.append(corners[index])
			_normals.append(normals[index])
			_colors.append(color if colors.is_empty() else colors[index])
			_uvs.append(uvs[index])
			_uv2s.append(Vector2(glow, sway))


## Adds a box with its middle at a place. Its strokes run along its longest side.
func box(place: Transform3D, size: Vector3, taper := 1.0) -> void:
	var half := size * 0.5
	for axis in 3:
		for side: float in [-1.0, 1.0]:
			var a := (axis + 1) % 3
			var b := (axis + 2) % 3
			if size[a] < size[b]:
				var swap := a
				a = b
				b = swap
			var corners: Array[Vector3] = []
			for corner: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
				var point := Vector3.ZERO
				point[axis] = side * half[axis]
				point[a] = corner.x * half[a]
				point[b] = corner.y * half[b]
				if point.y > 0.0:
					point.x *= taper
					point.z *= taper
				corners.append(place * point)
			var out := Vector3.ZERO
			out[axis] = side
			quad(corners, place.basis * out, Vector2(size[a], size[b]))


func box_at(center: Vector3, size: Vector3, taper := 1.0) -> void:
	box(Transform3D(Basis.IDENTITY, center), size, taper)


## Turns an outline around the upright axis of a place. The outline holds (radius, height) from bottom to top.
func lathe(place: Transform3D, outline: PackedVector2Array, sides := 20, squash := Vector2.ONE) -> void:
	for ring in outline.size() - 1:
		var low := outline[ring]
		var high := outline[ring + 1]
		for side in sides:
			var corners: Array[Vector3] = []
			var normals: Array[Vector3] = []
			var uvs: Array[Vector2] = []
			for corner: Vector2i in [Vector2i(0, 0), Vector2i(1, 0), Vector2i(1, 1), Vector2i(0, 1)]:
				var angle := TAU * (side + corner.x) / sides
				var at := high if corner.y == 1 else low
				var around := Vector3(sin(angle) * squash.x, 0.0, cos(angle) * squash.y)
				corners.append(place * (around * at.x + Vector3.UP * at.y))
				var slope := _get_slope(outline, ring + corner.y)
				normals.append((place.basis * Vector3(sin(angle) * slope.y / squash.x, -slope.x, cos(angle) * slope.y / squash.y)).normalized())
				uvs.append(Vector2(at.y, angle * at.x))
			if corners[0].is_equal_approx(corners[1]):
				corners[0] = corners[3].lerp(corners[1], 0.999)
			smooth_quad(corners, normals, uvs)


func ball(center: Vector3, size: Vector3, tilt := Basis.IDENTITY) -> void:
	var outline := PackedVector2Array()
	for index in 9:
		var angle := PI * index / 8.0
		outline.append(Vector2(sin(angle), -cos(angle)) * 0.5)
	lathe(Transform3D(tilt * Basis.from_scale(size), center), outline, 16)


## Adds a round tube through some points. Each point has its own radius. A flat tube (thin below 1) makes a ribbon.
func tube(line: PackedVector3Array, radii: PackedFloat32Array, sides := 10, thin := 1.0, wide_way := Vector3.ZERO) -> void:
	var frames: Array[Transform3D] = []
	for index in line.size():
		var along := (line[mini(index + 1, line.size() - 1)] - line[maxi(index - 1, 0)]).normalized()
		var wide := wide_way
		if wide == Vector3.ZERO or absf(wide.normalized().dot(along)) > 0.98:
			wide = Vector3.RIGHT if absf(along.x) < 0.8 else Vector3.BACK
		wide = (wide - along * wide.dot(along)).normalized()
		frames.append(Transform3D(Basis(wide, along, wide.cross(along)), line[index]))
	var length := 0.0
	for index in line.size() - 1:
		var next_length := length + line[index].distance_to(line[index + 1])
		for side in sides:
			var corners: Array[Vector3] = []
			var normals: Array[Vector3] = []
			var uvs: Array[Vector2] = []
			for corner: Vector2i in [Vector2i(0, 0), Vector2i(1, 0), Vector2i(1, 1), Vector2i(0, 1)]:
				var angle := TAU * (side + corner.x) / sides
				var frame := frames[index + corner.y]
				var radius := radii[index + corner.y]
				corners.append(frame * (Vector3(sin(angle), 0.0, cos(angle) * thin) * radius))
				normals.append((frame.basis * Vector3(sin(angle) * thin, 0.0, cos(angle))).normalized())
				uvs.append(Vector2(next_length if corner.y == 1 else length, angle * radius))
			smooth_quad(corners, normals, uvs)
		length = next_length
	for end: int in [0, line.size() - 1]:
		if radii[end] > 0.004:
			_cap(frames[end], radii[end], sides, thin, -1.0 if end == 0 else 1.0)


## A smooth curve through some points, for tubes.
static func bend(points: PackedVector3Array, steps := 6) -> PackedVector3Array:
	var line := PackedVector3Array()
	for index in points.size() - 1:
		for step in steps:
			line.append(points[index].cubic_interpolate(points[index + 1], points[maxi(index - 1, 0)], points[mini(index + 2, points.size() - 1)], float(step) / steps))
	line.append(points[-1])
	return line


## Radii that change evenly between some values, for a line with this many points.
static func spread(values: PackedFloat32Array, count: int) -> PackedFloat32Array:
	var radii := PackedFloat32Array()
	for index in count:
		var at := float(index) / maxi(count - 1, 1) * (values.size() - 1)
		var from := mini(int(at), values.size() - 2)
		radii.append(lerpf(values[from], values[from + 1], at - from))
	return radii


func _cap(frame: Transform3D, radius: float, sides: int, thin: float, way: float) -> void:
	var out := frame.basis.y * way
	@warning_ignore("integer_division")
	for side in sides / 2:
		var corners: Array[Vector3] = [frame.origin]
		for step in 3:
			var angle := TAU * (side * 2 + step) / sides
			corners.append(frame * (Vector3(sin(angle), 0.0, cos(angle) * thin) * radius))
		smooth_quad(corners, [out, out, out, out], [Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO])


## The direction of the outline at one of its points, as (radius, height).
static func _get_slope(outline: PackedVector2Array, index: int) -> Vector2:
	var slope := outline[mini(index + 1, outline.size() - 1)] - outline[maxi(index - 1, 0)]
	return slope.normalized() if slope.length() > 0.0001 else Vector2.UP * -1.0
