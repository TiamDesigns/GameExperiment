class_name NTTripHud
extends Control
## What the player always sees: how much track, rail and time is left, and cards for what the train meets.

signal continued

const WIDTH := 350.0

var run: NTTrackRun
var map_is_open := false
var fast := false
var style: NTMapStyle


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE


func _process(_delta: float) -> void:
	queue_redraw()


func _input(event: InputEvent) -> void:
	if run == null or run.state != NTTrackRun.State.MEETING or event.is_echo():
		return
	var is_click := event is InputEventMouseButton and event.is_pressed() and (event as InputEventMouseButton).button_index == MOUSE_BUTTON_LEFT
	if event.is_action_pressed("jump") or event.is_action_pressed("use") or is_click:
		get_viewport().set_input_as_handled()
		continued.emit()


func _draw() -> void:
	if run == null:
		return
	_draw_status()
	if not map_is_open:
		_draw_controls()
	match run.state:
		NTTrackRun.State.MEETING:
			_draw_meeting(run.meeting)
		NTTrackRun.State.ARRIVED:
			_draw_end("Track.End.Arrived")
		NTTrackRun.State.LOST:
			_draw_end("Track.End.Lost")


func _draw_status() -> void:
	draw_rect(Rect2(18.0, 18.0, WIDTH, 182.0), Color(style.panel, 0.93))
	var seconds := run.get_seconds_of_track()
	_draw_bar(0, "Track.Status.TrackAhead", NTTrackText.say("Track.Value.Seconds", {"s": roundi(seconds)}), seconds / 120.0, seconds < 20.0)
	_draw_bar(1, "Track.Status.Rail", NTTrackText.say("Track.Value.Meters", {"m": roundi(run.plan.rail_left)}), run.plan.rail_left / run.settings.rail_stock, run.plan.rail_left < 300.0)
	var fog := run.get_fog_distance()
	_draw_bar(2, "Track.Status.Fog", NTTrackText.say("Track.Value.Meters", {"m": maxi(0, roundi(fog))}), fog / 600.0, fog < 80.0)
	var note := ""
	if run.state == NTTrackRun.State.WAITING:
		note = "Track.Status.Waiting"
	elif fog < 0.0:
		note = "Track.Status.FogOn"
	elif map_is_open:
		note = "Track.Status.Slow"
	elif fast:
		note = "Track.Hud.Fast"
	if note != "":
		var box := Rect2(18.0, 206.0, WIDTH, 62.0)
		draw_rect(box, Color(style.panel, 0.93))
		draw_multiline_string(NTTrackText.MEDIUM, box.position + Vector2(14.0, 26.0), NTTrackText.say(note), HORIZONTAL_ALIGNMENT_LEFT, WIDTH - 28.0, 19, 2, style.highlight)


## A low bar also gets a mark, so nobody has to see the color.
func _draw_bar(row: int, key: String, value: String, share: float, low: bool) -> void:
	var top := 24.0 + row * 58.0
	var color := Color("ff9a7a") if low else style.panel_text
	draw_string(NTTrackText.MEDIUM, Vector2(32.0, top + 22.0), NTTrackText.say(key) + ("  !" if low else ""), HORIZONTAL_ALIGNMENT_LEFT, -1, 20, color)
	draw_string(NTTrackText.BOLD, Vector2(32.0, top + 22.0), value, HORIZONTAL_ALIGNMENT_RIGHT, WIDTH - 28.0, 22, color)
	draw_rect(Rect2(32.0, top + 32.0, WIDTH - 28.0, 9.0), style.panel.lightened(0.2))
	draw_rect(Rect2(32.0, top + 32.0, (WIDTH - 28.0) * clampf(share, 0.0, 1.0), 9.0), color if low else style.highlight)


func _draw_controls() -> void:
	var words := NTTrackText.say("Track.Hud.Controls")
	var box := Rect2(18.0, size.y - 116.0, 590.0, 98.0)
	draw_rect(box, Color(style.panel, 0.8))
	draw_multiline_string(NTTrackText.MEDIUM, box.position + Vector2(14.0, 29.0), words, HORIZONTAL_ALIGNMENT_LEFT, -1, 19, 4, style.panel_text)


func _draw_meeting(site: NTRegionSite) -> void:
	var words := NTTrackText.say(site.get_text_key("Text"))
	if site.is_battle():
		words += "\n" + NTTrackText.say("Track.Battle." + (NTRegionMap.Ground.find_key(run.region.get_ground(run.get_train_place())) as String).capitalize())
	_draw_card(NTTrackText.say(site.get_text_key("Name")), words, NTTrackText.say("Track.Hud.Continue"), site)


func _draw_end(key: String) -> void:
	var battles := run.log.filter(func(site: NTRegionSite) -> bool: return site.is_battle()).size()
	var words := NTTrackText.say("Track.End.Summary", {
		"time": "%d:%02d" % [floori(run.seconds / 60.0), floori(fmod(run.seconds, 60.0))],
		"n": run.pieces_laid, "b": battles, "f": run.log.size() - battles, "p": roundi(run.region.get_seen_share() * 100.0)})
	_draw_card(NTTrackText.say(key), words, NTTrackText.say("Track.Hud.Again"), null)


func _draw_card(title: String, words: String, button: String, site: NTRegionSite) -> void:
	var box := Rect2(size.x * 0.5 - 330.0, size.y * 0.5 - 150.0, 660.0, 300.0)
	draw_rect(Rect2(Vector2.ZERO, size), Color(style.black_fog, 0.45))
	draw_rect(box, style.panel)
	draw_rect(box, style.highlight, false, 3.0)
	var left := box.position.x + 32.0
	if site != null:
		NTMapIcons.draw_site(self, site.kind, box.position + Vector2(62.0, 58.0), 24.0, style)
		left += 72.0
	draw_string(NTTrackText.BOLD, Vector2(left, box.position.y + 68.0), title, HORIZONTAL_ALIGNMENT_LEFT, -1, 30, style.panel_text)
	draw_multiline_string(NTTrackText.MEDIUM, box.position + Vector2(32.0, 122.0), words, HORIZONTAL_ALIGNMENT_LEFT, box.size.x - 64.0, 21, 4, style.panel_text)
	draw_string(NTTrackText.BOLD, box.position + Vector2(32.0, 274.0), button, HORIZONTAL_ALIGNMENT_RIGHT, box.size.x - 64.0, 21, style.highlight)
