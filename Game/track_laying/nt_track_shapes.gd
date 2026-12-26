class_name NTTrackShapes
## Turns wishes, such as a drawn line, into track that a train can take.
## Lines are points STEP meters apart, from the end of the last track. The first point is not part of the new track.

const STEP := 5.0
## The sharpest bend that is ever laid, as a radius in meters. Tiam's cars touch each other below about 42.
const MIN_RADIUS := 70.0
## How fast a bend may tighten, so that the line never kinks.
const BEND_CHANGE := 0.004
## How far ahead the line looks for where to go. A higher value cuts corners more.
const LOOK_AHEAD := 45.0


## Follows a rough line as closely as the train's bends allow. This is what makes any drawing legal.
static func follow(from: Vector2, heading: float, guide: PackedVector2Array) -> PackedVector2Array:
	var line := PackedVector2Array()
	if guide.is_empty():
		return line
	var path := Curve2D.new()
	path.bake_interval = STEP
	path.add_point(from)
	for point in guide:
		if point.distance_to(path.get_point_position(path.point_count - 1)) > 1.0:
			path.add_point(point)
	if path.point_count < 2:
		return line
	var length := path.get_baked_length()
	var end := path.get_point_position(path.point_count - 1)
	var at := from
	var bend := 0.0
	var progress := 0.0
	for step in ceili(length * 1.5 / STEP) + 60:
		progress = _find_progress(path, at, progress, length)
		var offset := path.sample_baked(minf(progress + LOOK_AHEAD, length)) - at
		var angle := angle_difference(heading, offset.angle())
		var wanted := 2.0 * sin(angle) / maxf(offset.length(), 1.0) if absf(angle) < PI * 0.5 else signf(angle)
		wanted = clampf(wanted, -1.0 / MIN_RADIUS, 1.0 / MIN_RADIUS)
		bend = move_toward(bend, wanted, BEND_CHANGE)
		heading += bend * STEP * 0.5
		at += Vector2.from_angle(heading) * STEP
		heading += bend * STEP * 0.5
		line.append(at)
		if progress > length - LOOK_AHEAD and (at.distance_to(end) < STEP or (end - at).dot(Vector2.from_angle(heading)) <= 0.0):
			break
	return line


## Lays bends one after another. Each part is Vector2(length, radius). A radius of 0 is straight, and a negative one bends left.
static func from_parts(from: Vector2, heading: float, parts: PackedVector2Array) -> PackedVector2Array:
	var line := PackedVector2Array()
	var at := from
	var bend := 0.0
	for part in parts:
		var wanted := 0.0 if part.y == 0.0 else 1.0 / part.y
		for step in roundi(part.x / STEP):
			bend = move_toward(bend, wanted, BEND_CHANGE)
			heading += bend * STEP * 0.5
			at += Vector2.from_angle(heading) * STEP
			heading += bend * STEP * 0.5
			line.append(at)
	return line


## Returns the direction at the end of a line in radians.
static func get_end_heading(line: PackedVector2Array, before: Vector2) -> float:
	var last := line.size() - 1
	return (line[last] - (line[last - 1] if last > 0 else before)).angle()


## Returns the sharpest bend of a line as a radius in meters.
static func get_sharpest_radius(line: PackedVector2Array) -> float:
	var sharpest := 0.0
	for index in range(2, line.size()):
		var turn := absf((line[index - 1] - line[index - 2]).angle_to(line[index] - line[index - 1]))
		sharpest = maxf(sharpest, turn / line[index].distance_to(line[index - 1]))
	return INF if sharpest < 0.000001 else 1.0 / sharpest


## Finds how far along the path we are. It only looks a short way ahead, so a path that crosses itself isn't cut short.
static func _find_progress(path: Curve2D, at: Vector2, progress: float, length: float) -> float:
	var best := progress
	var best_distance := INF
	var ahead := progress
	while ahead <= minf(progress + 40.0, length):
		var distance := at.distance_squared_to(path.sample_baked(ahead))
		if distance < best_distance:
			best_distance = distance
			best = ahead
		ahead += STEP
	return best
