class_name NTTest
extends RefCounted
## Base for automatic tests. Every method that starts with "test_" runs in an empty world of its own.

const STEP := 1.0 / 60.0

var root: Node3D
var failures: PackedStringArray = []
## Measured results, printed next to the test.
var notes: PackedStringArray = []


func check(passed: bool, claim: String) -> void:
	if not passed:
		failures.append(claim)


func note(words: String) -> void:
	notes.append(words)


## Waits until everything in the world has done some physics steps.
func steps(count := 1) -> void:
	for index in count:
		await root.get_tree().physics_frame


func add(node: Node) -> Node:
	root.add_child(node)
	return node


func add_ground() -> void:
	var ground := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(400.0, 1.0, 400.0)
	shape.shape = box
	shape.position.y = -0.5 - NTTrain.RAIL_ABOVE_GROUND
	ground.add_child(shape)
	add(ground)


func add_track() -> NTTrack:
	return add(preload("res://track/track.tscn").instantiate()) as NTTrack


## A straight line that is level, climbs 10 meters over 100 with soft bends at both ends, and is level again.
func make_hill() -> PackedVector3Array:
	var hill := PackedVector3Array()
	for index in 41:
		var along := index * 10.0
		# The slope grows from 0 to 10% over 40 meters, stays there, and shrinks again.
		var height := 0.0
		for step in int(along):
			height += 0.1 * minf(clampf((step - 120.0) / 40.0, 0.0, 1.0), clampf((300.0 - step) / 40.0, 0.0, 1.0))
		hill.append(Vector3(along, height, 0.0))
	return hill


func add_train(track: NTTrack, settings: NTTrainSettings = null) -> NTTrain:
	var train := preload("res://train/train.tscn").instantiate() as NTTrain
	train.track = track
	if settings != null:
		train.settings = settings
	return add(train) as NTTrain


## Adds a hero without keys. The place is where their feet are.
func add_hero(feet: Vector3) -> NTHero:
	var hero := preload("res://heroes/hero.tscn").instantiate() as NTHero
	hero.controls_enabled = false
	hero.position = feet + Vector3.UP * 0.02
	return add(hero) as NTHero
