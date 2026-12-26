extends NTTest

const TOP := 4.0


func _make(count: int, settings: NTCoalSettings = null) -> NTCoalDrive:
	var drive := NTCoalDrive.new(TOP, settings)
	for index in count:
		drive.add_coal()
	return drive


## Runs until the train stands still with no coal. Returns the seconds that took, or 1000 if it never happened.
func _run_out(drive: NTCoalDrive, step := STEP) -> float:
	var seconds := 0.0
	while (drive.fire != NTCoalDrive.Fire.OUT or drive.get_speed() > 0.0) and seconds < 1000.0:
		drive.advance(step)
		seconds += step
	return seconds


func _near(value: float, wanted: float, room: float, claim: String) -> void:
	check(absf(value - wanted) <= room, "%s (it is %.2f, not %.2f)" % [claim, value, wanted])


func test_speed_builds_and_fades() -> void:
	check(_make(0).advance(5.0) == 0.0, "without coal the train goes nowhere")
	# Four coals stay below the blue zone, so this is a normal fire.
	var drive := _make(4)
	drive.advance(7.5)
	_near(drive.get_speed(), 2.0, 0.05, "after 7.5 seconds the train has half its speed")
	drive.advance(32.3)
	_near(drive.get_speed(), TOP, 0.001, "the train is at top speed while coal burns")
	check(drive.fire == NTCoalDrive.Fire.BURNING, "the fire is orange")
	drive.advance(0.4)
	check(drive.fire == NTCoalDrive.Fire.OUT, "four coals burn for 40 seconds")
	drive.advance(12.5)
	_near(drive.get_speed(), 2.0, 0.1, "halfway through coasting, half the speed is left")
	drive.advance(12.7)
	check(drive.get_speed() == 0.0, "the train ends up standing still")


func test_peak_burn_only_in_the_blue_zone() -> void:
	var wanted: Dictionary[int, bool] = {4: false, 5: false, 7: true, 8: true, 9: false}
	for count in wanted:
		var drive := _make(count)
		var peaked := false
		while drive.fire != NTCoalDrive.Fire.OUT:
			drive.advance(STEP)
			peaked = peaked or drive.fire == NTCoalDrive.Fire.PEAK
		check(peaked == wanted[count], "%d coals %s peak burn" % [count, "reach" if wanted[count] else "never reach"])

	var drive := _make(7)
	drive.advance(4.9)
	check(drive.fire == NTCoalDrive.Fire.BURNING, "just before 5 seconds the fire is orange")
	drive.advance(0.2)
	check(drive.fire == NTCoalDrive.Fire.PEAK, "after 5 seconds it is blue")
	drive.add_coal()
	drive.advance(1.0)
	check(drive.fire == NTCoalDrive.Fire.PEAK, "topping up inside the zone keeps it blue")
	drive.add_coal()
	drive.add_coal()
	check(drive.fire == NTCoalDrive.Fire.SMOTHERED, "going over the zone smothers it at once")
	while drive.fire == NTCoalDrive.Fire.SMOTHERED:
		drive.advance(STEP)
	check(drive.fire == NTCoalDrive.Fire.BURNING, "it is a normal fire again below the zone")


func test_peak_burn_makes_momentum_last_longer() -> void:
	# The same coal, once with peak burn and once with a zone that can't be reached.
	var no_peak := NTCoalSettings.new()
	no_peak.peak_build_seconds = 1000.0
	var normal := _run_out(_make(8, no_peak))
	var peak := _run_out(_make(8))
	note("8 coals move the train for %.0f seconds normally and %.0f seconds with peak burn" % [normal, peak])
	_near(normal, 105.0, 0.3, "a normal fire gives 80 seconds of coal and 25 of coasting")
	check(peak > normal * 1.5, "peak burn gives at least half as much time again")

	var coasts: Array[float] = []
	for settings: NTCoalSettings in [no_peak, NTCoalSettings.new()]:
		var drive := _make(8, settings)
		while drive.fire != NTCoalDrive.Fire.OUT:
			drive.advance(STEP)
		coasts.append(_run_out(drive))
	note("after the last coal it coasts for %.0f seconds normally and %.0f seconds after peak burn" % coasts)
	check(coasts[1] > coasts[0] * 2.0, "it coasts at least twice as long after peak burn")


