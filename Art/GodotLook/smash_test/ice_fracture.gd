class_name NTIceFracture
extends RefCounted
## Cuts a solid shape into pieces that fit together exactly, like broken ice.
## Every shape and piece is convex, so the physics engine can use it as it is.
## A shape is an Array of faces. A face is [points in order (PackedVector3Array), true if it is a fresh break].

## Width in metres of the bright worn edge painted round each face.
const EDGE_WIDTH_M := 0.07
const TINY := 0.0001


## A box with its corners and edges knocked off. size is in metres, and the box stands on y = 0.
static func rough_block(size: Vector3, rng: RandomNumberGenerator, cuts := 14) -> Array:
	var h := size * 0.5
	var shape := box_shape(AABB(Vector3(-h.x, 0.0, -h.z), size))
	var middle := Vector3(0.0, h.y, 0.0)
	for i in cuts:
		var d := Vector3(rng.randf_range(-1, 1), rng.randf_range(-0.15, 1.1), rng.randf_range(-1, 1)).normalized()
		# How far the box reaches in this direction. Cutting a little short of it takes off a corner.
		var reach := absf(d.x) * h.x + absf(d.y) * h.y + absf(d.z) * h.z
		shape = clip(shape, Plane(d, d.dot(middle) + reach * rng.randf_range(0.68, 0.86)), false)
	return shape


## Keeps the part of the shape behind the plane. fresh marks the new face as a break.
static func clip(shape: Array, plane: Plane, fresh := true) -> Array:
	var kept: Array = []
	var rim := PackedVector3Array()
	var was_cut := false
	for face: Array in shape:
		var points: PackedVector3Array = face[0]
		var out := PackedVector3Array()
		var count := points.size()
		for i in count:
			var a := points[i]
			var b := points[(i + 1) % count]
			var da := plane.distance_to(a)
			var db := plane.distance_to(b)
			if da <= TINY: out.append(a)
			else: was_cut = true
			if (da > TINY and db < -TINY) or (da < -TINY and db > TINY):
				var p := a.lerp(b, da / (da - db))
				out.append(p)
				rim.append(p)
			elif absf(da) <= TINY:
				rim.append(a)
		if out.size() >= 3: kept.append([out, face[1]])
	if not was_cut: return shape
	if kept.is_empty(): return []
	var cap := _in_order(rim, plane.normal)
	if cap.size() >= 3: kept.append([cap, fresh])
	return kept


## Sorts the points of a flat face round its middle and drops repeats. Faces run clockwise seen from outside, as Godot wants.
static func _in_order(points: PackedVector3Array, normal: Vector3) -> PackedVector3Array:
	var single: Array[Vector3] = []
	var middle := Vector3.ZERO
	for p in points:
		if not single.any(func(q: Vector3) -> bool: return q.distance_squared_to(p) < 0.000001):
			single.append(p)
			middle += p
	if single.size() < 3: return PackedVector3Array()
	middle /= single.size()
	var u := normal.cross(Vector3.UP if absf(normal.y) < 0.9 else Vector3.RIGHT).normalized()
	var v := normal.cross(u)
	single.sort_custom(func(a: Vector3, b: Vector3) -> bool:
		return atan2((a - middle).dot(v), (a - middle).dot(u)) > atan2((b - middle).dot(v), (b - middle).dot(u)))
	return PackedVector3Array(single)


## Breaks a shape into about count pieces. hit is where it was struck.
## cluster from 0 to 1: higher makes more small pieces near the hit. grain stretches pieces: a small number makes them long that way.
static func break_up(shape: Array, count: int, hit: Vector3, cluster: float, grain: Vector3, rng: RandomNumberGenerator) -> Array:
	var box := bounds(shape)
	var seeds: Array[Vector3] = []
	var tries := 0
	while seeds.size() < count and tries < count * 40:
		tries += 1
		var p := box.position + Vector3(rng.randf(), rng.randf(), rng.randf()) * box.size
		if rng.randf() < cluster: p = p.lerp(hit, rng.randf_range(0.35, 0.85))
		if contains(shape, p): seeds.append(p)
	var pieces: Array = []
	for i in seeds.size():
		var here := seeds[i]
		var near: Array[Vector3] = seeds.duplicate()
		near.remove_at(i)
		near.sort_custom(func(a: Vector3, b: Vector3) -> bool:
			return ((a - here) * grain).length_squared() < ((b - here) * grain).length_squared())
		var piece := shape
		for other in near:
			# Halfway between two seeds, measured in the stretched space, is still a flat plane.
			var n := (other - here) * grain * grain
			piece = clip(piece, Plane(n.normalized(), n.normalized().dot((here + other) * 0.5)))
			if piece.is_empty(): break
			var reach := 0.0
			for face: Array in piece:
				for p: Vector3 in face[0]: reach = maxf(reach, ((p - here) * grain).length())
			if ((other - here) * grain).length() > reach * 2.0: break
		if piece.size() >= 4: pieces.append(piece)
	return pieces


