class_name NTRouteMap
extends NTMapScreen
## The map with every preset path. Clear patches show what waits, and mist hides the rest behind question marks.

const MIST: Shader = preload("res://levels/routes/route_mist.gdshader")
const ICON := 14.0
## Signs on the map stay at least this far apart, in meters on the land.
const SIGNS_APART := 47.0
## Keys do nothing for this long after the map opens, so a jump or a grab for coal can't pick a path.
const DEAF_SECONDS := 0.35

var _mist := ColorRect.new()
var _mist_look := ShaderMaterial.new()
## The paths on their own layer. They have hundreds of dashes, so they are only drawn when something changed.
var _paths := Control.new()
var _paths_drawn_for: Array = []
var _signs: Dictionary[NTRouteSite, Vector2] = {}
var _opened_at := 0


func _ready() -> void:
	super()
	_mist_look.shader = MIST
	_mist_look.set_shader_parameter("noise_map", _material.get_shader_parameter("noise_map"))
	_mist.material = _mist_look
	_mist.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(_mist)
	# Over the land, under the paths.
	move_child(_mist, _land.get_index() + 1)
	_paths.mouse_filter = MOUSE_FILTER_IGNORE
	_paths.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_paths.draw.connect(_draw_paths)
	add_child(_paths)
	move_child(_paths, _mist.get_index() + 1)


func start_trip(new_run: NTTrackRun, new_train: NTTrain) -> void:
	super(new_run, new_train)
	ways = [NTWayPaths.new(run)]
	way_index = 0
	_place_signs()


func open() -> void:
	super()
	_opened_at = Time.get_ticks_msec()


## Whether the map listens to keys yet.
func is_listening() -> bool:
	return visible and Time.get_ticks_msec() - _opened_at >= DEAF_SECONDS * 1000.0


func _input(event: InputEvent) -> void:
	if not visible or run == null:
		return
	if not is_listening() and event is not InputEventMouse:
		get_viewport().set_input_as_handled()
		return
	super(event)


func press() -> void:
	var before := _get_run().taken.size()
	super()
	if _get_run().taken.size() > before:
		close()


func take_back() -> void:
	_get_run().take_back_pick()


func _process(delta: float) -> void:
	super(delta)
	if not visible or run == null:
		return
	_mist.position = _land.position
	_mist.size = _land.size
	_mist_look.set_shader_parameter("seen_map", _material.get_shader_parameter("seen_map"))
	_mist_look.set_shader_parameter("fog_x", run.fog_x)
	var now := [run, get_map_rect(), _get_run().taken.size()]
	if now != _paths_drawn_for:
		_paths_drawn_for = now
		_paths.queue_redraw()


func _get_run() -> NTRouteRun:
	return run as NTRouteRun


func _draw_paths() -> void:
	if run == null:
		return
	var trip := _get_run()
	var reachable := trip.net.get_reachable(trip.get_junction())
	for path in trip.net.paths:
		if path in trip.taken:
			continue
		var line := _get_whole_line(path)
		var open := path.from in reachable
		for index in range(0, line.size() - 2, 4):
			_paths.draw_polyline(line.slice(index, index + 3), Color(style.panel, 0.75 if open else 0.3), 7.0, true)
			_paths.draw_polyline(line.slice(index, index + 3), Color(style.ink, 0.85 if open else 0.22), 3.0, true)


