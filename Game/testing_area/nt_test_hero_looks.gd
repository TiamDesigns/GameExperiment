class_name NTTestHeroLooks
extends Node3D
## Shows a finished hero model in place of the game's block figure. It takes the place of the node called Looks.
##
## The models are single statues with no skeleton, so steps are only hinted at by bouncing, rocking and leaning.

var settings: NTTestSettings

var _hero: NTHero
var _model: Node3D
var _step_phase := 0.0
var _squash := 0.0
var _was_standing := true
var _fall_speed := 0.0


func _ready() -> void:
	_hero = get_parent() as NTHero


func wear(model: Node3D) -> void:
	if _model != null:
		_model.queue_free()
	_model = model
	add_child(model)


## Runs in physics steps, so Godot smooths it together with the hero.
func _physics_process(delta: float) -> void:
	# The game's block figure faces +X, but the hero models face +Z.
	rotation.y = atan2(_hero.facing.x, _hero.facing.z)
	var standing := _hero.is_standing()
	if standing and not _was_standing and _fall_speed > 2.0:
		_squash = 1.0
	_was_standing = standing or _hero.is_climbing()
	_fall_speed = -_hero.velocity.y

	var speed := settings.number("climb_speed") if _hero.is_climbing() else _hero.get_run_speed()
	var moving := clampf(speed / 3.0, 0.0, 1.0)
	_step_phase = fposmod(_step_phase + speed * delta / settings.number("step_length") * PI, TAU)
	position.y = absf(sin(_step_phase)) * settings.number("bob") * moving
	rotation.z = sin(_step_phase) * deg_to_rad(settings.number("rock")) * moving
	var lean := 0.0 if _hero.is_climbing() else deg_to_rad(settings.number("lean")) * clampf(speed / 6.0, 0.0, 1.5)
	rotation.x = lerpf(rotation.x, lean, 1.0 - exp(-10.0 * delta))
	_squash = move_toward(_squash, 0.0, delta * 5.0)
	var pressed := sin(_squash * PI) * settings.number("squash")
	scale = Vector3(1.0 + pressed * 0.5, 1.0 - pressed, 1.0 + pressed * 0.5)
