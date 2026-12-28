class_name NTRouteTrip
extends NTWholeTrip
## A trip where the player picks between preset paths instead of laying track. The path decides which monsters, supplies and
## mystery events the train meets. Fuel, food and parts run down on the way, and the black fog follows.
##
## It is the whole-trip level with other rules, so the train, land, battles and town are the same.

## The tip of the engine starts here along the track, so the first junction is close. In meters.
const FIRST_NOSE := 230.0
## The map opens by itself when the train is this many seconds from a junction without a path.
const LAST_CALL := 10.0
## When the crew feeds the fire, it keeps this much coal in it, and one coal takes this many seconds.
const CREW_FIRE := 5.5
const CREW_SECONDS := 1.5

var crew_feeds := false

var _bunker := NTRouteBunker.new()
var _crew_wait := 0.0
var _wants_fight := false
## The number of picked paths when the map last opened by itself.
var _called_at := -1


func _ready() -> void:
	for language: String in ["en", "zh"]:
		TranslationServer.add_translation(load("res://levels/routes/text/route_text.%s.translation" % language) as Translation)
		TranslationServer.add_translation(load("res://battle/text/BattleText.%s.translation" % language) as Translation)
	_add_chinese_font()
	super()
	(hud as NTRouteHud).chosen.connect(_on_chosen)


## The game's own small fonts only hold the characters of the track text. The PC's font fills in the others at the same weight.
func _add_chinese_font() -> void:
	for font: FontFile in [NTTrackText.MEDIUM, NTTrackText.BOLD]:
		var more := SystemFont.new()
		more.font_names = PackedStringArray(["Noto Sans SC", "Microsoft YaHei", "PingFang SC", "Noto Sans CJK SC"])
		more.font_weight = 500 if font == NTTrackText.MEDIUM else 700
		font.fallbacks = [more]


func start_trip(map_seed: int) -> void:
	super(map_seed)
	_wants_fight = false
	_called_at = -1
	_get_run().picked_up.connect(_on_picked_up)
	_bunker.run = _get_run()
	_bunker.put_on(train)
	(hud as NTRouteHud).fire = coal.drive
	train.front_distance = FIRST_NOSE
	train._place_cars()
	train.reset_physics_interpolation()
	run.nose = FIRST_NOSE
	hero.global_position = _table.to_global(Vector3(-0.4, 0.05, -1.4))
	hero.reset_physics_interpolation()
	camera.jump_to_targets()
	scenery.show_around(hero.global_position, LAND_REACH, true)


func open_map() -> void:
	if run.state != NTTrackRun.State.MEETING:
		super()


func start_battle() -> void:
	_wants_fight = false
	super()


func _get_run() -> NTRouteRun:
	return run as NTRouteRun


func _make_run(map_seed: int) -> NTTripRun:
	return NTRouteRun.new(settings as NTRouteSettings, map_seed, train.get_train_length())


func _process(delta: float) -> void:
	super(delta)
	if _wants_fight and battle == null and run.state == NTTrackRun.State.MEETING and absf(train.get_speed()) < 0.05:
		start_battle()
	if map.visible and run.state == NTTrackRun.State.MEETING:
		map.close()
		# The player still has to choose, so the map comes back after the event.
		_called_at = -1
	_call_to_map()


## Opens the map at the start of the trip, and once more shortly before the train runs out of path.
func _call_to_map() -> void:
	var trip := _get_run()
	if trip.is_station_reached or trip.taken.size() == _called_at or map.visible:
		return
	if trip.state == NTTrackRun.State.WAITING or (trip.state == NTTrackRun.State.RIDING and trip.get_seconds_to_junction() < LAST_CALL):
		_called_at = trip.taken.size()
		open_map()


func _physics_process(delta: float) -> void:
	super(delta)
	_crew_wait -= delta
	if crew_feeds and _crew_wait <= 0.0 and coal.drive.coal < CREW_FIRE and run.state == NTTrackRun.State.RIDING and _get_run().take_coal():
		coal.drive.add_coal()
		_crew_wait = CREW_SECONDS


func _unhandled_key_input(event: InputEvent) -> void:
	if event.is_pressed() and not event.is_echo() and battle == null and (event as InputEventKey).physical_keycode == KEY_K:
		crew_feeds = not crew_feeds
		_say(NTTrackText.say("Route.Note.Crew" if crew_feeds else "Route.Note.CrewOff"))
		return
	super(event)


## On preset paths, coal only comes from the places the player picked.
func _add_sources() -> void:
	pass


func _get_encounter(site: NTRegionSite) -> int:
	return (site as NTRouteSite).encounter


func _on_continued() -> void:
	_wants_fight = run.meeting.is_battle()


func _on_chosen(index: int) -> void:
	var result := _get_run().choose(index)
	if result.is_empty():
		return
	_say(NTRouteHud.describe(result.changes, result.fog, result.damage, result.reveal, result.fight))


func _on_picked_up(site: NTRouteSite, changes: Dictionary) -> void:
	var words := NTTrackText.say("Route.Change.Reveal") if site.find == NTRouteSite.Find.LOOKOUT else NTRouteHud.describe(changes)
	_say(NTTrackText.say("Route.Find." + site.get_find_name()) + ": " + words)


func _on_battle_left(won: bool) -> void:
	_get_run().finish_battle(won)
	_end_battle()
	_say(NTTrackText.say("Route.Note.Won", {"changes": NTRouteHud.describe(_get_run().get_rules().battle_loot)}) if won else NTTrackText.say("Route.Note.Lost"))
