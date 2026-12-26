class_name NTWayPieces
extends NTLayingWay
## A hand of three long, ready-made pieces. The player picks one, turns it over if needed, and lays it.
## A used piece is replaced at random, so the hand asks for a new plan every time.

const HAND := 3
## Close to the town, its people build toward the train: one card becomes a piece that ends right at the station.
const TOWN_PIECE := "ToTown"
const TOWN_PIECE_REACH := 480.0

## Each part is a length and a radius in meters. A radius of 0 is straight. All of these bend right until they are turned over.
const SHAPES: Dictionary[String, Array] = {
	"Straight": [Vector2(280, 0)],
	"LongStraight": [Vector2(400, 0)],
	"Gentle": [Vector2(300, 330)],
	"Quarter": [Vector2(60, 0), Vector2(190, 105), Vector2(60, 0)],
	"Side": [Vector2(130, 150), Vector2(130, -150), Vector2(60, 0)],
	"Hook": [Vector2(290, 85), Vector2(60, 0)],
	"Snake": [Vector2(90, 140), Vector2(180, -140), Vector2(90, 140)],
}

var hand: Array[String] = []

var _chosen := 0
var _flipped := false
var _shown: Array[NTTrackProposal] = []
var _random := RandomNumberGenerator.new()


func _init(new_run: NTTrackRun) -> void:
	super(new_run)
	_random.seed = new_run.region.map_seed
	for index in HAND:
		hand.append(_draw_piece())


func get_text_key() -> String:
	return "Track.Way.Pieces"


func refresh() -> void:
	_offer_town_piece()
	# A hand without a single piece that fits would leave the player stuck, so the crew forges a new one.
	var tries := 0
	while not _is_any_legal() and tries < 40:
		hand[tries % HAND] = _draw_piece()
		tries += 1
	if get_proposal(_chosen, _flipped).is_legal():
		_show()
		return
	# Start on something that fits, so pressing the button always does something sensible.
	for index in HAND:
		for turned: bool in [false, true]:
			if get_proposal(index, turned).is_legal():
				_chosen = index
				_flipped = turned
				_show()
				return
	_show()


func press() -> bool:
	if not run.lay(get_chosen()):
		return false
	hand[_chosen] = _draw_piece()
	return true


func change_option(step: int) -> void:
	_chosen = posmod(_chosen + step, HAND)
	_show()


func choose(index: int) -> void:
	if index == _chosen:
		_flipped = not _flipped
	_chosen = index
	_show()


func flip() -> void:
	_flipped = not _flipped
	_show()


func get_proposals() -> Array[NTTrackProposal]:
	return _shown


func get_chosen() -> NTTrackProposal:
	return _shown[0] if not _shown.is_empty() else null


func get_chosen_index() -> int:
	return _chosen


func is_flipped() -> bool:
	return _flipped


## Returns a piece of the hand on the end of the track.
func get_proposal(index: int, flipped: bool) -> NTTrackProposal:
	var from := run.plan.get_end()
	var heading := run.plan.get_end_heading()
	var line := make_line(hand[index], flipped, from, heading)
	if hand[index] == TOWN_PIECE:
		line = NTTrackShapes.follow(from, heading, run.find_way(run.region.town, 0.0 if flipped else 1.5))
	return run.propose(line, "Track.Piece." + hand[index])


static func make_line(shape: String, flipped: bool, from: Vector2, heading: float) -> PackedVector2Array:
	var parts := PackedVector2Array()
	for part: Vector2 in SHAPES.get(shape, SHAPES["Straight"]):
		parts.append(Vector2(part.x, -part.y if flipped else part.y))
	return NTTrackShapes.from_parts(from, heading, parts)


func _show() -> void:
	_shown = [get_proposal(_chosen, _flipped)]


func _offer_town_piece() -> void:
	var last := HAND - 1
	if hand[last] == TOWN_PIECE:
		hand[last] = _draw_piece()
	if run.plan.get_end().distance_to(run.region.town) > TOWN_PIECE_REACH:
		return
	var before := hand[last]
	hand[last] = TOWN_PIECE
	if not get_proposal(last, false).is_legal() and not get_proposal(last, true).is_legal():
		hand[last] = before


func _is_any_legal() -> bool:
	for index in HAND:
		if get_proposal(index, false).is_legal() or get_proposal(index, true).is_legal():
			return true
	return false


func _draw_piece() -> String:
	var names := SHAPES.keys()
	# Two of the same shape in one hand would be less of a choice.
	names = names.filter(func(shape: String) -> bool: return shape not in hand)
	return names[_random.randi_range(0, names.size() - 1)]
