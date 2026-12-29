class_name NTTripClimb
extends RefCounted
## Turns the hills of a region into slopes a train can climb. The land and the rails both use it, so they always meet.

const CELL := NTRegionMap.CELL
const COLUMNS := NTRegionMap.COLUMNS
const ROWS := NTRegionMap.ROWS
## The hills are smoothed over this many cells, three times. A higher value gives longer, gentler slopes.
const SMOOTHING := 5
## No slope is steeper than this, in meters up for every meter forward. A coal fire can climb about 0.08 when it is almost out.
const STEEPEST := 0.075

## The steepest slope in this region.
var steepest := 0.0

var _heights := PackedFloat32Array()


func _init(region: NTRegionMap) -> void:
	_heights.resize(COLUMNS * ROWS)
	for index in COLUMNS * ROWS:
		_heights[index] = region.get_climb_height(_get_middle(index))
	for time in 3:
		_smooth(1, COLUMNS, ROWS, COLUMNS)
		_smooth(COLUMNS, ROWS, COLUMNS, 1)
	for index in COLUMNS * ROWS:
		# The towns and the first stretch of track stand on level ground.
		var at := _get_middle(index)
		var clearing := minf(at.distance_to(region.town), at.distance_to(region.start + Vector2(clampf(at.x - region.start.x, 0.0, 330.0), 0.0)))
		_heights[index] *= smoothstep(NTRegionMap.TOWN_CLEARING * 0.6, NTRegionMap.TOWN_CLEARING * 2.2, clearing)
	steepest = _find_steepest()
	if steepest > STEEPEST:
		for index in COLUMNS * ROWS:
			_heights[index] *= STEEPEST / steepest
		steepest = STEEPEST


## Returns how high the rails lie at a place, in meters above the plain.
func get_height(at: Vector2) -> float:
	var place := (at / CELL - Vector2.ONE * 0.5).clamp(Vector2.ZERO, Vector2(COLUMNS - 1.001, ROWS - 1.001))
	var column := int(place.x)
	var row := int(place.y)
	# Easing in and out of every cell keeps the slope from changing in one step.
	var along := smoothstep(0.0, 1.0, place.x - column) * 0.25 + (place.x - column) * 0.75
	var across := smoothstep(0.0, 1.0, place.y - row) * 0.25 + (place.y - row) * 0.75
	var index := row * COLUMNS + column
	return lerpf(lerpf(_heights[index], _heights[index + 1], along), lerpf(_heights[index + COLUMNS], _heights[index + COLUMNS + 1], along), across)


func _get_middle(index: int) -> Vector2:
	@warning_ignore("integer_division")
	return (Vector2(index % COLUMNS, index / COLUMNS) + Vector2.ONE * 0.5) * CELL


## Replaces every height with the average of its neighbors in one direction. A running sum keeps it quick.
func _smooth(step: int, count: int, lines: int, line_step: int) -> void:
	var smooth := PackedFloat32Array()
	smooth.resize(count)
	for line in lines:
		var first := line * line_step
		var sum := 0.0
		for offset in range(-SMOOTHING, SMOOTHING + 1):
			sum += _heights[first + clampi(offset, 0, count - 1) * step]
		for place in count:
			smooth[place] = sum / (2 * SMOOTHING + 1)
			sum += _heights[first + mini(place + SMOOTHING + 1, count - 1) * step] - _heights[first + maxi(place - SMOOTHING, 0) * step]
		for place in count:
			_heights[first + place * step] = smooth[place]


func _find_steepest() -> float:
	var most := 0.0
	for row in ROWS - 1:
		for column in COLUMNS - 1:
			var index := row * COLUMNS + column
			most = maxf(most, Vector2(_heights[index + 1] - _heights[index], _heights[index + COLUMNS] - _heights[index]).length() / CELL)
	return most
