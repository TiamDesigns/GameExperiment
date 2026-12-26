extends Node3D
## A level to try the coal, brake and fuel sources, with a short list of things to do.

## Lays a straight line over a hill, instead of the level loop.
@export var has_hill := false

var goals := NTCoalTestGoals.new()

@onready var hero: NTHero = $Hero
@onready var train: NTTrain = $Train
@onready var engine: NTCoalEngine = $CoalEngine
@onready var _track: NTTrack = $Track
@onready var _goals_label: Label = $Panel/Margin/Goals
@onready var _prompt: Label = $Prompt


func _ready() -> void:
	NTCoalText.load_words()
	($CoalPanel as NTCoalPanel).engine = engine
	($CoalPanel as NTCoalPanel).hero = hero
	if has_hill:
		goals.steps = NTCoalTestGoals.HILL_STEPS
		NTTestHill.build(self, _track)
		train.move_to_start()
	_add_sources()
	# Start on the ground beside the engine, close to the first coal.
	hero.global_position = train.get_ladder_point(NTLadder.new(0, true, true), -NTTrain.RAIL_ABOVE_GROUND + 0.02, 3.0)
	hero.reset_physics_interpolation()
	($HeroCamera as NTHeroCamera).jump_to_targets()


func _physics_process(_delta: float) -> void:
	goals.update(hero, engine.drive)


func _process(_delta: float) -> void:
	var lines: PackedStringArray = [tr("Test.Coal.Done") if goals.is_done() else tr("Test.Hill.Title" if has_hill else "Test.Coal.Title")]
	for step in goals.steps:
		lines.append(("[x] " if goals.done.has(step) else "[  ] ") + tr(step))
	_goals_label.text = "%s\n\n%s\n%s" % ["\n".join(lines), tr("Test.Heroes.Controls"), tr("Test.Coal.Controls")]
	var action := hero.get_action_text()
	_prompt.visible = action != ""
	if _prompt.visible:
		_prompt.text = "E: " + tr(action)
		var head := hero.get_global_transform_interpolated().origin + Vector3.UP * 2.4
		_prompt.position = get_viewport().get_camera_3d().unproject_position(head) - Vector2(_prompt.size.x * 0.5, _prompt.size.y)


## Spreads fuel along the whole track. Each kind returns at its own distance, so no two places are the same.
func _add_sources() -> void:
	var start := train.front_distance
	var length := _track.get_length()
	_add_source("mining_cart", start - 6.0, 11.0)
	_add_source("oil_plant", start - 14.0, 12.0)
	if has_hill:
		# Coal waits halfway up and at the top, for trains that stopped there.
		for distance: float in NTTestHill.FUEL_DISTANCES:
			_add_source("mining_cart", distance, 11.0)
			_add_source("coal_box", distance + 8.0, -11.0)
		return
	for index in 9:
		_add_source("coal_box", start + length * (index + 0.6) / 9.0, 11.0 if index % 2 == 0 else -11.0)
	for index in 2:
		_add_source("mining_cart", start + length * (index + 1.0) / 3.0, 13.0)
	for index in 3:
		_add_source("oil_plant", start + length * (index + 0.85) / 4.0, -13.0)


## Puts a source beside the track. The side is how many meters to the right of the rails, or to the left if it is below 0.
func _add_source(kind: String, distance: float, side: float) -> void:
	var at := _track.get_point_at(distance)
	var along := NTTrack.basis_along(_track.get_point_at(distance + 0.5) - _track.get_point_at(distance - 0.5))
	var source := NTFuelSource.new()
	source.settings = load("res://coal/sources/%s.tres" % kind) as NTFuelSourceSettings
	source.transform = Transform3D(along, at + along.z * side + Vector3.DOWN * NTTrain.RAIL_ABOVE_GROUND)
	add_child(source)