static func bounds(shape: Array) -> AABB:
	var box := AABB(shape[0][0][0], Vector3.ZERO)
	for face: Array in shape:
		for p: Vector3 in face[0]: box = box.expand(p)
	return box


static func contains(shape: Array, at: Vector3) -> bool:
	for face: Array in shape:
		if (at - face[0][0]).dot(face_normal(face[0])) > 0.0: return false
	return true


static func face_normal(points: PackedVector3Array) -> Vector3:
	var n := Vector3.ZERO
	for i in points.size():
		n += (points[(i + 1) % points.size()] - points[0]).cross(points[i] - points[0])
	return n.normalized()


## Volume in cubic metres, and the middle of the mass, as [volume, middle].
static func volume(shape: Array) -> Array:
	var origin: Vector3 = shape[0][0][0]
	var total := 0.0
	var middle := Vector3.ZERO
	for face: Array in shape:
		var points: PackedVector3Array = face[0]
		for i in range(1, points.size() - 1):
			var a := points[0] - origin
			var b := points[i] - origin
			var c := points[i + 1] - origin
			var part := a.dot(c.cross(b)) / 6.0
			total += part
			middle += (a + b + c) * 0.25 * part
	if total < 0.0000001: return [0.0, origin]
	return [total, origin + middle / total]


static func corners(shape: Array, middle: Vector3, scale := 1.0) -> PackedVector3Array:
	var out := PackedVector3Array()
	for face: Array in shape:
		for p: Vector3 in face[0]: out.append((p - middle) * scale)
	return out


## Turns the convex parts of a ready-cut model into shapes. Each MeshInstance3D below root is one part.
## Faces that touch another part are marked as fresh breaks.
static func from_model(root: Node3D) -> Array:
	var shapes: Array = []
	for m: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
		var place := m.transform
		var up := m.get_parent()
		while up != root and up is Node3D:
			place = (up as Node3D).transform * place
			up = up.get_parent()
		var corners_: PackedVector3Array = place * m.mesh.get_faces()
		var box := AABB(corners_[0], Vector3.ZERO)
		for p in corners_: box = box.expand(p)
		box = box.grow(0.5)
		var shape := box_shape(box)
		var used: Array[Plane] = []
		for i in range(0, corners_.size(), 3):
			var n := (corners_[i + 2] - corners_[i]).cross(corners_[i + 1] - corners_[i])
			if n.length() < 0.00001: continue
			var plane := Plane(n.normalized(), corners_[i])
			if used.any(func(q: Plane) -> bool: return q.normal.dot(plane.normal) > 0.9999 and absf(q.d - plane.d) < 0.002): continue
			used.append(plane)
			shape = clip(shape, plane, false)
		if shape.size() >= 4: shapes.append(shape)
	mark_touching(shapes)
	return shapes


## Marks the faces that touch another shape in the list as fresh breaks. It changes the shapes themselves.
static func mark_touching(shapes: Array) -> void:
	for shape: Array in shapes:
		for face: Array in shape:
			var middle := Vector3.ZERO
			for p: Vector3 in face[0]: middle += p
			var outside: Vector3 = middle / face[0].size() + face_normal(face[0]) * 0.02
			face[1] = shapes.any(func(other: Array) -> bool: return other != shape and contains(other, outside))


## A turned, moved or evenly scaled copy of a shape.
static func moved(shape: Array, by: Transform3D) -> Array:
	return shape.map(func(face: Array) -> Array: return [by * (face[0] as PackedVector3Array), face[1]])


