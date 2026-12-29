class_name NTTripRun
extends NTTrackRun
## The trip of the whole-trip level. It adds hills to the track, and a last stretch that always leads straight into the station.

## Track that comes this close to the town is led to the station by the town's own crew.
const STATION_REACH := 380.0
## The tip of the engine stops here, measured from the middle of the town. It puts car 2 beside the platform.
const STOP := NTTripTown.STOP
## From this far before the middle of the town, the track is straight, so the train clears the platform.
const EXACT := 118.0
## Radius of the bends on the last stretch, in meters.
const BEND := 80.0
## The most ways into the station to check for one proposal.
const MOST_WAYS := 12

var climb: NTTripClimb
## True once the track reaches the station.
var is_station_reached := false


func _init(new_settings: NTTrackLayingSettings, map_seed: int, train_length := 92.0) -> void:
	super(new_settings, map_seed, train_length)
	# The town's ground meets the land on whole steps of the land.
	region.town = region.town.snapped(Vector2.ONE * NTRegionScenery.DETAIL)
	climb = NTTripClimb.new(region)
	plan.set_heights(climb.get_height)


func propose(line: PackedVector2Array, name_key := "") -> NTTrackProposal:
	var first := -1
	for index in line.size():
		if line[index].distance_to(region.town) < STATION_REACH:
			first = index
			break
	if first < 0 or is_station_reached:
		return super(line, name_key)
	var led := line.slice(0, first + 1)
	var heading := NTTrackShapes.get_end_heading(led, plan.get_end())
	var best: NTTrackProposal
	for way in _find_ways_in(led[first], heading):
		var whole := led.duplicate()
		whole.append_array(way)
		var proposal := super(whole, name_key)
		if proposal.is_legal():
			return proposal
		best = proposal if best == null else best
	return best


func lay(proposal: NTTrackProposal) -> bool:
	if is_station_reached or not super(proposal):
		return false
	is_station_reached = _ends_at_station(proposal.line)
	return true


## Returns where the tip of the engine stops.
func get_stop() -> Vector2:
	return region.town + Vector2(STOP, 0.0)


func _has_arrived(_at: Vector2) -> bool:
	return is_station_reached and plan.get_length() - nose < 0.6


func _ends_at_station(line: PackedVector2Array) -> bool:
	return line.size() > 0 and line[line.size() - 1].distance_to(get_stop()) < 1.0


## Returns ways from a place to the stop, the shortest first. Each is a bend, a straight and a bend onto the line through the station.
func _find_ways_in(from: Vector2, heading: float) -> Array[PackedVector2Array]:
	var found: Array[Array] = []
	for before in range(int(EXACT), int(EXACT) + 361, 40):
		var gate := region.town - Vector2(before, 0.0)
		for first_side: float in [1.0, -1.0]:
			for second_side: float in [1.0, -1.0]:
				var parts := _join(from, heading, gate, first_side, second_side)
				if not parts.is_empty():
					found.append([parts[0].x + parts[1].x + parts[2].x + before, parts, before])
	found.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	var ways: Array[PackedVector2Array] = []
	for way in found.slice(0, MOST_WAYS):
		var parts: PackedVector2Array = way[1]
		parts.append(Vector2(way[2] + STOP, 0.0))
		ways.append(_walk(from, heading, parts))
	return ways


## Joins a place and direction to a gate where the track has to run along +X. The sides say which way each bend turns.
## Returns three parts, each with its length and how much it turns for every meter, or nothing if it can't be done.
func _join(from: Vector2, heading: float, gate: Vector2, first_side: float, second_side: float) -> PackedVector2Array:
	var first_middle := from + Vector2.from_angle(heading + PI * 0.5) * first_side * BEND
	var second_middle := gate + Vector2(0.0, second_side * BEND)
	var between := second_middle - first_middle
	var straight := between.length()
	var way := between.angle()
	if first_side != second_side:
		# The straight crosses over between the two circles.
		if straight < 2.0 * BEND:
			return PackedVector2Array()
		way += first_side * asin(2.0 * BEND / straight)
		straight = sqrt(straight * straight - 4.0 * BEND * BEND)
	var first_turn := fposmod(first_side * (way - heading), TAU)
	var second_turn := fposmod(second_side * -way, TAU)
	# Rounding can turn no turn at all into a full circle.
	first_turn = 0.0 if first_turn > TAU - 0.0001 else first_turn
	second_turn = 0.0 if second_turn > TAU - 0.0001 else second_turn
	return PackedVector2Array([Vector2(first_turn * BEND, first_side / BEND), Vector2(straight, 0.0), Vector2(second_turn * BEND, second_side / BEND)])


## Places a point about every 5 meters along the parts. The last one lies exactly on the stop.
func _walk(from: Vector2, heading: float, parts: PackedVector2Array) -> PackedVector2Array:
	var length := 0.0
	for part in parts:
		length += part.x
	var count := maxi(1, roundi(length / NTTrackShapes.STEP))
	var line := PackedVector2Array()
	for index in range(1, count + 1):
		var left := length * index / count
		var at := from
		var way := heading
		for part in parts:
			var here := minf(left, part.x)
			var turn := here * part.y
			at += Vector2.from_angle(way + turn * 0.5) * (here if part.y == 0.0 else 2.0 / part.y * sin(turn * 0.5))
			way += turn
			left -= here
		line.append(at)
	line[count - 1] = get_stop()
	return line
