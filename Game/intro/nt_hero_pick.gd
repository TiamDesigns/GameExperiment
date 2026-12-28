class_name NTHeroPick
extends RefCounted
## The rules for choosing heroes. Players take turns, and nobody can take a hero that is already taken.
##
## A player looks along the row, calls one hero forward to read about them, and then takes them.

signal changed

enum Step {LOOKING, CALLED, READY}

var step := Step.LOOKING
## The hero that is looked at or called forward.
var shown := 0
## The heroes that are taken, as places in the row. The first belongs to player 1.
var taken: Array[int] = []

var _hero_count := 0
var _player_count := 1


func _init(hero_count: int, player_count: int) -> void:
	_hero_count = hero_count
	_player_count = clampi(player_count, 1, hero_count)


## Returns whose turn it is. Player 1 is 0.
func get_player() -> int:
	return mini(taken.size(), _player_count - 1)


func is_free(hero: int) -> bool:
	return hero >= 0 and hero < _hero_count and hero not in taken


## Looks at the next free hero to the right (1) or left (-1), and goes around at the ends.
## If a hero has been called forward, the next one comes forward instead.
func move(direction: int) -> void:
	if step == Step.READY:
		return
	var hero := shown
	for index in _hero_count:
		hero = posmod(hero + direction, _hero_count)
		if is_free(hero):
			break
	_show(hero)


## Looks at one hero, such as the one under the mouse. Does nothing for a taken hero or after one was called forward.
func look_at_hero(hero: int) -> void:
	if step == Step.LOOKING and is_free(hero):
		_show(hero)


## Calls a hero forward. Returns false if that hero is taken.
func call_forward(hero: int) -> bool:
	if step == Step.READY or not is_free(hero):
		return false
	shown = hero
	step = Step.CALLED
	changed.emit()
	return true


## The player takes the hero who was called forward. Then it is the next player's turn, or everybody is ready.
func take() -> bool:
	if step != Step.CALLED or not is_free(shown):
		return false
	taken.append(shown)
	if taken.size() == _player_count:
		step = Step.READY
	else:
		step = Step.LOOKING
		while not is_free(shown):
			shown = posmod(shown + 1, _hero_count)
	changed.emit()
	return true


## Undoes the last step. Returns false if there is nothing to undo, so the screen should go back to the title.
func go_back() -> bool:
	if step == Step.CALLED:
		step = Step.LOOKING
	elif taken.is_empty():
		return false
	else:
		shown = taken.pop_back()
		step = Step.CALLED
	changed.emit()
	return true


func _show(hero: int) -> void:
	if hero != shown:
		shown = hero
		changed.emit()