func test_brake_stops_the_train_and_saves_coal() -> void:
	var drive := _make(8)
	drive.advance(20.0)
	check(drive.get_speed() == TOP and drive.extra_momentum > 5.0, "the train is fast and has saved momentum")
	drive.brake_on = true
	drive.advance(3.0)
	_near(drive.get_speed(), 2.0, 0.05, "halfway through braking, half the speed is left")
	drive.advance(3.1)
	check(drive.get_speed() == 0.0, "the brake stops the train in 6 seconds")
	check(drive.fire == NTCoalDrive.Fire.BANKED, "the fire only glows")
	check(drive.extra_momentum == 0.0, "the saved momentum is gone")

	var before := drive.coal
	drive.advance(80.0)
	_near(before - drive.coal, 1.0, 0.02, "80 seconds of standing still use one coal")
	check(drive.extra_momentum == 0.0, "a parked train saves no momentum")
	check(drive.add_coal(), "a stopped train takes coal")
	check(drive.advance(5.0) == 0.0, "it still stands with more coal")
	drive.brake_on = false
	drive.advance(7.5)
	_near(drive.get_speed(), 2.0, 0.05, "without the brake it speeds up again")

	# Too much coal can't be fixed by stopping for a moment.
	drive = _make(9)
	drive.advance(15.0)
	drive.brake_on = true
	drive.advance(7.0)
	drive.brake_on = false
	check(drive.fire == NTCoalDrive.Fire.SMOTHERED, "a smothered fire is still smothered after a stop")


func test_oil_turns_the_fire_blue() -> void:
	check(not _make(0).add_oil(), "oil can't light an empty fire")
	# Two coals could never reach peak burn by themselves.
	var drive := _make(2)
	check(drive.add_oil() and drive.fire == NTCoalDrive.Fire.PEAK, "it turns blue at once")
	check(not drive.add_oil(), "it takes one pod at a time")
	drive.advance(19.0)
	check(drive.fire == NTCoalDrive.Fire.PEAK, "it stays blue for almost 20 seconds")
	drive.advance(1.2)
	check(drive.fire == NTCoalDrive.Fire.BURNING, "then it is a normal fire")
	_near(drive.extra_momentum, 20.0, 0.2, "it saved momentum")

	drive = _make(4)
	drive.brake_on = true
	check(drive.add_oil(), "a stopped train takes oil")
	drive.advance(30.0)
	check(drive.oil_seconds == drive.settings.oil_boost_seconds, "the oil waits while the train stands")
	drive.brake_on = false
	check(drive.fire == NTCoalDrive.Fire.PEAK, "the fire is blue once the train drives on")


func test_limits() -> void:
	var drive := _make(10)
	check(not drive.add_coal() and drive.coal == 10.0, "a full engine takes no more")
	var slow := _run_out(_make(8), 1.0 / 15.0)
	var fast := _run_out(_make(8), 1.0 / 144.0)
	_near(slow, fast, 0.3, "the frame rate doesn't change the rules")


func test_the_end_of_the_track_stops_the_train() -> void:
	var track := add_track()
	track.set_track_points([Vector3.ZERO, Vector3(130.0, 0.0, 0.0)], false)
	var train := add_train(track)
	var drive := NTCoalDrive.new(train.settings.speed)
	train.drive = drive
	for index in 8:
		drive.add_coal()
	for step in 60 * 40:
		train.advance(STEP)
	check(train.is_stopped() and train.get_speed() == 0.0, "the train stands at the end")
	check(drive.fire == NTCoalDrive.Fire.BANKED, "its fire only glows there, so it saves coal")


