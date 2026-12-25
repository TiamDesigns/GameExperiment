class_name NTTrainDrive
extends RefCounted
## Decides how far the train moves. This one always runs at a fixed speed.
## Extend it and set NTTrain.drive to run on coal, brakes or anything else.

## How hard the train brakes before the end of its track, in meters per second for every second.
const BRAKING := 1.0

## Top speed in meters per second.
var speed := 0.0
## Track left in front of the train, in meters. The train fills this in before every step.
var track_left := INF


func _init(new_speed := 0.0) -> void:
	speed = new_speed


## Moves time forward and returns how many meters the train moves in it. Called on every physics step, also while stopped.
func advance(delta: float) -> float:
	return get_speed() * delta


## Returns the speed now, in meters per second.
func get_speed() -> float:
	return minf(speed, get_safe_speed())


## Returns the highest speed that still lets the train stop before its track ends, in meters per second.
func get_safe_speed() -> float:
	return sqrt(2.0 * BRAKING * maxf(track_left, 0.0))


## Called while the train can't move, because it has no track or is at the end of it. Drop any momentum here.
func stop_moving() -> void:
	pass
