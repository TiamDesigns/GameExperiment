class_name NTRouteNet
extends RefCounted
## The preset paths from the first junction to the next town, and what waits beside them.
##
## Junctions stand in columns from west to east. Every path runs due east where it meets a junction, so any two of them join
## without a kink. Paths never cross each other.

## The number of paths the train takes in one trip.
const STAGES := 5
## The most a path may lead north or south, in meters. More would make its bends too sharp for the train.
const MOST_ASIDE := 172.0
## Two junctions in a column are at least this far apart, so their places don't touch on the map.
const LEAST_APART := 105.0
## The most junctions in each column. More in the later columns leave more choices, because paths can't cross.
const MOST_IN_COLUMN: Array[int] = [1, 3, 3, 4, 4, 1]
## Every way to the town should ask the player at least this many times.
const LEAST_QUESTIONS := 3
const MOST_CHOICES := 3
const MAP_MARGIN := 80.0
## The network is drawn again until it is good, at most this many times. The best one is used.
const MOST_TRIES := 80
## Shares of a path where something can wait.
const PLACES := [[0.55], [0.40, 0.74]]

var columns: Array[PackedVector2Array] = []
var paths: Array[NTRoutePath] = []

var _region: NTRegionMap
var _random := RandomNumberGenerator.new()
var _bag: Array[NTRouteSite.Find] = []
var _events: Array[String] = []


## The first junction and the gate are where the tracks of both towns begin and end. The stop is where the engine halts.
func _init(region: NTRegionMap, first: Vector2, gate: Vector2, stop: Vector2, settings: NTRouteSettings, event_names: Array) -> void:
	_region = region
	_random.seed = hash([region.map_seed, "routes"])
	_draw_network(first, gate)
	var last := NTTrackShapes.STEP
	for path in paths:
		path.line = make_line(columns[path.from.x][path.from.y], columns[path.to.x][path.to.y])
		if path.to.x == STAGES:
			# The town's own straight line leads from the gate to the platform.
			var count := roundi(gate.distance_to(stop) / last)
			for index in range(1, count + 1):
				path.line.append(gate.lerp(stop, index / float(count)))
	_place_sites(settings, event_names)


func get_paths_from(junction: Vector2i) -> Array[NTRoutePath]:
	return paths.filter(func(path: NTRoutePath) -> bool: return path.from == junction)


func get_place(junction: Vector2i) -> Vector2:
	return columns[junction.x][junction.y]


## Returns the junctions that can still be reached from one, with itself.
func get_reachable(junction: Vector2i) -> Array[Vector2i]:
	var found: Array[Vector2i] = [junction]
	# The list grows while it is read, column by column.
	for at in found:
		for path in get_paths_from(at):
			if path.to not in found:
				found.append(path.to)
	return found


func get_sites() -> Array[NTRouteSite]:
	var all: Array[NTRouteSite] = []
	for path in paths:
		all.append_array(path.sites)
	return all


## Returns two bends of the same size that lead from one place to another, due east at both ends.
static func make_line(from: Vector2, to: Vector2) -> PackedVector2Array:
	var ahead := to.x - from.x
	var aside := to.y - from.y
	var line := PackedVector2Array()
	if absf(aside) < 0.5:
		var steps := roundi(from.distance_to(to) / NTTrackShapes.STEP)
		for index in range(1, steps + 1):
			line.append(from.lerp(to, index / float(steps)))
		return line
	var radius := (ahead * ahead + aside * aside) / (4.0 * absf(aside))
	var side := signf(aside)
	var turn := 2.0 * asin(from.distance_to(to) / (4.0 * radius))
	var count := roundi(2.0 * turn * radius / NTTrackShapes.STEP)
	for index in range(1, count + 1):
		var angle := 2.0 * turn * index / count
		if angle <= turn:
			line.append(from + Vector2(sin(angle), side * (1.0 - cos(angle))) * radius)
		else:
			var left := 2.0 * turn - angle
			line.append(to - Vector2(sin(left), side * (1.0 - cos(left))) * radius)
	line[count - 1] = to
	return line


func _draw_network(first: Vector2, gate: Vector2) -> void:
	var best_columns: Array[PackedVector2Array] = []
	var best_paths: Array[NTRoutePath] = []
	var least := INF
	for time in MOST_TRIES:
		columns.clear()
		paths.clear()
		_place_junctions(first, gate)
		_join_junctions()
		var faults := _count_faults()
		if faults < least:
			least = faults
			best_columns = columns.duplicate()
			best_paths = paths.duplicate()
		if faults == 0.0:
			break
	columns = best_columns
	paths = best_paths


## Counts what is wrong with a network. A dead end is the worst, and a junction without a choice is only a pity.
## The last column always has one way on, because it leads to the town.
func _count_faults() -> float:
	var faults := 0.0
	var single := 0
	for column in STAGES:
		for index in columns[column].size():
			var ways := get_paths_from(Vector2i(column, index)).size()
			faults += 100.0 if ways == 0 else 0.0
			single += 1 if ways == 1 and column < STAGES - 1 else 0
			if column > 0 and not paths.any(func(path: NTRoutePath) -> bool: return path.to == Vector2i(column, index)):
				faults += 100.0
	faults += 100.0 if get_paths_from(Vector2i.ZERO).size() < 2 else 0.0
	return faults + single + 10.0 * maxi(0, LEAST_QUESTIONS - _count_questions(Vector2i.ZERO))


