class_name NTWayFlag
extends NTLayingWay
## The player plants a flag, and the crew finds the way to it. The order says what the crew cares about.

const LONGEST := 480.0
const SHORTEST := 90.0

## True when the crew goes around rough ground, false when they go straight.
var careful := true

var _shown: Array[NTTrackProposal] = []


func get_text_key() -> String:
	return "Track.Way.Flag"


func refresh() -> void:
	_show()


func point_at(at: Vector2) -> void:
	super(at)
	_show()


func press() -> bool:
	return run.lay(get_chosen())


func flip() -> void:
	careful = not careful
	_show()


func change_option(_step: int) -> void:
	flip()


func get_proposals() -> Array[NTTrackProposal]:
	return _shown


func get_chosen() -> NTTrackProposal:
	return _shown[0] if not _shown.is_empty() else null


## Returns where the flag goes. The crew can't work further out than this.
func get_flag() -> Vector2:
	var from := run.plan.get_end()
	var offset := pointer - from
	return from + offset.normalized() * clampf(offset.length(), SHORTEST, LONGEST)


func _show() -> void:
	var way := run.find_way(get_flag(), 1.5 if careful else 0.0)
	var line := NTTrackShapes.follow(run.plan.get_end(), run.plan.get_end_heading(), way)
	_shown = [run.propose(line, "Track.Order.Careful" if careful else "Track.Order.Straight")]
