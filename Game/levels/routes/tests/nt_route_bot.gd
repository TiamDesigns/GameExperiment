class_name NTRouteBot
extends RefCounted
## Plays a whole trip on preset paths without pictures, with the real coal rules. It answers like a certain kind of player.

enum Player {
	## Picks anything.
	RANDOM,
	## Takes the shortest path and drives on.
	HURRIED,
	## Looks at what the map shows and goes for what the train is short of.
	THOUGHTFUL,
}

const STEP := 0.1
## Coal the crew keeps in the fire.
const FIRE_LEVEL := 5.5

var run: NTRouteRun
var drive: NTCoalDrive
var player := Player.RANDOM
## How often the bot wins a battle.
var win_share := 0.85
## Whether the bot puts coal on the fire.
var feeds := true

var choices_seen: Array[int] = []
var least_fog := INF
var seconds_fire_out := 0.0
var seconds_hungry := 0.0
var seconds_damaged := 0.0

var _random := RandomNumberGenerator.new()


func _init(new_run: NTRouteRun, new_player: Player, luck := 0) -> void:
	run = new_run
	player = new_player
	_random.seed = hash([run.region.map_seed, new_player, luck])
	drive = NTCoalDrive.new(run.settings.train_speed, load("res://coal/coal_settings.tres") as NTCoalSettings)
	for piece in NTWholeTrip.FIRST_COAL:
		drive.add_coal()


func play(first_nose: float, most_seconds := 900.0) -> void:
	var nose := first_nose
	run.nose = nose
	_pick()
	while run.seconds < most_seconds and run.state != NTTrackRun.State.ARRIVED and run.state != NTTrackRun.State.LOST:
		if run.state == NTTrackRun.State.MEETING:
			drive.brake_on = true
			if drive.get_speed() < 0.05:
				_answer()
		else:
			drive.brake_on = false
			if not run.is_station_reached and run.get_seconds_to_junction() < 12.0:
				_pick()
			drive.speed = run.get_top_speed()
		if feeds and drive.coal < FIRE_LEVEL and run.take_coal():
			drive.add_coal()
		drive.track_left = run.plan.get_length() - nose
		var ahead := run.plan.curve.sample_baked(nose).y
		drive.slope = (ahead - run.plan.curve.sample_baked(maxf(nose - 80.0, 0.0)).y) / 80.0
		nose += drive.advance(STEP)
		run.advance(STEP, nose)
		if run.state == NTTrackRun.State.RIDING:
			least_fog = minf(least_fog, run.get_fog_distance())
			seconds_fire_out += STEP if drive.coal <= 0.0 else 0.0
			seconds_hungry += STEP if run.is_hungry() else 0.0
			seconds_damaged += STEP if run.damage > 0 else 0.0


func _pick() -> void:
	var choices := run.get_choices()
	choices_seen.append(choices.size())
	var best: NTTrackProposal = choices[_random.randi() % choices.size()]
	if player != Player.RANDOM:
		var least := INF
		for choice in choices:
			var badness := _get_badness(choice as NTRouteProposal)
			if badness < least:
				least = badness
				best = choice
	run.pick(best)


func _get_badness(proposal: NTRouteProposal) -> float:
	var badness := proposal.seconds
	if player == Player.HURRIED:
		return badness
	for site in proposal.path.sites:
		if not run.is_known(site):
			badness += 4.0
			continue
		match site.find:
			NTRouteSite.Find.MONSTERS:
				badness += 14.0
			NTRouteSite.Find.COAL:
				badness -= 30.0 if run.supplies.coal < 8 else 8.0
			NTRouteSite.Find.FOOD:
				badness -= 25.0 if run.supplies.food < 5 else 6.0
			NTRouteSite.Find.PARTS:
				badness -= 25.0 if run.supplies.parts < 2 else 4.0
			_:
				badness -= 5.0
	return badness


func _answer() -> void:
	if run.meeting.is_battle():
		run.finish_battle(_random.randf() < win_share)
		return
	var open: Array[int] = []
	for index in run.get_event_choices().size():
		if run.can_choose(index):
			open.append(index)
	run.choose(open[_random.randi() % open.size()])
