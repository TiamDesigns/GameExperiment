extends Node3D
## A level to try the train and the hero, with a short list of things to do.

var goals := NTTrainTestGoals.new()

@onready var _hero: NTHero = $Hero
@onready var _train: NTTrain = $Train
@onready var _goals_label: Label = $Panel/Margin/Goals
@onready var _prompt: Label = $Prompt


func _ready() -> void:
	# Start on the ground beside the last carriage, with a ladder close by.
	var ladder := NTLadder.new(_train.get_car_count() - 1, true)
	_hero.global_position = _train.get_ladder_point(ladder, -NTTrain.RAIL_ABOVE_GROUND + 0.02, 3.0)
	_hero.reset_physics_interpolation()
	($HeroCamera as NTHeroCamera).jump_to_targets()
	_add_posts()


func _physics_process(_delta: float) -> void:
	goals.update(_hero)


func _process(_delta: float) -> void:
	_goals_label.text = "%s\n%s\n%s (%d/%d)\n%s\n\n%s" % [
		tr("Test.Heroes.Done") if goals.is_done() else tr("Test.Heroes.Title"),
		_tick(goals.climbed) + tr("Test.Heroes.Climb"),
		_tick(goals.platforms.size() == goals.car_count) + tr("Test.Heroes.WalkEveryPlatform"), goals.platforms.size(), goals.car_count,
		_tick(goals.returned) + tr("Test.Heroes.LeaveAndReturn"),
		tr("Test.Heroes.Controls")]
	var action := _hero.get_action_text()
	_prompt.visible = action != ""
	if _prompt.visible:
		_prompt.text = "E: " + tr(action)
		var head := _hero.get_global_transform_interpolated().origin + Vector3.UP * 2.4
		_prompt.position = get_viewport().get_camera_3d().unproject_position(head) - Vector2(_prompt.size.x * 0.5, _prompt.size.y)


func _tick(done: bool) -> String:
	return "[x] " if done else "[  ] "


## Posts the size of a person make speed and distance easier to judge.
func _add_posts() -> void:
	var track: NTTrack = $Track
	for index in 30:
		var at := track.get_point_at(track.get_length() * index / 30.0)
		NTLook.add_box(self, at * 1.22 + Vector3.UP * 0.66, Vector3(0.3, 1.8, 0.3), Color(0.8, 0.5, 0.3))
