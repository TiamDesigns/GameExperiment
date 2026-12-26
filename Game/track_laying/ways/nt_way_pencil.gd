class_name NTWayPencil
extends NTLayingWay
## The player draws the line they want. The crew lays it as closely as the train's bends allow.

const LONGEST := 600.0
## Meters between two points of the drawing.
const DETAIL := 12.0

var _sketch := PackedVector2Array()
var _drawing := false
var _shown: Array[NTTrackProposal] = []


func get_text_key() -> String:
	return "Track.Way.Pencil"


func refresh() -> void:
	_sketch.clear()
	_shown.clear()
	_drawing = false


func point_at(at: Vector2) -> void:
	super(at)
	if not _drawing or _sketch[_sketch.size() - 1].distance_to(at) < DETAIL or _get_sketch_length() > LONGEST:
		return
	_sketch.append(at)
	_shown = [_make_proposal()]


func press() -> bool:
	_drawing = true
	_sketch = [pointer]
	_shown.clear()
	return false


func release() -> bool:
	if not _drawing:
		return false
	_drawing = false
	var laid := not _shown.is_empty() and run.lay(_shown[0])
	if not laid:
		# A line that can't be laid stays on the map for a moment, so the player sees why.
		_sketch.clear()
	return laid


func get_proposals() -> Array[NTTrackProposal]:
	return _shown


func get_chosen() -> NTTrackProposal:
	return _shown[0] if not _shown.is_empty() else null


func get_sketch() -> PackedVector2Array:
	return _sketch


## Uses the longest part of the drawing that can be laid, so one bad stroke at the end doesn't waste the rest.
func _make_proposal() -> NTTrackProposal:
	var line := NTTrackShapes.follow(run.plan.get_end(), run.plan.get_end_heading(), _sketch)
	var whole := run.propose(line)
	if whole.is_legal() or whole.problem == NTTrackProposal.Problem.TOO_SHORT:
		return whole
	var good := 0
	var bad := line.size()
	while bad - good > 2:
		@warning_ignore("integer_division")
		var middle := (good + bad) / 2
		if run.propose(line.slice(0, middle)).is_legal():
			good = middle
		else:
			bad = middle
	var part := run.propose(line.slice(0, good)) if good > 0 else whole
	return part if part.is_legal() else whole


func _get_sketch_length() -> float:
	var length := 0.0
	for index in range(1, _sketch.size()):
		length += _sketch[index].distance_to(_sketch[index - 1])
	return length
