class_name NTRouteRun
extends NTTripRun
## A trip on preset paths. The player picks one at every junction, and the path decides what the train meets.
## It holds the rules only, so a test can play it without pictures.

## Something was thrown aboard on the way past. The changes hold supplies by name.
signal picked_up(site: NTRouteSite, changes: Dictionary)
signal supplies_changed

const SUPPLIES: Array[String] = ["coal", "food", "parts", "gold"]
const EVENTS := "res://levels/routes/RouteEvents.json"
## The town's track is straight from here on, in meters before the middle of the town.
const GATE := 120.0
## A lookout or a signal tower uncovers this far around it, in meters.
const LOOKOUT_SIGHT := 330.0

var net: NTRouteNet
var supplies: Dictionary[String, int] = {}
## Damage that no spare part has fixed. The train is slow until it is zero.
var damage := 0
## The paths picked so far, in order.
var taken: Array[NTRoutePath] = []
var events: Dictionary = {}

## How far along the track each picked path begins, in meters.
var _taken_from: Array[float] = []
var _meal_seconds := 0.0
var _random := RandomNumberGenerator.new()


func _init(new_settings: NTRouteSettings, map_seed: int, train_length := 92.0) -> void:
	super(new_settings, map_seed, train_length)
	_random.seed = hash([map_seed, "luck"])
	events = JSON.parse_string(FileAccess.get_file_as_string(EVENTS))
	supplies = {"coal": new_settings.first_coal, "food": new_settings.first_food, "parts": new_settings.first_parts, "gold": new_settings.first_gold}
	net = NTRouteNet.new(region, plan.get_end(), region.town - Vector2(GATE, 0.0), get_stop(), new_settings, events.keys())
	region.sites.assign(net.get_sites())
	_clear_patches(new_settings)
	plan.shortened.connect(_on_path_taken_back)


func get_rules() -> NTRouteSettings:
	return settings as NTRouteSettings


# --- Paths -----------------------------------------------------------------------


## Returns the junction at the end of the picked paths.
func get_junction() -> Vector2i:
	return taken.back().to if not taken.is_empty() else Vector2i.ZERO


## Returns the paths that lead on from the last junction, from north to south.
func get_choices() -> Array[NTTrackProposal]:
	var choices: Array[NTTrackProposal] = []
	for path in net.get_paths_from(get_junction()):
		choices.append(propose_path(path))
	return choices


func propose_path(path: NTRoutePath) -> NTRouteProposal:
	var proposal := NTRouteProposal.new()
	proposal.path = path
	proposal.line = path.line
	proposal.length = path.line.size() * NTTrackShapes.STEP
	for at in path.line:
		match region.get_known_ground(at):
			NTRegionMap.Ground.CANYON, NTRegionMap.Ground.WATER:
				proposal.bridge += NTTrackShapes.STEP
			NTRegionMap.Ground.DUNES:
				proposal.dunes += NTTrackShapes.STEP
			NTRegionMap.Ground.HILLS:
				proposal.hills += NTTrackShapes.STEP
	proposal.seconds = (proposal.length + proposal.dunes * (1.0 / settings.dune_speed_share - 1.0)) / (settings.train_speed * get_speed_share())
	proposal.hints = path.sites.size()
	return proposal


func lay(proposal: NTTrackProposal) -> bool:
	var begins := plan.get_length()
	if proposal is not NTRouteProposal or (proposal as NTRouteProposal).path.from != get_junction() or not super(proposal):
		return false
	taken.append((proposal as NTRouteProposal).path)
	_taken_from.append(begins)
	return true


## Picks a path. Where only one way leads on from its end, that one is picked too, so the player is only asked real questions.
func pick(proposal: NTTrackProposal) -> bool:
	if not lay(proposal):
		return false
	while not is_station_reached:
		var choices := get_choices()
		if choices.size() != 1 or not lay(choices[0]):
			break
	return true


## Takes back the last pick, if the train could still stop before it. Returns false if it is too late.
func take_back_pick() -> bool:
	if not can_take_back_pick():
		return false
	var index := _find_last_pick()
	while taken.size() > index:
		plan.take_back(0.0)
	return true


func can_take_back_pick() -> bool:
	var index := _find_last_pick()
	return index >= 0 and _taken_from[index] > get_safe_distance()


## Whether the map shows what waits at a place. A mystery stays one until the train gets there.
func is_known(site: NTRouteSite) -> bool:
	return site.visited or (site.find != NTRouteSite.Find.MYSTERY and region.is_seen(site.at))


## Returns the seconds until the train reaches the last junction that is picked.
func get_seconds_to_junction() -> float:
	return maxf(plan.get_length() - nose, 0.0) / maxf(settings.train_speed * get_speed_share(), 0.1)


## Returns the number of the last path that was a real choice, or -1.
func _find_last_pick() -> int:
	var index := taken.size() - 1
	while index > 0 and net.get_paths_from(taken[index].from).size() == 1:
		index -= 1
	return index


func _on_path_taken_back(_length: float) -> void:
	taken.pop_back()
	_taken_from.pop_back()
	is_station_reached = false


# --- Riding ----------------------------------------------------------------------


