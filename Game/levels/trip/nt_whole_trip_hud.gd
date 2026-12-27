class_name NTWholeTripHud
extends NTTripHud
## The trip's screen, with cards that lead into the real battle, and an arrival that leaves the picture free for a walk.

var _seconds_since_arrival := 0.0


func _process(delta: float) -> void:
	super(delta)
	_seconds_since_arrival = _seconds_since_arrival + delta if run != null and run.state == NTTrackRun.State.ARRIVED else 0.0


func _draw_controls() -> void:
	var words := NTTrackText.say("Trip.Hud.Controls")
	var box := Rect2(18.0, size.y - 142.0, 660.0, 124.0)
	draw_rect(box, Color(style.panel, 0.8))
	draw_multiline_string(NTTrackText.MEDIUM, box.position + Vector2(14.0, 29.0), words, HORIZONTAL_ALIGNMENT_LEFT, -1, 19, 5, style.panel_text)


func _draw_meeting(site: NTRegionSite) -> void:
	if not site.is_battle():
		super(site)
		return
	var ground := (NTRegionMap.Ground.find_key(run.region.get_ground(run.get_train_place())) as String).capitalize()
	var words := NTTrackText.say("Trip.Site.%s" % NTRegionSite.NAMES[site.kind]) + "\n" + NTTrackText.say("Track.Battle." + ground)
	_draw_card(NTTrackText.say(site.get_text_key("Name")), words, NTTrackText.say("Trip.Hud.Fight"), site)


func _draw_end(key: String) -> void:
	if key != "Track.End.Arrived":
		super(key)
		return
	# The card goes away by itself, so the player can walk around the town.
	if _seconds_since_arrival > 9.0:
		return
	var battles := run.log.filter(func(site: NTRegionSite) -> bool: return site.is_battle()).size()
	var box := Rect2(size.x * 0.5 - 400.0, 24.0, 800.0, 112.0)
	draw_rect(box, Color(style.panel, 0.93))
	draw_rect(box, style.highlight, false, 3.0)
	draw_string(NTTrackText.BOLD, box.position + Vector2(28.0, 44.0), NTTrackText.say(key), HORIZONTAL_ALIGNMENT_LEFT, -1, 28, style.panel_text)
	draw_string(NTTrackText.MEDIUM, box.position + Vector2(28.0, 82.0), NTTrackText.say("Trip.End.Summary", {
		"time": "%d:%02d" % [floori(run.seconds / 60.0), floori(fmod(run.seconds, 60.0))], "b": battles, "f": run.log.size() - battles}),
		HORIZONTAL_ALIGNMENT_LEFT, box.size.x - 56.0, 21, style.panel_text)