## Returns how often the player is asked on the way to the town with the fewest choices.
func _count_questions(junction: Vector2i) -> int:
	var ways := get_paths_from(junction)
	if ways.is_empty():
		return 0
	var fewest := STAGES
	for path in ways:
		fewest = mini(fewest, _count_questions(path.to))
	return fewest + (1 if ways.size() > 1 else 0)


func _place_junctions(first: Vector2, gate: Vector2) -> void:
	columns.append(PackedVector2Array([first]))
	for column in range(1, STAGES):
		var before := MOST_ASIDE * 0.96 * column
		var after := MOST_ASIDE * 0.96 * (STAGES - column)
		var low := maxf(maxf(first.y - before, gate.y - after), MAP_MARGIN)
		var high := minf(minf(first.y + before, gate.y + after), NTRegionMap.SIZE.y - MAP_MARGIN)
		# Neighbors stay close enough for paths between them.
		var middle := clampf(lerpf(first.y, gate.y, column / float(STAGES)) + _random.randf_range(-50.0, 50.0), low, high)
		var count := clampi(floori((high - low) / LEAST_APART) + 1, 1, MOST_IN_COLUMN[column])
		var apart := minf((high - low) / maxf(count - 1, 1.0), 125.0)
		var top := clampf(middle - apart * (count - 1) * 0.5, low, high - apart * (count - 1))
		var junctions := PackedVector2Array()
		for index in count:
			var room := maxf(apart - LEAST_APART, 0.0) * 0.45
			var y := clampf(top + apart * index + _random.randf_range(-room, room), low, high)
			junctions.append(Vector2(lerpf(first.x, gate.x, column / float(STAGES)), y))
		columns.append(junctions)
	columns.append(PackedVector2Array([gate]))


func _join_junctions() -> void:
	for column in STAGES:
		var wishes: Array[NTRoutePath] = []
		for a in columns[column].size():
			for b in columns[column + 1].size():
				if absf(columns[column][a].y - columns[column + 1][b].y) <= MOST_ASIDE:
					var path := NTRoutePath.new()
					path.from = Vector2i(column, a)
					path.to = Vector2i(column + 1, b)
					wishes.append(path)
		# Short paths first, with some luck, so no two lands join up in the same way.
		var badness: Dictionary[NTRoutePath, float] = {}
		for path in wishes:
			badness[path] = absf(get_place(path.from).y - get_place(path.to).y) + _random.randf_range(0.0, 70.0)
		wishes.sort_custom(func(a: NTRoutePath, b: NTRoutePath) -> bool: return badness[a] < badness[b])
		for path in wishes:
			if get_paths_from(path.from).size() < MOST_CHOICES and not _crosses(path):
				paths.append(path)
	paths.sort_custom(func(a: NTRoutePath, b: NTRoutePath) -> bool:
		return [a.from.x, a.from.y, a.to.y] < [b.from.x, b.from.y, b.to.y])


func _crosses(path: NTRoutePath) -> bool:
	return paths.any(func(other: NTRoutePath) -> bool:
		return other.from.x == path.from.x and (other.from.y - path.from.y) * (other.to.y - path.to.y) < 0)


func _place_sites(settings: NTRouteSettings, event_names: Array) -> void:
	for path in paths:
		# The last paths run together before the town, so there is only room for one place on each.
		var has_two := path.to.x < STAGES and _random.randf() < settings.second_place_chance
		var places: Array = PLACES[1 if has_two else 0]
		for share: float in places:
			# The last path ends in the town's own ground, so its places come earlier.
			var at_share := share * (0.62 if path.to.x == STAGES else 1.0)
			var find := _take_find(settings)
			# Nobody has to fight right after the start.
			if path.from.x == 0 and share == places[0] and find == NTRouteSite.Find.MONSTERS and _random.randf() < 0.5:
				find = NTRouteSite.Find.COAL
			var site := NTRouteSite.new(find, _find_place_beside(path.line, at_share), at_share)
			site.encounter = _random.randi() % settings.encounter_count
			if find == NTRouteSite.Find.MYSTERY:
				site.event = _take_event(event_names)
			path.sites.append(site)


## Finds are drawn from a bag, so every land has a fair mix.
func _take_find(settings: NTRouteSettings) -> NTRouteSite.Find:
	if _bag.is_empty():
		for find: NTRouteSite.Find in NTRouteSite.Find.values():
			for count in settings.finds_in_bag[find]:
				_bag.append(find)
	return _bag.pop_at(_random.randi() % _bag.size())


func _take_event(event_names: Array) -> String:
	if _events.is_empty():
		_events.assign(event_names)
	return _events.pop_at(_random.randi() % _events.size())


## Returns a place just beside the line, on the side with better ground.
func _find_place_beside(line: PackedVector2Array, share: float) -> Vector2:
	var index := clampi(roundi(line.size() * share), 1, line.size() - 1)
	var across := (line[index] - line[index - 1]).normalized().orthogonal() * 23.0
	if _random.randf() < 0.5:
		across = -across
	for side: float in [1.0, -1.0]:
		var ground := _region.get_ground(line[index] + across * side)
		if ground != NTRegionMap.Ground.CANYON and ground != NTRegionMap.Ground.WATER:
			return line[index] + across * side
	return line[index] + across
