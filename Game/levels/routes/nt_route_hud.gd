class_name NTRouteHud
extends NTWholeTripHud
## What the player always sees on a trip with preset paths: the fog, the next junction, the supplies, and cards for fights and mystery events.

signal chosen(index: int)

const SUPPLY_NAMES: Dictionary[String, String] = {"coal": "Coal", "food": "Food", "parts": "Parts", "gold": "Gold"}
## A supply at or below this gets a warning.
const LOW: Dictionary[String, int] = {"coal": 3, "food": 2, "parts": 0, "gold": -1}
const CHOICE_HEIGHT := 58.0
## Cards don't listen for this long, so a jump or a grab for coal can't answer one.
const DEAF_SECONDS := 0.5

var fire: NTCoalDrive

var _picked := 0
var _card_seconds := 0.0
var _choice_boxes: Array[Rect2] = []
var _flash: Dictionary[String, float] = {}
var _last: Dictionary[String, int] = {}


func _process(delta: float) -> void:
	super(delta)
	if run == null:
		return
	_card_seconds = _card_seconds + delta if run.state == NTTrackRun.State.MEETING else 0.0
	var supplies := (run as NTRouteRun).supplies
	for supply in supplies:
		if supplies[supply] != _last.get(supply, supplies[supply]):
			_flash[supply] = 1.0
		_flash[supply] = move_toward(_flash.get(supply, 0.0), 0.0, delta * 0.8 / maxf(Engine.time_scale, 0.05))
		_last[supply] = supplies[supply]


func _input(event: InputEvent) -> void:
	var trip := run as NTRouteRun
	if trip == null or trip.state != NTTrackRun.State.MEETING or not is_visible_in_tree() or _card_seconds < DEAF_SECONDS:
		return
	var choices := trip.get_event_choices()
	if choices.is_empty():
		super(event)
		return
	if event is InputEventMouseMotion:
		for index in _choice_boxes.size():
			if _choice_boxes[index].has_point((event as InputEventMouseMotion).position):
				_picked = index
		return
	if event.is_echo() or not event.is_pressed():
		return
	var answer := -1
	if event is InputEventMouseButton and (event as InputEventMouseButton).button_index == MOUSE_BUTTON_LEFT:
		for index in _choice_boxes.size():
			if _choice_boxes[index].has_point((event as InputEventMouseButton).position):
				answer = index
	elif event is InputEventKey and (event as InputEventKey).physical_keycode in [KEY_1, KEY_2, KEY_3]:
		answer = (event as InputEventKey).physical_keycode - KEY_1
	elif event.is_action_pressed("move_up") or event.is_action_pressed("move_down"):
		_picked = posmod(_picked + (1 if event.is_action_pressed("move_down") else -1), choices.size())
	elif event.is_action_pressed("jump") or event.is_action_pressed("use"):
		answer = _picked
	else:
		return
	get_viewport().set_input_as_handled()
	if answer >= 0 and answer < choices.size():
		_picked = 0
		chosen.emit(answer)


## Says what a list of changes means, such as "+6 coal, -2 gold".
static func describe(changes: Dictionary, fog := 0.0, damage := 0, reveal := false, fight := false) -> String:
	var parts := PackedStringArray()
	for supply in NTRouteRun.SUPPLIES:
		var change := int(changes.get(supply, 0))
		if change != 0:
			parts.append(NTTrackText.say("Route.Change." + SUPPLY_NAMES[supply], {"n": "%+d" % change}))
	if damage > 0:
		parts.append(NTTrackText.say("Route.Change.Damage", {"n": damage}))
	if fog != 0.0:
		parts.append(NTTrackText.say("Route.Change.Closer" if fog > 0.0 else "Route.Change.Further", {"m": absi(roundi(fog))}))
	if reveal:
		parts.append(NTTrackText.say("Route.Change.Reveal"))
	if fight:
		parts.append(NTTrackText.say("Route.Change.Fight"))
	return ", ".join(parts) if not parts.is_empty() else NTTrackText.say("Route.Change.Nothing")