func _draw_map() -> void:
	var rect := get_map_rect()
	_over.draw_rect(rect, style.panel, false, 3.0)
	var trip := _get_run()
	var reachable := trip.net.get_reachable(trip.get_junction())
	var way := get_way()
	var chosen := way.get_chosen() as NTRouteProposal

	for proposal in way.get_proposals():
		if proposal != chosen:
			var line := _get_whole_line((proposal as NTRouteProposal).path)
			_over.draw_polyline(line, style.panel, 10.0, true)
			_over.draw_polyline(line, style.ink, 5.0, true)
	if chosen != null:
		var line := _get_whole_line(chosen.path)
		_over.draw_polyline(line, style.panel, 17.0, true)
		_draw_rails(line, style.good, false)
	_draw_rails(_to_screen_line(run.plan.get_live_points()), style.rail, true)

	for column in trip.net.columns.size() - 1:
		for index in trip.net.columns[column].size():
			var at := to_screen(trip.net.columns[column][index])
			var open := Vector2i(column, index) in reachable
			_over.draw_circle(at, 7.0, style.panel, true, -1.0, true)
			_over.draw_circle(at, 7.0, Color(style.highlight if open else style.ink, 1.0 if open else 0.3), false, 2.5, true)
	if chosen != null:
		var beat := 12.0 + 3.0 * sin(Time.get_ticks_msec() * 0.004)
		_over.draw_arc(to_screen(trip.net.get_place(trip.get_junction())), beat, 0.0, TAU, 32, style.good, 3.0, true)

	for path in trip.net.paths:
		var open := path in trip.taken or path.from in reachable
		for site in path.sites:
			_draw_site(site, open)

	NTMapIcons.draw_town(_over, to_screen(run.region.town), 20.0, style)
	_write_middle(NTTrackText.say("Track.Hud.Town"), to_screen(run.region.town) + Vector2(0.0, 44.0), 19, style.ink, true, style.paper)
	_draw_train()
	if _aiming:
		var radius := run.settings.flare_sight * rect.size.x / NTRegionMap.SIZE.x
		_over.draw_circle(pointer, radius, Color(style.highlight, 0.25), true, -1.0, true)
		_over.draw_circle(pointer, radius, style.ink, false, 2.5, true)


## Every sign starts on its path, and signs that would cover each other move apart.
func _place_signs() -> void:
	_signs.clear()
	for path in _get_run().net.paths:
		for site in path.sites:
			_signs[site] = path.line[clampi(roundi(path.line.size() * site.share), 0, path.line.size() - 1)]
	var sites := _signs.keys()
	for time in 60:
		var moved := false
		for a in sites.size():
			for b in range(a + 1, sites.size()):
				var between: Vector2 = _signs[sites[b]] - _signs[sites[a]]
				var missing := SIGNS_APART - between.length()
				if missing > 0.5:
					var way := between.normalized() if between.length() > 0.1 else Vector2.DOWN
					_signs[sites[a]] -= way * missing * 0.5
					_signs[sites[b]] += way * missing * 0.5
					moved = true
		if not moved:
			break


func _draw_site(site: NTRouteSite, open: bool) -> void:
	var at := to_screen(_signs[site])
	if site.visited:
		_over.draw_circle(at, 9.0, style.panel, true, -1.0, true)
		_over.draw_line(at + Vector2(-4.0, 0.0), at + Vector2(-1.0, 4.0), style.ink, 2.5, true)
		_over.draw_line(at + Vector2(-1.0, 4.0), at + Vector2(5.0, -5.0), style.ink, 2.5, true)
		return
	NTRouteIcons.draw_site(_over, site, _get_run().is_known(site), at, ICON if open else ICON * 0.75, style)
	if not open:
		_over.draw_circle(at, ICON, Color(style.panel, 0.6), true, -1.0, true)


func _get_whole_line(path: NTRoutePath) -> PackedVector2Array:
	var line := PackedVector2Array([_get_run().net.get_place(path.from)])
	line.append_array(path.line)
	return _to_screen_line(line)


func _draw_tabs() -> void:
	var rect := get_map_rect()
	var title := "Route.Map.TitleSet" if _get_run().is_station_reached else "Route.Map.Title"
	_write(NTTrackText.say(title), rect.position + Vector2(4.0, -16.0), 27, style.highlight, true)


