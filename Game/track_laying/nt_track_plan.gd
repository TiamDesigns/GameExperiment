class_name NTTrackPlan
extends RefCounted
## The track that is laid, and the rail that is left. The train follows the curve.
##
## Track only changes at its far end, ahead of the train. Behind the train the crew picks the rail up again.

signal extended(new_length: float)
signal shortened(new_length: float)

## In world space, with Y up and the rails at 0. It starts where the tail of the train stands at first.
var curve := Curve3D.new()
## The laid line, in the region's meters. Points are 5 meters apart.
var points := PackedVector2Array()
var rail_left := 0.0
## Gives the height of the rails at a place, in meters. Without it, the track is level.
var height_at := Callable()

## Rail used by the 5 meters up to each point.
var _rail_used := PackedFloat32Array()
var _picked_up := 0
## The number of points before each piece that can still be taken back.
var _pieces: Array[int] = []


func _init(from: Vector2, heading: float, first_length: float, stock: float) -> void:
	curve.bake_interval = 1.0
	rail_left = stock
	points.append(from)
	_rail_used.append(0.0)
	var line := NTTrackShapes.from_parts(from, heading, [Vector2(first_length, 0.0)])
	var costs := PackedFloat32Array()
	costs.resize(line.size())
	costs.fill(0.0)
	lay(line, costs)
	_pieces.clear()


func get_length() -> float:
	return curve.get_baked_length()


func get_end() -> Vector2:
	return points[points.size() - 1]


## Returns the direction the track points at its end, in radians.
func get_end_heading() -> float:
	return (points[points.size() - 1] - points[points.size() - 2]).angle()


## Adds track to the end. There is one rail cost per point. If the stock runs out, the crew makes do.
func lay(line: PackedVector2Array, rail_costs: PackedFloat32Array) -> void:
	_pieces.append(points.size())
	for index in line.size():
		var used := minf(rail_costs[index], rail_left)
		rail_left -= used
		points.append(line[index])
		_rail_used.append(used)
	_update_curve(_pieces.back())
	extended.emit(get_length())


## Returns true if the last piece can be taken back, because the train won't reach it before it could stop.
func can_take_back(safe_distance: float) -> bool:
	return not _pieces.is_empty() and _pieces.back() * NTTrackShapes.STEP > safe_distance


## Takes back the last piece with all its rail. Returns false if the train is too close.
func take_back(safe_distance: float) -> bool:
	if not can_take_back(safe_distance):
		return false
	var keep: int = _pieces.pop_back()
	for index in range(keep, points.size()):
		rail_left += _rail_used[index]
	points.resize(keep)
	_rail_used.resize(keep)
	_update_curve(keep)
	shortened.emit(get_length())
	return true


## Gives back the rail behind the tail of the train.
func pick_up_behind(tail_distance: float) -> void:
	while _picked_up < points.size() and _picked_up * NTTrackShapes.STEP < tail_distance:
		rail_left += _rail_used[_picked_up]
		_rail_used[_picked_up] = 0.0
		_picked_up += 1


## Returns the points that still have rail on them, from the tail of the train on.
func get_live_points() -> PackedVector2Array:
	return points.slice(_picked_up)


## Returns the place a distance along the track.
func get_point_at(distance: float) -> Vector2:
	var at := curve.sample_baked(distance)
	return Vector2(at.x, at.z)


## Lets the track follow the land. The heights have to change slowly, because the train can't take kinks.
func set_heights(new_height_at: Callable) -> void:
	height_at = new_height_at
	_update_curve(0)


func _update_curve(first_changed: int) -> void:
	while curve.point_count > points.size():
		curve.remove_point(curve.point_count - 1)
	for index in range(maxi(0, first_changed - 1), points.size()):
		var before := points[maxi(index - 1, 0)]
		var after := points[mini(index + 1, points.size() - 1)]
		var handle := Vector3(after.x - before.x, _get_height(after) - _get_height(before), after.y - before.y) / 6.0
		var at := Vector3(points[index].x, _get_height(points[index]), points[index].y)
		if index < curve.point_count:
			curve.set_point_position(index, at)
			curve.set_point_in(index, -handle)
			curve.set_point_out(index, handle)
		else:
			curve.add_point(at, -handle, handle)


func _get_height(at: Vector2) -> float:
	return height_at.call(at) if height_at.is_valid() else 0.0
