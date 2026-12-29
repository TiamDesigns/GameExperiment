class_name NTIceShapes
extends RefCounted
## Makes the ice that stands on the track. Every kind is built from random numbers, so two of the same kind also differ.
## A shape is a list of convex parts that touch but never overlap, so their weights add up. It stands on y = 0,
## and the train arrives from +Z. Sizes are in metres.

const BLOCK_MODEL := preload("res://smash_test/model/Godot/SM_Ice_BlockBroken.glb")
static var _block_parts: Array = []


## Returns the parts, with every face that touches another part marked as a break. An unknown kind gives a boulder.
static func make(kind: String, rng: RandomNumberGenerator) -> Array:
	var parts: Array = []
	match kind:
		"block": parts = _block()
		"plates": parts = _plates(rng)
		"spires": parts = _spires(rng)
		"wall": parts = _wall(rng)
		"ramp": parts = _ramp(rng)
		"tower": parts = _tower(rng)
		"heap": parts = _heap(rng)
		_: parts = [_lump(Vector3.ZERO, Vector3(rng.randf_range(5.0, 6.4), rng.randf_range(4.0, 5.0), rng.randf_range(4.2, 5.2)), rng, 36)]
	parts = parts.filter(func(p: Array) -> bool: return p.size() >= 4 and NTIceFracture.volume(p)[0] > 0.02)
	if kind != "block": NTIceFracture.mark_touching(parts)
	return parts


## The block from the environment models. It comes ready cut, so only the way it faces and the cuts inside it change.
static func _block() -> Array:
	if _block_parts.is_empty():
		var model: Node3D = BLOCK_MODEL.instantiate()
		_block_parts = NTIceFracture.from_model(model)
		model.free()
	return _block_parts


## Sheets of ice pushed on top of each other, each lying a little differently.
static func _plates(rng: RandomNumberGenerator) -> Array:
	var parts: Array = []
	var under := Plane(Vector3.UP, 0.0)
	var y := 0.0
	for i in rng.randi_range(3, 5):
		y += rng.randf_range(0.75, 1.25)
		var tilt := Vector3(rng.randf_range(-0.16, 0.16), 1.0, rng.randf_range(-0.16, 0.16)).normalized()
		var over := Plane(tilt, Vector3(0.0, y, 0.0))
		var size := Vector3(rng.randf_range(5.0, 7.8), 7.0, rng.randf_range(3.2, 5.0))
		var at := Vector3(rng.randf_range(-0.7, 0.7), -1.0, rng.randf_range(-0.6, 0.6))
		var sheet := NTIceFracture.moved(_prism(size, rng), Transform3D(Basis(Vector3.UP, rng.randf_range(-0.4, 0.4)), at))
		parts.append(NTIceFracture.clip(NTIceFracture.clip(sheet, over, false), -under, false))
		under = over
	return parts


## Tall crystals that lean out from one foot.
static func _spires(rng: RandomNumberGenerator) -> Array:
	var parts: Array = [_crystal(Vector3.ZERO, Vector3(rng.randf_range(-0.6, 0.6), rng.randf_range(5.2, 6.4), rng.randf_range(-0.4, 0.4)), rng.randf_range(1.15, 1.5), rng)]
	var count := rng.randi_range(5, 7)
	var start := rng.randf() * TAU
	for i in count:
		var a := start + TAU * (i + rng.randf_range(-0.25, 0.25)) / count
		var out := Vector3(cos(a) * 1.35, 0.0, sin(a) * 0.9)
		parts.append(_crystal(out * 1.3, out * rng.randf_range(2.0, 2.9) + Vector3.UP * rng.randf_range(2.3, 4.6), rng.randf_range(0.8, 1.2), rng))
	return _apart(parts)


## A thin wall across the track with a broken top.
static func _wall(rng: RandomNumberGenerator) -> Array:
	var parts: Array = []
	var rest := _prism(Vector3(rng.randf_range(7.6, 9.0), 7.0, rng.randf_range(1.7, 2.5)), rng)
	var count := rng.randi_range(4, 6)
	for i in count:
		var x := lerpf(-4.0, 4.0, (i + 1.0) / count) + rng.randf_range(-0.4, 0.4)
		var n := Vector3(1.0, rng.randf_range(-0.22, 0.22), rng.randf_range(-0.25, 0.25)).normalized()
		var side := Plane(n, Vector3(x, 1.5, 0.0))
		var part := rest if i == count - 1 else NTIceFracture.clip(rest, side, false)
		if i < count - 1: rest = NTIceFracture.clip(rest, -side, false)
		var up := Vector3(rng.randf_range(-0.6, 0.6), 1.0, rng.randf_range(-0.35, 0.35)).normalized()
		parts.append(NTIceFracture.clip(part, Plane(up, Vector3(x - 4.0 / count, rng.randf_range(2.6, 5.2), 0.0)), false))
	var turn := Transform3D(Basis(Vector3.UP, rng.randf_range(-0.2, 0.2)), Vector3.ZERO)
	return parts.map(func(p: Array) -> Array: return NTIceFracture.moved(p, turn))


