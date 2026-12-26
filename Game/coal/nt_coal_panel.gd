class_name NTCoalPanel
extends Control
## Shows the fire, coal, speed and extra momentum, for testing the numbers.

const WIDTH := 460.0
const BAR_HEIGHT := 20.0
const BLUE := Color(0.25, 0.6, 1.0)
const WARNING := Color(1.0, 0.45, 0.35)
const EMPTY := Color(0.15, 0.15, 0.17)

var engine: NTCoalEngine
var hero: NTHero


func _ready() -> void:
	NTCoalText.load_words()
	custom_minimum_size = Vector2(WIDTH, 362.0)


func _process(_delta: float) -> void:
	queue_redraw()


func _draw() -> void:
	if engine == null:
		return
	var drive := engine.drive
	var settings := drive.settings
	var color := NTFireLooks.COLORS[drive.fire].lightened(0.15) if drive.fire != NTCoalDrive.Fire.OUT else Color.WHITE
	draw_rect(Rect2(Vector2.ZERO, custom_minimum_size), Color(0.0, 0.0, 0.0, 0.65))
	_write(_get_state_words(drive), 40.0, 28, WARNING if drive.is_rolling_back() else color)

	_write(tr("Coal.Panel.Coal") % [drive.coal, settings.max_coal], 76.0, 20)
	_draw_bar(88.0, drive.coal / settings.max_coal, color)
	# The frame marks where the coal has to stay for peak burn.
	var bar := WIDTH - 40.0
	draw_rect(Rect2(20.0 + bar * settings.peak_min_coal / settings.max_coal, 85.0, bar * (settings.peak_max_coal - settings.peak_min_coal) / settings.max_coal, BAR_HEIGHT + 6.0), BLUE, false, 3.0)

	_write(tr("Coal.Panel.Speed") % drive.get_speed(), 140.0, 20)
	_draw_bar(152.0, absf(drive.get_speed()) / maxf(drive.speed, 0.1), WARNING if drive.is_rolling_back() else Color(0.85, 0.85, 0.85))
	_write(tr("Coal.Panel.ExtraMomentum") % drive.extra_momentum, 204.0, 20)
	_draw_bar(216.0, drive.extra_momentum / maxf(settings.max_extra_momentum_seconds, 1.0), BLUE)

	if hero != null:
		_write(tr("Coal.Panel.Carrying") % [hero.carried_coal, hero.settings.max_carried_coal, NTOilPouch.get_count(hero), settings.max_carried_oil], 270.0, 20)
	var too_steep := drive.slope > drive.get_steepest_climb()
	_write(tr("Coal.Panel.Slope") % [_as_percent(drive.slope), _as_percent(drive.get_steepest_climb())], 304.0, 20, WARNING if too_steep else Color.WHITE)
	if drive.brake_on:
		_write(tr("Coal.Panel.Brake"), 338.0, 20, NTCoalEngine.HANDLE.lightened(0.2))
	if drive.oil_seconds > 0.0:
		_write(tr("Coal.Panel.Oil") % drive.oil_seconds, 338.0, 20, NTOilPouch.POD, 220.0 if drive.brake_on else 20.0)


func _as_percent(steepness: float) -> int:
	return roundi(steepness * 100.0)


func _get_state_words(drive: NTCoalDrive) -> String:
	if drive.is_rolling_back():
		return tr("Coal.State.RollingBack")
	match drive.fire:
		NTCoalDrive.Fire.BURNING:
			return tr("Coal.State.TurningBlue") if drive.get_peak_progress() > 0.0 else tr("Coal.State.Burning")
		NTCoalDrive.Fire.PEAK:
			return tr("Coal.State.Peak")
		NTCoalDrive.Fire.SMOTHERED:
			return tr("Coal.State.Smothered")
		NTCoalDrive.Fire.BANKED:
			return tr("Coal.State.Banked") % drive.settings.stopped_burn_times
	return tr("Coal.State.Coasting") if drive.get_speed() != 0.0 else tr("Coal.State.NoCoal")


func _write(words: String, y: float, font_size: int, color := Color.WHITE, x := 20.0) -> void:
	draw_string(get_theme_default_font(), Vector2(x, y), words, HORIZONTAL_ALIGNMENT_LEFT, -1.0, font_size, color)


func _draw_bar(y: float, share: float, color: Color) -> void:
	draw_rect(Rect2(20.0, y, WIDTH - 40.0, BAR_HEIGHT), EMPTY)
	draw_rect(Rect2(20.0, y, (WIDTH - 40.0) * clampf(share, 0.0, 1.0), BAR_HEIGHT), color)