func _draw_status() -> void:
	var trip := run as NTRouteRun
	draw_rect(Rect2(18.0, 18.0, WIDTH, 238.0), Color(style.panel, 0.93))
	var fog := trip.get_fog_distance()
	_draw_bar(0, "Route.Status.Fog", NTTrackText.say("Track.Value.Meters", {"m": maxi(0, roundi(fog))}), fog / 400.0, fog < 90.0)
	var seconds := trip.get_seconds_to_junction()
	var needs_path := not trip.is_station_reached and trip.state == NTTrackRun.State.RIDING
	_draw_bar(1, "Route.Status.Town" if trip.is_station_reached else "Route.Status.Junction", NTTrackText.say("Track.Value.Seconds", {"s": roundi(seconds)}), seconds / 60.0, needs_path and seconds < 15.0)
	for index in NTRouteRun.SUPPLIES.size():
		_draw_supply(NTRouteRun.SUPPLIES[index], Vector2(32.0 + index % 2 * 164.0, 150.0 + floorf(index * 0.5) * 50.0))
	var note := _get_note(trip, fog, needs_path, seconds)
	if note != "":
		var box := Rect2(18.0, 262.0, WIDTH, 62.0)
		draw_rect(box, Color(style.panel, 0.93))
		draw_multiline_string(NTTrackText.MEDIUM, box.position + Vector2(14.0, 26.0), NTTrackText.say(note), HORIZONTAL_ALIGNMENT_LEFT, WIDTH - 28.0, 19, 2, style.highlight)


## Returns the text key of the most urgent thing to know, or an empty string.
func _get_note(trip: NTRouteRun, fog: float, needs_path: bool, seconds: float) -> String:
	if trip.state == NTTrackRun.State.WAITING:
		return "Route.Status.Waiting"
	if trip.state != NTTrackRun.State.RIDING:
		return ""
	if fog < 0.0:
		return "Track.Status.FogOn"
	if fire != null and fire.coal < 1.0:
		return "Route.Status.FireLow"
	if needs_path and seconds < 25.0:
		return "Route.Status.Choose"
	if trip.is_hungry():
		return "Route.Status.Hungry"
	if trip.damage > 0:
		return "Route.Status.Damaged"
	if map_is_open:
		return "Track.Status.Slow"
	return "Track.Hud.Fast" if fast else ""


func _draw_supply(supply: String, at: Vector2) -> void:
	var trip := run as NTRouteRun
	var count := trip.supplies[supply]
	var is_low := count <= LOW[supply]
	var color := Color("ff9a7a") if is_low else style.panel_text
	var glow: float = _flash.get(supply, 0.0)
	draw_rect(Rect2(at, Vector2(158.0, 44.0)), style.panel.lightened(0.10 + 0.3 * glow))
	NTRouteIcons.draw_supply(self, supply, at + Vector2(22.0, 22.0), 14.0, color, style.panel)
	draw_string(NTTrackText.MEDIUM, at + Vector2(44.0, 28.0), NTTrackText.say("Route.Supply." + SUPPLY_NAMES[supply]), HORIZONTAL_ALIGNMENT_LEFT, -1, 17, color)
	draw_string(NTTrackText.BOLD, at + Vector2(0.0, 30.0), ("! " if is_low else "") + str(count), HORIZONTAL_ALIGNMENT_RIGHT, 150.0, 23, color)


func _draw_controls() -> void:
	var box := Rect2(18.0, size.y - 116.0, 700.0, 98.0)
	draw_rect(box, Color(style.panel, 0.8))
	draw_multiline_string(NTTrackText.MEDIUM, box.position + Vector2(14.0, 29.0), NTTrackText.say("Route.Hud.Controls"), HORIZONTAL_ALIGNMENT_LEFT, -1, 19, 4, style.panel_text)