func _draw_strip() -> void:
	var rect := get_map_rect()
	var top := rect.end.y + 8.0
	var buttons_width := 200.0
	var right := rect.end.x - buttons_width
	_draw_button("take_back", Rect2(right, top, buttons_width, 36.0), NTTrackText.say("Track.Button.TakeBack"), false, 19, _get_run().can_take_back_pick())
	_draw_button("flare", Rect2(right, top + 42.0, buttons_width, 36.0), NTTrackText.say("Track.Button.FlareAim") if _aiming else NTTrackText.say("Track.Button.Flare", {"n": run.flares}), _aiming, 19, run.flares > 0)
	_draw_button("close", Rect2(right, top + 84.0, buttons_width, 36.0), NTTrackText.say("Track.Button.Close"), false, 19)

	var area := Rect2(rect.position.x, top, right - rect.position.x - 10.0, 90.0)
	var routes := get_way().get_proposals()
	_write(NTTrackText.say("Route.Map.Last" if routes.is_empty() else "Route.Map.Hint"), Vector2(area.position.x + 2.0, top + 115.0), 19, Color(style.panel_text, 0.85))
	for index in routes.size():
		var is_chosen := routes[index] == get_way().get_chosen()
		var card := _get_card(area, index, NTRouteNet.MOST_CHOICES)
		_draw_card(index, card, is_chosen)
		_write("%d  %s" % [index + 1, NTTrackText.say(routes[index].name_key)], card.position + Vector2(12.0, 27.0), 21, _on_card(is_chosen), true)
		_write_path(routes[index] as NTRouteProposal, card, _on_card(is_chosen))


## Says what the map knows about a path: the places on it, how long the ride is, and slow ground.
func _write_path(proposal: NTRouteProposal, card: Rect2, color: Color) -> void:
	var names := PackedStringArray()
	var at := card.position + Vector2(card.size.x - 24.0, 24.0)
	for index in range(proposal.path.sites.size() - 1, -1, -1):
		var site := proposal.path.sites[index]
		NTRouteIcons.draw_site(_over, site, _get_run().is_known(site), at, 11.0, style)
		at.x -= 34.0
	for site in proposal.path.sites:
		names.append(NTTrackText.say("Route.Find." + (site.get_find_name() if _get_run().is_known(site) else "Mystery")))
	_write(" · ".join(names), card.position + Vector2(12.0, 53.0), FACT_SIZE, color, true)
	var facts := NTTrackText.say("Track.Info.Length", {"m": roundi(proposal.length)}) + " · " + NTTrackText.say("Track.Info.Ride", {"s": roundi(proposal.seconds)})
	if proposal.dunes > 0.0:
		facts += " · " + NTTrackText.say("Track.Info.Dunes", {"m": roundi(proposal.dunes)})
	elif proposal.hills > 0.0:
		facts += " · " + NTTrackText.say("Track.Info.Hills", {"m": roundi(proposal.hills)})
	var font_size := FACT_SIZE
	while font_size > 13 and NTTrackText.MEDIUM.get_string_size(facts, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x > card.size.x - 24.0:
		font_size -= 1
	_write(facts, card.position + Vector2(12.0, 78.0), font_size, color)


func _draw_legend() -> void:
	var box := Rect2(MARGIN, size.y - 290.0, 350.0, 272.0)
	_over.draw_rect(box, Color(style.panel, 0.93))
	var row := 0
	for find: NTRouteSite.Find in [NTRouteSite.Find.MONSTERS, NTRouteSite.Find.TREASURE, NTRouteSite.Find.COAL, NTRouteSite.Find.FOOD, NTRouteSite.Find.PARTS, NTRouteSite.Find.LOOKOUT, NTRouteSite.Find.MYSTERY]:
		var site := NTRouteSite.new(find, Vector2.ZERO, 0.0)
		var at := box.position + Vector2(30.0, 25.0 + row * 33.0)
		NTRouteIcons.draw_site(_over, site, find != NTRouteSite.Find.MYSTERY, at, 10.5, style)
		var key := "Route.Legend.Mystery" if find == NTRouteSite.Find.MYSTERY else "Route.Find." + site.get_find_name()
		_write(NTTrackText.say(key), at + Vector2(26.0, 6.0), 18, style.panel_text)
		row += 1
	_write(NTTrackText.say("Route.Legend.Mist"), box.position + Vector2(14.0, 258.0), 17, Color(style.panel_text, 0.85))
