extends SceneTree
## Checks the ice and the momentum rule without a window. Prints one line per check and exits with 1 if any fails.
## Run: godot --headless --path . -s smash_test/tools/test_smash.gd
var failed := 0


func _init() -> void:
	_run.call_deferred()


func check(what: String, ok: bool, detail: String) -> void:
	print("%s  %s  (%s)" % ["PASS" if ok else "FAIL", what, detail])
	if not ok: failed += 1


func _run() -> void:
	check("Jolt is the physics engine", ProjectSettings.get_setting("physics/3d/physics_engine") == "Jolt Physics", str(ProjectSettings.get_setting("physics/3d/physics_engine")))
	var styles: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://smash_test/smash_styles.json"))
	var masses: Array[float] = []
	var speed: Array = NTIceBlock.rules().speed.at_mps
	for id: String in styles:
		var block := NTIceBlock.new()
		block.style = styles[id]
		root.add_child(block)
		var start := Time.get_ticks_usec()
		block.prepare(16.0)
		block._make_ready(1 << 40)
		var ready_ms := (Time.get_ticks_usec() - start) / 1000.0
		masses.append(block.mass_kg)
		var train := NTTrainMomentum.new()
		var before := train.mass_kg * train.speed_mps
		var lost := train.smash(block.mass_kg)
		block.smash(train.speed_mps)
		var ice := Vector3.ZERO
		for b in block.pieces: ice += b.mass * b.linear_velocity
		var after := train.mass_kg * train.speed_mps - ice.z
		check("%s keeps the total momentum" % id, absf(after / before - 1.0) < 0.0001, "%.0f before, %.0f after, train loses %.2f%%, %d pieces cut in %.0f ms" % [before, after, 100.0 * lost / 16.0, block.pieces.size(), ready_ms])
		for i in 2: await physics_frame
		var moved := 0.0
		for i in block.pieces.size(): moved += block.pieces[i].mass * (block.pieces[i].position - block._parts[i].at).z / block.mass_kg
		check("%s: Jolt moves the pieces forward at that speed" % id, moved < -0.1, "%.2f m in two steps" % moved)
		block.queue_free()
	check("every style weighs the same", masses.max() / masses.min() < 1.005, "%.0f to %.0f kg" % [masses.min(), masses.max()])
	for kind: String in NTIceBlock.rules().shapes: _check_shape(kind, styles.blend, speed)
	_check_repeat(styles.blend)
	var rng := RandomNumberGenerator.new()
	var worst := 0.0
	for s in 40:
		rng.seed = s
		var shape := NTIceFracture.rough_block(Vector3(4, 3, 2), rng)
		var whole: float = NTIceFracture.volume(shape)[0]
		var sum := 0.0
		for p in NTIceFracture.break_up(shape, 40, Vector3(0, 1, 1), 0.5, Vector3(1, 0.5, 1), rng): sum += NTIceFracture.volume(p)[0]
		worst = maxf(worst, absf(sum / whole - 1.0))
	check("40 random shapes: pieces fill the block exactly", worst < 0.002, "worst gap %.4f%%" % (worst * 100.0))
	var t := NTTrainMomentum.new()
	t.smash(t.mass_kg)
	check("ice as heavy as the train halves its speed", is_equal_approx(t.speed_mps, 8.0), "%.2f m/s" % t.speed_mps)
	t.speed_mps = 10.0
	t.cruise_mps = 12.0
	var d := 0.0
	for i in 900: d += t.roll(1.0 / 60.0)
	check("the engine wins its speed back and stops there", is_equal_approx(t.speed_mps, 12.0), "%.2f m/s after 15 s" % t.speed_mps)
	print("%d failed" % failed)
	quit(1 if failed else 0)


func _ice(kind: String, seed_: int, style: Dictionary, mps: float) -> NTIceBlock:
	var b := NTIceBlock.new()
	b.style = style
	b.kind = kind
	b.shape_seed = seed_
	root.add_child(b)
	if mps > 0.0:
		b.prepare(mps)
		b._make_ready(1 << 40)
	return b


## Many random versions of one shape: solid, in the way of the train, in a sane weight range, and in smaller pieces at higher speed.
func _check_shape(kind: String, style: Dictionary, speeds: Array) -> void:
	var weights: Array[float] = []
	var overlap := 0
	var in_the_way := true
	var rng := RandomNumberGenerator.new()
	for s in 30:
		var b := _ice(kind, s * 31 + 5, style, 0.0)
		weights.append(b.mass_kg / 1000.0)
		var box := NTIceFracture.bounds(b._shape[0])
		for part: Array in b._shape: box = box.merge(NTIceFracture.bounds(part))
		in_the_way = in_the_way and box.position.x < -0.75 and box.end.x > 0.75 and box.end.y > 1.5 and absf(box.position.y) < 0.3
		for i in 200:
			var at := box.position + Vector3(rng.randf(), rng.randf(), rng.randf()) * box.size
			var inside := 0
			for part: Array in b._shape: inside += 1 if part.all(func(f: Array) -> bool: return (at - f[0][0]).dot(NTIceFracture.face_normal(f[0])) < -0.01) else 0
			if inside > 1: overlap += 1
		b.free()
	check("%s: 30 random ones block the track and no parts overlap" % kind, in_the_way and overlap == 0 and weights.min() > 28.0 and weights.max() < 67.0, "%.0f to %.0f t, %d of 6000 test points in two parts" % [weights.min(), weights.max(), overlap])
	var counts: Array = []
	var typical: Array = []
	var slowest := 0.0
	var gap := 0.0
	for mps: float in speeds:
		var n := 0.0
		var heavy := 0.0
		for s in 3:
			var start := Time.get_ticks_usec()
			var b := _ice(kind, s * 31 + 5, style, mps)
			slowest = maxf(slowest, (Time.get_ticks_usec() - start) / 1000.0)
			n += b.pieces.size() / 3.0
			var sum := 0.0
			var squares := 0.0
			for p in b.pieces:
				sum += p.mass
				squares += p.mass * p.mass
			heavy += squares / sum / 3.0
			gap = maxf(gap, absf(sum / b.mass_kg - 1.0))
			b.free()
		counts.append(roundi(n))
		typical.append(roundi(heavy))
	var finer := true
	for i in range(1, counts.size()): finer = finer and counts[i] > counts[i - 1] and typical[i] < typical[i - 1]
	check("%s: a faster hit breaks it finer" % kind, finer and gap < 0.0001, "pieces %s, typical piece %s kg at %s m/s, slowest cut %.0f ms" % [counts, typical, speeds, slowest])


func _check_repeat(style: Dictionary) -> void:
	var prints: Array = []
	for s: int in [3, 3, 4]:
		var b := _ice("boulder", s, style, 16.0)
		b.smash(15.5)
		var sum := Vector3.ZERO
		for p in b.pieces: sum += p.position * p.mass + p.linear_velocity
		prints.append(sum)
		b.free()
	check("the same seed breaks the same way and another seed doesn't", prints[0] == prints[1] and prints[0] != prints[2], str(prints))
