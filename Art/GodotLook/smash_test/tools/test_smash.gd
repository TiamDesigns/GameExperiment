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
	for id: String in styles:
		var block := NTIceBlock.new()
		block.style = styles[id]
		var start := Time.get_ticks_usec()
		root.add_child(block)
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