## Blown snow frozen into a slope, with a lump or two in its lee.
static func _ramp(rng: RandomNumberGenerator) -> Array:
	var toward := 1.0 if rng.randf() < 0.5 else -1.0
	var drift := _lump(Vector3.ZERO, Vector3(rng.randf_range(6.4, 8.0), rng.randf_range(4.4, 5.4), rng.randf_range(5.0, 6.4)), rng, 10)
	var slope := Vector3(rng.randf_range(-0.25, 0.25), 1.0, toward * rng.randf_range(0.6, 0.95)).normalized()
	drift = NTIceFracture.clip(drift, Plane(slope, Vector3(0.0, rng.randf_range(2.0, 2.6), 0.0)), false)
	var parts: Array = [drift]
	for i in rng.randi_range(1, 3): parts.append(_lump(Vector3(rng.randf_range(-3.2, 3.2), 0.0, -toward * rng.randf_range(2.6, 3.4)), Vector3.ONE * rng.randf_range(1.3, 2.4), rng, 16))
	return _apart(parts)


## One leaning pillar with lumps round its foot.
static func _tower(rng: RandomNumberGenerator) -> Array:
	var lean := Vector3(rng.randf_range(-1.6, 1.6), rng.randf_range(5.6, 6.8), rng.randf_range(-0.8, 0.8))
	var parts: Array = [_crystal(Vector3(-lean.x * 0.3, 0.0, 0.0), lean, rng.randf_range(1.7, 2.1), rng)]
	var start := rng.randf() * TAU
	for i in rng.randi_range(3, 5):
		var a := start + i * 1.4
		parts.append(_lump(Vector3(cos(a) * 2.7, 0.0, sin(a) * 2.1), Vector3.ONE * rng.randf_range(1.6, 2.7), rng, 16))
	return _apart(parts)


## Loose lumps that froze together.
static func _heap(rng: RandomNumberGenerator) -> Array:
	var parts: Array = []
	for i in rng.randi_range(5, 7): parts.append(_lump(Vector3(-3.0 + 1.1 * i + rng.randf_range(-0.4, 0.4), 0.0, rng.randf_range(-1.3, 1.3)), Vector3(rng.randf_range(2.2, 3.4), rng.randf_range(1.8, 3.4), rng.randf_range(2.2, 3.4)), rng, 18))
	parts.append(_lump(Vector3(rng.randf_range(-1.0, 1.0), rng.randf_range(1.9, 2.4), 0.0), Vector3.ONE * rng.randf_range(2.2, 2.9), rng, 18))
	return _apart(parts)


static func _lump(at: Vector3, size: Vector3, rng: RandomNumberGenerator, cuts: int) -> Array:
	return NTIceFracture.moved(NTIceFracture.rough_block(size, rng, cuts), Transform3D(Basis(Vector3.UP, rng.randf_range(-0.6, 0.6)), at))


## An upright column with an uneven outline, for shapes that are sliced afterwards.
static func _prism(size: Vector3, rng: RandomNumberGenerator) -> Array:
	var shape := NTIceFracture.box_shape(AABB(Vector3(-size.x * 0.5, 0.0, -size.z * 0.5), size))
	for i in 9:
		var a := rng.randf() * TAU
		var n := Vector3(cos(a), rng.randf_range(-0.1, 0.1), sin(a)).normalized()
		var reach := absf(n.x) * size.x * 0.5 + absf(n.z) * size.z * 0.5
		shape = NTIceFracture.clip(shape, Plane(n, reach * rng.randf_range(0.74, 0.92)), false)
	return shape


## A six-sided crystal from foot to tip. radius is at the foot, and it gets thinner towards the tip.
static func _crystal(foot: Vector3, tip: Vector3, radius: float, rng: RandomNumberGenerator) -> Array:
	var axis := (tip - foot).normalized()
	var u := axis.cross(Vector3.FORWARD).normalized()
	var v := axis.cross(u)
	var shape := NTIceFracture.box_shape(AABB(foot, Vector3.ZERO).expand(tip).grow(radius * 1.6))
	var start := rng.randf() * TAU
	for i in 6:
		var a := start + TAU * (i + rng.randf_range(-0.22, 0.22)) / 6.0
		var out := u * cos(a) + v * sin(a)
		var side := (out + axis * rng.randf_range(0.05, 0.16)).normalized()
		shape = NTIceFracture.clip(shape, Plane(side, foot + out * radius * rng.randf_range(0.8, 1.05)), false)
		if i % 2 == 0: shape = NTIceFracture.clip(shape, Plane((out + axis * rng.randf_range(0.5, 1.0)).normalized(), tip), false)
	return NTIceFracture.clip(shape, Plane(Vector3.DOWN, 0.0), false)


## Cuts overlapping parts along the plane halfway between their middles, so they only touch.
static func _apart(parts: Array) -> Array:
	var middles: Array = parts.map(func(p: Array) -> Vector3: return NTIceFracture.volume(p)[1])
	for i in parts.size():
		for j in range(i + 1, parts.size()):
			var n: Vector3 = (middles[j] - middles[i]).normalized()
			var half := Plane(n, (middles[i] + middles[j]) * 0.5)
			parts[i] = NTIceFracture.clip(parts[i], half, false)
			parts[j] = NTIceFracture.clip(parts[j], -half, false)
	return parts