## Lets a train that is already at top speed climb a slope. Returns the meters it moves until it stands still or the time is over.
func _climb(drive: NTCoalDrive, slope: float, seconds := 200.0) -> float:
	drive._speed_now = TOP
	drive.slope = slope
	var distance := 0.0
	for step in int(seconds * 60.0):
		distance += drive.advance(STEP)
		if drive.get_speed() <= 0.0:
			break
	return distance


func test_a_climb_needs_enough_coal() -> void:
	var weak := _climb(_make(2), 0.1, 20.0)
	var strong := _climb(_make(7), 0.1, 20.0)
	note("on a 10%% slope in 20 seconds, 2 coals climb %.0f m and 7 coals climb %.0f m" % [weak, strong])
	_near(strong, 80.0, 0.5, "7 coals climb a 10% slope at top speed")
	check(weak < 60.0, "2 coals can't keep it up")
	check(_make(8).get_steepest_climb() > _make(4).get_steepest_climb(), "more coal climbs steeper slopes")

	var blue := _make(2)
	blue.add_oil()
	check(blue.get_steepest_climb() > _make(2).get_steepest_climb() + 0.02, "a blue fire climbs steeper slopes")
	_near(_climb(blue, 0.09, 15.0), 60.0, 0.5, "and keeps top speed where the same coal couldn't")

	# Momentum saved from peak burn also helps on a hill.
	var saved := _make(0)
	saved.extra_momentum = 40.0
	var with := _climb(saved, 0.1)
	var without := _climb(_make(0), 0.1)
	note("without coal it climbs %.0f m, and %.0f m with saved momentum" % [without, with])
	check(with > without * 2.0, "saved momentum carries it at least twice as far")


func test_it_rolls_back_without_momentum() -> void:
	var drive := _make(0)
	_climb(drive, 0.1)
	var back := drive.advance(5.0)
	check(back < -2.0 and drive.is_rolling_back(), "it rolls back after losing its momentum")
	var speed := drive.get_speed()
	drive.advance(2.0)
	check(drive.get_speed() < speed, "it rolls back faster and faster")
	drive.advance(60.0)
	_near(drive.get_speed(), -6.0, 0.01, "but never faster than the limit")

	for index in 7:
		drive.add_coal()
	drive.advance(30.0)
	check(drive.get_speed() > 0.0, "enough coal turns it around")

	drive = _make(0)
	drive.slope = 0.02
	check(drive.advance(10.0) == 0.0, "a gentle slope doesn't move a train that stands still")


func test_the_brake_slows_a_slide() -> void:
	var drive := _make(0)
	drive.slope = 0.1
	drive.advance(8.0)
	var speed := -drive.get_speed()
	drive.brake_on = true
	drive.advance(1.0)
	check(drive.is_rolling_back(), "it still slides right after braking")
	var slide := 1.0 * speed
	var seconds := 1.0
	while drive.is_rolling_back() and seconds < 60.0:
		slide -= drive.advance(STEP)
		seconds += STEP
	note("braking from %.1f m/s backwards on a 10%% slope takes %.1f seconds and %.0f m" % [speed, seconds, slide])
	check(seconds > 3.0 and seconds < 15.0, "it slides for a while and then stops")
	check(drive.advance(30.0) == 0.0, "the brake holds it on the hill")
	check(drive.add_coal() and drive.fire == NTCoalDrive.Fire.BANKED, "coal can be added there, and only glows")
	drive.brake_on = false
	drive.advance(3.0)
	check(drive.is_rolling_back(), "one coal isn't enough, so without the brake it rolls back again")


func test_downhill_and_the_start_of_the_track() -> void:
	var drive := _make(0)
	drive.slope = -0.1
	drive.advance(60.0)
	_near(drive.get_speed(), 6.0, 0.01, "it rolls downhill without coal, up to the limit")
	drive.brake_on = true
	drive.advance(20.0)
	check(drive.get_speed() == 0.0, "the brake stops it downhill too")

	drive = _make(0)
	drive.slope = 0.1
	drive.track_behind = 20.0
	_near(drive.advance(60.0), -20.0, 0.3, "rolling back stops at the start of the track")