## A plain box as a shape.
static func box_shape(box: AABB) -> Array:
	var shape: Array = []
	var h := box.size * 0.5
	var middle := box.get_center()
	for axis in 3:
		for side: float in [-1.0, 1.0]:
			var n := Vector3.ZERO
			var u := Vector3.ZERO
			var v := Vector3.ZERO
			n[axis] = side * h[axis]
			u[(axis + 1) % 3] = h[(axis + 1) % 3]
			v[(axis + 2) % 3] = h[(axis + 2) % 3]
			var points := PackedVector3Array([n - u - v, n - u + v, n + u + v, n + u - v])
			if face_normal(points).dot(n) < 0.0: points.reverse()
			for i in 4: points[i] += middle
			shape.append([points, false])
	return shape


## Adds the shape to a mesh being built. Color red is 1 on the outer edge of each face, green is 1 on fresh breaks, blue is shade.
## UV and UV2.x hold the place in the unbroken block, so the painted cracks inside run on from piece to piece.
static func add_to(st: SurfaceTool, shape: Array, middle: Vector3, shade: float) -> void:
	for face: Array in shape:
		var points: PackedVector3Array = face[0]
		var n := face_normal(points)
		var centre := Vector3.ZERO
		for p in points: centre += p
		centre /= points.size()
		var inner := PackedVector3Array()
		for p in points:
			var gap := centre.distance_to(p)
			inner.append(p.lerp(centre, clampf(EDGE_WIDTH_M / maxf(gap, 0.001), 0.0, 0.45)))
		var count := points.size()
		for i in count:
			var j := (i + 1) % count
			_corner(st, points[i], n, 1.0, face[1], shade, middle)
			_corner(st, points[j], n, 1.0, face[1], shade, middle)
			_corner(st, inner[i], n, 0.0, face[1], shade, middle)
			_corner(st, points[j], n, 1.0, face[1], shade, middle)
			_corner(st, inner[j], n, 0.0, face[1], shade, middle)
			_corner(st, inner[i], n, 0.0, face[1], shade, middle)
		for i in range(1, count - 1):
			for k: int in [0, i, i + 1]: _corner(st, inner[k], n, 0.0, face[1], shade, middle)


static func _corner(st: SurfaceTool, p: Vector3, n: Vector3, edge: float, fresh: bool, shade: float, middle: Vector3) -> void:
	st.set_normal(n)
	st.set_color(Color(edge, 1.0 if fresh else 0.0, shade))
	st.set_uv(Vector2(p.x, p.y))
	st.set_uv2(Vector2(p.z, 0.0))
	st.add_vertex(p - middle)


## Adds any closed mesh, with a worn edge along every real corner. Used for the unbroken block.
static func add_mesh(st: SurfaceTool, points: PackedVector3Array) -> void:
	var normals := PackedVector3Array()
	var sides := {}
	for i in range(0, points.size(), 3):
		normals.append((points[i + 2] - points[i]).cross(points[i + 1] - points[i]).normalized())
		for k in 3:
			var key := _side(points[i + k], points[i + (k + 1) % 3])
			if not sides.has(key): sides[key] = []
			sides[key].append(i / 3)
	for i in range(0, points.size(), 3):
		var n := normals[i / 3]
		var centre := (points[i] + points[i + 1] + points[i + 2]) / 3.0
		for k in 3: _corner(st, points[i + k], n, 0.0, false, 0.5, Vector3.ZERO)
		for k in 3:
			var a := points[i + k]
			var b := points[i + (k + 1) % 3]
			if sides[_side(a, b)].all(func(t: int) -> bool: return normals[t].dot(n) > 0.995): continue
			var along := (b - a).normalized()
			var inward := (centre - a) - along * (centre - a).dot(along)
			inward = inward.normalized() * minf(EDGE_WIDTH_M, inward.length())
			# The strip floats a hair above the face, so the two don't flicker.
			var lift := n * 0.004
			for c: Array in [[a, 1.0], [b, 1.0], [a + inward, 0.0], [b, 1.0], [b + inward, 0.0], [a + inward, 0.0]]:
				_corner(st, c[0] + lift, n, c[1], false, 0.5, Vector3.ZERO)


static func _side(a: Vector3, b: Vector3) -> String:
	var p := str((a * 200.0).round())
	var q := str((b * 200.0).round())
	return p + q if p < q else q + p
