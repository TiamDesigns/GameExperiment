class_name NTWayPaths
extends NTWayRoutes
## Picks one of the preset paths that lead on from the last junction.

## Names for one, two and three paths, from north to south.
const NAMES := [["Only"], ["North", "South"], ["North", "Middle", "South"]]


func get_text_key() -> String:
	return "Route.Way"


func refresh() -> void:
	_routes = (run as NTRouteRun).get_choices()
	for index in _routes.size():
		_routes[index].name_key = "Route.Card." + (NAMES[_routes.size() - 1][index] as String)
	_chosen = clampi(_chosen, 0, maxi(0, _routes.size() - 1))


func press() -> bool:
	return get_chosen() != null and (run as NTRouteRun).pick(get_chosen())
