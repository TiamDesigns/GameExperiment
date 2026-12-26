class_name NTUsable
extends Node3D
## Base for things a hero works at with the use button. Holding the button repeats the work.
## Extend it and fill in can_use, get_use_text and _work.

## Seconds between two pieces of work while the button is held. 0 means every piece needs its own press.
var repeat_seconds := 0.0

var _user: NTHero
var _held := 0.0


func _ready() -> void:
	add_to_group("usable")


func _physics_process(delta: float) -> void:
	if _user == null or repeat_seconds <= 0.0:
		return
	if not is_instance_valid(_user) or not _user.controls_enabled or not Input.is_action_pressed("use") or _user.get_usable() != self:
		_user = null
		return
	_held += delta
	if _held >= repeat_seconds:
		_held -= repeat_seconds
		_work(_user)


## Returns true if a hero is in the right place to use this now.
func can_use(_hero: NTHero) -> bool:
	return false


## Returns the text key for what the use button does here.
func get_use_text() -> String:
	return ""


## Does one piece of work, and keeps going while the hero's button is held.
func use(hero: NTHero) -> void:
	_user = hero
	_held = 0.0
	_work(hero)


func _work(_hero: NTHero) -> void:
	pass