func advance(delta: float, new_nose: float) -> void:
	super(delta, new_nose)
	if state != State.RIDING:
		return
	_eat(delta)
	for index in taken.size():
		for site in taken[index].sites:
			var length := taken[index].line.size() * NTTrackShapes.STEP
			if not site.visited and nose >= _taken_from[index] + length * site.share:
				_reach(site)
				return


func get_top_speed() -> float:
	return super() * get_speed_share()


## A hungry crew and a damaged train are both slower.
func get_speed_share() -> float:
	return (get_rules().hungry_speed_share if is_hungry() else 1.0) * (get_rules().damaged_speed_share if damage > 0 else 1.0)


func is_hungry() -> bool:
	return supplies.food <= 0


func _eat(delta: float) -> void:
	_meal_seconds += delta
	if _meal_seconds >= get_rules().seconds_per_meal:
		_meal_seconds = 0.0
		change_supplies({"food": -1})


func _reach(site: NTRouteSite) -> void:
	site.visited = true
	region.uncover(site.at, 60.0)
	log.append(site)
	if site.needs_stop():
		meeting = site
		state = State.MEETING
		met.emit(site)
		return
	var rules := get_rules()
	var changes := {}
	match site.find:
		NTRouteSite.Find.COAL:
			changes = {"coal": rules.coal_per_seam}
		NTRouteSite.Find.FOOD:
			changes = {"food": rules.food_per_camp}
		NTRouteSite.Find.PARTS:
			changes = {"parts": rules.parts_per_wreck}
		NTRouteSite.Find.TREASURE:
			changes = {"gold": rules.gold_per_treasure}
		NTRouteSite.Find.LOOKOUT:
			region.uncover(site.at, LOOKOUT_SIGHT)
	change_supplies(changes)
	picked_up.emit(site, changes)


# --- Supplies --------------------------------------------------------------------


## Adds or takes supplies by name. None goes below zero.
func change_supplies(changes: Dictionary) -> void:
	for supply in SUPPLIES:
		supplies[supply] = maxi(0, supplies[supply] + int(changes.get(supply, 0)))
	# The crew uses new parts at once if something is broken.
	var fixed := mini(damage, supplies.parts)
	damage -= fixed
	supplies.parts -= fixed
	supplies_changed.emit()


func take_damage(amount: int) -> void:
	damage += amount
	change_supplies({})


## Takes one coal from the bunker. Returns false if it is empty.
func take_coal() -> bool:
	if supplies.coal <= 0:
		return false
	change_supplies({"coal": -1})
	return true


# --- Events and battles ----------------------------------------------------------


## Returns the choices of the mystery event the train is at.
func get_event_choices() -> Array:
	if meeting == null or meeting.is_battle() or (meeting as NTRouteSite).event == "":
		return []
	return events[(meeting as NTRouteSite).event].choices


func can_choose(index: int) -> bool:
	var choices := get_event_choices()
	if index < 0 or index >= choices.size():
		return false
	var cost: Dictionary = choices[index].get("cost", {})
	return cost.keys().all(func(supply: String) -> bool: return supplies[supply] >= int(cost[supply]))


## Answers a mystery event. Returns what happened, or an empty dictionary if the train can't pay.
## If it turns into a fight, the trip waits for finish_battle.
func choose(index: int) -> Dictionary:
	if not can_choose(index):
		return {}
	var site := meeting as NTRouteSite
	var choice: Dictionary = get_event_choices()[index]
	var outcome: Dictionary = choice
	if choice.has("luck"):
		outcome = choice.good if _random.randf() < float(choice.luck) else choice.bad
	var changes := {}
	for supply in SUPPLIES:
		var change := int((outcome.get("gain", {}) as Dictionary).get(supply, 0)) - int((choice.get("cost", {}) as Dictionary).get(supply, 0))
		if change != 0:
			changes[supply] = change
	change_supplies(changes)
	fog_x += float(outcome.get("fog", 0.0))
	take_damage(int(outcome.get("damage", 0)))
	if outcome.get("reveal", false):
		region.uncover(site.at, LOOKOUT_SIGHT)
	site.is_ambush = outcome.get("fight", false)
	var result := {"changes": changes, "fog": float(outcome.get("fog", 0.0)), "damage": int(outcome.get("damage", 0)),
		"reveal": outcome.get("reveal", false), "fight": site.is_ambush}
	if not site.is_ambush:
		leave_site()
	return result


## Goes on after a battle. Winning brings loot, and losing damages the train.
func finish_battle(won: bool) -> void:
	if state != State.MEETING or not meeting.is_battle():
		return
	if won:
		change_supplies(get_rules().battle_loot)
	else:
		take_damage(get_rules().damage_per_lost_battle)
	leave_site()


## Opens clear patches in the mist, so the player sees some of what waits and has to guess the rest.
func _clear_patches(rules: NTRouteSettings) -> void:
	for index in rules.clear_patches:
		var at := Vector2(_random.randf_range(region.start.x + 380.0, region.town.x), _random.randf_range(60.0, NTRegionMap.SIZE.y - 60.0))
		region.uncover(at, _random.randf_range(rules.patch_radius.x, rules.patch_radius.y))