func _draw_meeting(site: NTRegionSite) -> void:
	var trip := run as NTRouteRun
	var place := site as NTRouteSite
	if place.is_battle():
		var words := NTTrackText.say("Route.Fight.Text", {"who": get_monsters(place.encounter), "loot": describe(trip.get_rules().battle_loot), "n": trip.get_rules().damage_per_lost_battle})
		_draw_card(NTTrackText.say("Route.Fight.Name"), words, NTTrackText.say("Route.Fight.Button"), place)
		# The shared card draws the older map's kind of place, so the monster goes over it.
		NTMapIcons.draw_site(self, NTRegionSite.Kind.NEST, get_viewport_rect().size * 0.5 + Vector2(-268.0, -92.0), 24.0, style)
		return
	var choices := trip.get_event_choices()
	var tall := 150.0 + choices.size() * (CHOICE_HEIGHT + 8.0)
	var box := Rect2(size.x * 0.5 - 360.0, size.y * 0.5 - tall * 0.5, 720.0, tall)
	draw_rect(Rect2(Vector2.ZERO, size), Color(style.black_fog, 0.45))
	draw_rect(box, style.panel)
	draw_rect(box, style.highlight, false, 3.0)
	var key := "Route.Event.%s." % place.event
	NTRouteIcons.draw_site(self, place, false, box.position + Vector2(56.0, 50.0), 22.0, style)
	draw_string(NTTrackText.BOLD, box.position + Vector2(100.0, 60.0), NTTrackText.say(key + "Name"), HORIZONTAL_ALIGNMENT_LEFT, -1, 30, style.panel_text)
	draw_multiline_string(NTTrackText.MEDIUM, box.position + Vector2(32.0, 108.0), NTTrackText.say(key + "Text"), HORIZONTAL_ALIGNMENT_LEFT, box.size.x - 64.0, 20, 2, style.panel_text)
	_choice_boxes.clear()
	for index in choices.size():
		var row := Rect2(box.position + Vector2(24.0, 138.0 + index * (CHOICE_HEIGHT + 8.0)), Vector2(box.size.x - 48.0, CHOICE_HEIGHT))
		_choice_boxes.append(row)
		var open := trip.can_choose(index)
		var is_picked := index == _picked and open
		draw_rect(row, style.highlight if is_picked else style.panel.lightened(0.14))
		var color := Color(style.panel if is_picked else style.panel_text, 1.0 if open else 0.4)
		draw_string(NTTrackText.BOLD, row.position + Vector2(14.0, 25.0), "%d  %s" % [index + 1, NTTrackText.say(key + str(index + 1))], HORIZONTAL_ALIGNMENT_LEFT, -1, 20, color)
		draw_string(NTTrackText.MEDIUM, row.position + Vector2(38.0, 48.0), _describe_choice(choices[index]), HORIZONTAL_ALIGNMENT_LEFT, -1, 17, color)


func _describe_choice(choice: Dictionary) -> String:
	if choice.has("luck"):
		return NTTrackText.say("Route.Change.Luck")
	var changes: Dictionary = (choice.get("gain", {}) as Dictionary).duplicate()
	var cost: Dictionary = choice.get("cost", {})
	for supply: String in cost:
		changes[supply] = int(changes.get(supply, 0)) - int(cost[supply])
	return describe(changes, float(choice.get("fog", 0.0)), int(choice.get("damage", 0)), choice.get("reveal", false), choice.get("fight", false))


## Returns the monsters of a group in words, such as "3 x Dire Wolf".
static func get_monsters(encounter: int) -> String:
	var rules: Dictionary = (load("res://battle/data/BattleRules.json") as JSON).data
	var counts: Dictionary[String, int] = {}
	for monster: String in rules.encounters[encounter]:
		counts[monster] = counts.get(monster, 0) + 1
	var parts := PackedStringArray()
	for monster in counts:
		parts.append(("%d × " % counts[monster] if counts[monster] > 1 else "") + String(TranslationServer.translate("Battle.Enemy." + monster)))
	return ", ".join(parts)


func _draw_end(key: String) -> void:
	if key == "Track.End.Arrived":
		super(key)
		return
	var trip := run as NTRouteRun
	var battles := trip.log.filter(func(site: NTRegionSite) -> bool: return site.is_battle()).size()
	var words := NTTrackText.say("Route.End.Summary", {"time": "%d:%02d" % [floori(run.seconds / 60.0), floori(fmod(run.seconds, 60.0))],
		"b": battles, "f": trip.log.size() - battles, "p": trip.taken.size()})
	_draw_card(NTTrackText.say(key), words, NTTrackText.say("Track.Hud.Again"), null)
