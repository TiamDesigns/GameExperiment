class_name NTLadder
extends RefCounted
## One ladder on the side of a car. Every car has four: two on each side.

## The car it is on. Car 0 is the engine.
var car_index: int
## True for the right side, looking the way the train goes.
var right_side: bool
## True for the ladder closer to the front of the car.
var near_front: bool


func _init(new_car_index: int, is_right_side: bool, is_near_front := false) -> void:
	car_index = new_car_index
	right_side = is_right_side
	near_front = is_near_front


## Returns 1 for the right side and -1 for the left, to multiply with a car's local Z.
func get_side() -> float:
	return 1.0 if right_side else -1.0
