class_name NTTrainTestGoals
extends RefCounted
## Watches a hero and ticks off the steps of the train test.

var climbed := false
var platforms := {}
var returned := false
var car_count := 0

var _was_on_train := false
var _left_moving_train := false


## Call this on every physics step.
func update(hero: NTHero) -> void:
	if hero.train == null:
		return
	car_count = hero.train.get_car_count()
	var car := hero.get_car_stood_on()
	var moving := hero.train.get_speed() > 0.0
	if car >= 0:
		climbed = true
		if moving:
			platforms[car] = true
			returned = returned or _left_moving_train
		_left_moving_train = false
		_was_on_train = true
	elif hero.is_on_ground():
		# The trip outside only counts if the train keeps moving the whole time.
		_left_moving_train = moving and (_left_moving_train or _was_on_train)
		_was_on_train = false


func is_done() -> bool:
	return climbed and returned and car_count > 0 and platforms.size() == car_count
