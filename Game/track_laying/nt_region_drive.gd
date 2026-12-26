class_name NTRegionDrive
extends NTTrainDrive
## Runs the train over the region. The trip says how fast the ground allows, and the train speeds up and slows down smoothly.

const SPEEDING_UP := 0.8

var run: NTTrackRun

var _now := 0.0


func _init(new_run: NTTrackRun) -> void:
	super(new_run.settings.train_speed)
	run = new_run


func advance(delta: float) -> float:
	_now = move_toward(_now, run.get_top_speed(), (SPEEDING_UP if run.get_top_speed() > _now else BRAKING * 2.0) * delta)
	_now = minf(_now, get_safe_speed())
	return _now * delta


func get_speed() -> float:
	return _now


func stop_moving() -> void:
	_now = 0.0
