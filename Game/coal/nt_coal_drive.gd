class_name NTCoalDrive
extends NTTrainDrive
## The rules for burning coal, braking, hills, and the momentum that gives the train.
## It knows nothing about the track or how the fire looks, so tests can run it alone.

enum Fire {
	## There is no coal, so the train coasts.
	OUT,
	## A normal orange fire.
	BURNING,
	## The blue fire. Coal lasts longer and the train saves extra momentum.
	PEAK,
	## Too much coal was added. It still pulls, but can't reach peak burn until the coal burns down below the blue zone.
	SMOTHERED,
	## The train is held still, so the coal only glows and lasts much longer.
	BANKED,
}

## Long steps are cut into pieces of this size, so a slow PC plays by the same rules as a fast one.
const MAX_STEP := 1.0 / 60.0

var settings: NTCoalSettings
var fire := Fire.OUT
## Coal left. A half-burned piece counts as a half.
var coal := 0.0
var brake_on := false:
	set(value):
		brake_on = value
		_update_fire(0.0)
## Seconds of slower coasting saved.
var extra_momentum := 0.0
## Seconds of blue fire left from an oil pod. They don't run down while the train is held still.
var oil_seconds := 0.0

var _speed_now := 0.0
var _peak_built := 0.0
var _smothered := false


func _init(top_speed := 0.0, new_settings: NTCoalSettings = null) -> void:
	super(top_speed)
	settings = new_settings if new_settings != null else NTCoalSettings.new()


## Adds one coal. Returns false and adds nothing if there is no room for a whole one.
func add_coal() -> bool:
	if not has_room():
		return false
	coal += 1.0
	# Update now, so the fire changes in the same step as the button press.
	_update_fire(0.0)
	return true


func has_room() -> bool:
	return coal + 1.0 <= settings.max_coal


## Adds one oil pod, which turns the fire blue for a while with any amount of coal.
## Returns false and adds nothing if there is no coal to light, or the last pod still burns.
func add_oil() -> bool:
	if not can_add_oil():
		return false
	oil_seconds = settings.oil_boost_seconds
	_update_fire(0.0)
	return true


func can_add_oil() -> bool:
	return coal > 0.0 and oil_seconds <= 0.0


## Returns true if the brake or the end of the track keeps the train standing still.
func is_held_still() -> bool:
	return (brake_on or track_left <= 0.0) and _speed_now == 0.0


## Returns how close the fire is to peak burn, from 0 to 1.
func get_peak_progress() -> float:
	if fire == Fire.PEAK:
		return 1.0
	return clampf(_peak_built / settings.peak_build_seconds, 0.0, 1.0) if settings.peak_build_seconds > 0.0 else 0.0


## Returns the steepest slope this fire can still climb, in meters up for every meter forward. It is 0 without coal.
func get_steepest_climb() -> float:
	if fire == Fire.OUT or settings.hill_pull <= 0.0:
		return 0.0 if fire == Fire.OUT else INF
	return speed / settings.speed_up_seconds / settings.hill_pull + _get_coal_climb()


func is_rolling_back() -> bool:
	return get_speed() < 0.0


func advance(delta: float) -> float:
	var distance := 0.0
	while delta > 0.0:
		var step := minf(delta, MAX_STEP)
		var moved := _advance_step(step)
		distance += moved
		track_left -= moved
		track_behind += moved
		delta -= step
	return distance


func get_speed() -> float:
	return clampf(_speed_now, -_get_safe_roll_back(), get_safe_speed())


func stop_moving() -> void:
	_speed_now = 0.0
	extra_momentum = 0.0


## Takes speed away at once, such as when the train breaks through ice. The share is from 0 to 1.
func lose_speed(share: float) -> void:
	_speed_now *= 1.0 - clampf(share, 0.0, 1.0)


func _advance_step(step: float) -> float:
	var start_speed := _speed_now
	_update_speed(step)

	var burn_seconds := settings.seconds_per_coal
	if is_held_still():
		# Oil and peak burn wait too. Otherwise a parked train could save up momentum almost for free.
		burn_seconds *= settings.stopped_burn_times
		extra_momentum = 0.0
	else:
		if fire == Fire.PEAK:
			burn_seconds = settings.peak_seconds_per_coal
			if not brake_on and _speed_now > 0.0:
				extra_momentum = minf(extra_momentum + settings.extra_momentum_per_second * step, settings.max_extra_momentum_seconds)
		oil_seconds = maxf(0.0, oil_seconds - step)
	coal = maxf(0.0, coal - step / burn_seconds)
	_update_fire(step)
	return (start_speed + _speed_now) * 0.5 * step


## The slope pushes, the fire pushes, and the wheels or the brake work against whatever way the train goes.
func _update_speed(step: float) -> void:
	var hill := -settings.hill_pull * slope
	var grip := speed / settings.coast_seconds
	if brake_on:
		grip = speed / settings.brake_seconds
		if hill * _speed_now > 0.0 or _speed_now == 0.0:
			# Downhill the brake is weaker, but it always wins. A train that stands with the brake on never starts to roll.
			grip = maxf(grip, absf(hill) + grip * settings.slide_brake_share)
	elif fire != Fire.OUT:
		if hill < 0.0:
			hill = minf(0.0, hill + settings.hill_pull * _get_coal_climb())
		if _speed_now >= 0.0 and _speed_now <= speed:
			grip = 0.0
	elif extra_momentum > 0.0 and _speed_now > 0.0:
		grip /= settings.extra_momentum_times
		if hill < 0.0:
			hill /= settings.extra_momentum_times
		extra_momentum = maxf(0.0, extra_momentum - step)

	_speed_now += hill * step
	if fire != Fire.OUT and not brake_on and _speed_now < speed:
		# The fire never pushes past the top speed. Only a slope does that.
		_speed_now = minf(speed, _speed_now + speed / settings.speed_up_seconds * step)
	_speed_now = move_toward(_speed_now, 0.0, grip * step)
	var most := speed * settings.max_roll_share
	_speed_now = clampf(_speed_now, -minf(most, _get_safe_roll_back()), minf(most, get_safe_speed()))
	if _speed_now < 0.0:
		extra_momentum = 0.0


func _get_coal_climb() -> float:
	return coal * settings.climb_per_coal * (settings.peak_climb_times if fire == Fire.PEAK else 1.0)


## Returns the highest speed for rolling back that still lets the train stop before the start of its track.
func _get_safe_roll_back() -> float:
	return sqrt(2.0 * BRAKING * maxf(track_behind, 0.0))


func _update_fire(step: float) -> void:
	if coal > settings.peak_max_coal:
		_smothered = true
	elif coal < settings.peak_min_coal or coal <= 0.0:
		_smothered = false
	var builds_peak := coal > 0.0 and coal >= settings.peak_min_coal and not _smothered and not is_held_still()
	_peak_built = _peak_built + step if builds_peak else 0.0

	if coal <= 0.0:
		fire = Fire.OUT
		oil_seconds = 0.0
	elif is_held_still():
		fire = Fire.BANKED
	elif oil_seconds > 0.0 or (builds_peak and _peak_built >= settings.peak_build_seconds):
		fire = Fire.PEAK
	else:
		fire = Fire.SMOTHERED if _smothered else Fire.BURNING
