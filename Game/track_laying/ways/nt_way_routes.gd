class_name NTWayRoutes
extends NTLayingWay
## The scouts suggest up to three long routes, and the player picks one.
## The first is the quickest, the second avoids trouble and the third goes where nobody has looked.

const LONG := 340.0
const APART := 95.0
## A suggestion that costs more time than this over the quickest one is no real choice.
const MOST_EXTRA_SECONDS := 45.0

var _routes: Array[NTTrackProposal] = []
var _chosen := 0


func get_text_key() -> String:
	return "Track.Way.Routes"


func refresh() -> void:
	_routes.clear()
	_chosen = 0
	var candidates := _find_candidates(LONG, 75)
	if candidates.size() < 2:
		candidates.append_array(_find_candidates(220.0, 180))
	if candidates.is_empty():
		# Boxed in: the only way on is a tight turn.
		for side: float in [-1.0, 1.0]:
			for length: float in [250.0, 160.0, 100.0]:
				var turn := run.propose(NTTrackShapes.from_parts(run.plan.get_end(), run.plan.get_end_heading(), [Vector2(length, side * 75.0)]))
				if turn.is_legal():
					candidates.append(turn)
					break
	_take_best(candidates, "Track.Route.Quick", func(route: NTTrackProposal) -> float: return _get_time_to_town(route))
	_take_best(candidates, "Track.Route.Safe", func(route: NTTrackProposal) -> float:
		return _get_time_to_town(route) + route.hints * 60.0 + route.unknown_share * 40.0 + (route.rail - route.length) * 0.25)
	_take_best(candidates, "Track.Route.Unknown", func(route: NTTrackProposal) -> float:
		return _get_time_to_town(route) - route.hints * 45.0 - route.unknown_share * 50.0)


func point_at(at: Vector2) -> void:
	super(at)
	var closest := INF
	for index in _routes.size():
		# The start is the same for all of them, so only the far part counts.
		for point in _routes[index].line.slice(floori(_routes[index].line.size() * 0.35)):
			var distance := point.distance_to(at)
			if distance < closest:
				closest = distance
				_chosen = index


func press() -> bool:
	return run.lay(get_chosen())


func change_option(step: int) -> void:
	if not _routes.is_empty():
		_chosen = posmod(_chosen + step, _routes.size())


func get_proposals() -> Array[NTTrackProposal]:
	return _routes


func get_chosen() -> NTTrackProposal:
	return _routes[_chosen] if _chosen < _routes.size() else null


func _find_candidates(distance: float, widest: int) -> Array[NTTrackProposal]:
	var found: Array[NTTrackProposal] = []
	var from := run.plan.get_end()
	var heading := run.plan.get_end_heading()
	for degrees in range(-widest, widest + 1, 15 if widest < 100 else 30):
		var to := from + Vector2.from_angle(heading + deg_to_rad(degrees)) * distance
		if from.distance_to(run.region.town) < distance and absi(degrees) <= 15:
			to = run.region.town
		for care: float in [0.3, 1.5]:
			var route := run.propose(NTTrackShapes.follow(from, heading, run.find_way(to, care)))
			if route.is_legal():
				found.append(route)
	return found


func _take_best(candidates: Array[NTTrackProposal], name_key: String, get_badness: Callable) -> void:
	var best: NTTrackProposal = null
	var least := INF
	for route in candidates:
		if _routes.any(func(other: NTTrackProposal) -> bool: return other.get_end().distance_to(route.get_end()) < APART):
			continue
		if not _routes.is_empty() and _get_time_to_town(route) > _get_time_to_town(_routes[0]) + MOST_EXTRA_SECONDS:
			continue
		var badness: float = get_badness.call(route)
		if badness < least:
			least = badness
			best = route
	if best != null:
		best.name_key = name_key
		_routes.append(best)


func _get_time_to_town(route: NTTrackProposal) -> float:
	return route.seconds + run.estimate_time_after(route.line)
