class_name NTTrackBot
extends RefCounted
## Plays a whole trip with one way of laying track, through the same buttons a player uses.

const STEP := 0.5
## The bot lays more track when less than this is left, in seconds. A person can be much later.
const PLAN_AHEAD := 60.0

var run: NTTrackRun
var way: NTLayingWay
var pieces := 0
var stuck := 0
var seconds_stopped := 0.0
var least_track := INF
var sharpest := INF

var _random := RandomNumberGenerator.new()


func _init(new_run: NTTrackRun, new_way: NTLayingWay) -> void:
	run = new_run
	way = new_way
	_random.seed = run.region.map_seed


func play(max_seconds := 1500.0) -> void:
	way.refresh()
	_lay()
	var nose := run.nose
	while run.seconds < max_seconds and run.state != NTTrackRun.State.ARRIVED and run.state != NTTrackRun.State.LOST:
		if run.state == NTTrackRun.State.MEETING:
			run.leave_site()
		if run.get_seconds_of_track() < PLAN_AHEAD and run.plan.get_end().distance_to(run.region.town) > NTTrackRun.TOWN_REACH:
			_lay()
		if run.state == NTTrackRun.State.WAITING:
			break
		var left := run.plan.get_length() - nose
		if left < 1.0:
			seconds_stopped += STEP
		least_track = minf(least_track, run.get_seconds_of_track())
		nose += minf(run.get_top_speed() * STEP, left)
		run.advance(STEP, nose)
	sharpest = NTTrackShapes.get_sharpest_radius(run.plan.points)


func _lay() -> void:
	way.refresh()
	var laid := false
	if way is NTWayRoutes:
		way.change_option(_random.randi_range(0, 2) if _random.randf() < 0.5 else 0)
		laid = way.press()
	elif way is NTWayPieces:
		laid = _lay_piece(way as NTWayPieces)
	else:
		laid = _lay_toward_town()
	pieces += 1 if laid else 0
	stuck += 0 if laid else 1


func _lay_piece(hand: NTWayPieces) -> bool:
	var best := Vector2i(-1, 0)
	var least := INF
	for index in NTWayPieces.HAND:
		for flipped in 2:
			var proposal := hand.get_proposal(index, flipped == 1)
			if proposal.is_legal() and _get_badness(proposal) < least:
				least = _get_badness(proposal)
				best = Vector2i(index, flipped)
	if best.x < 0:
		return false
	hand.change_option(best.x - hand.get_chosen_index())
	if hand.is_flipped() != (best.y == 1):
		hand.flip()
	return hand.press()


## Points at a few places on the way to the town and uses the first that works.
func _lay_toward_town() -> bool:
	var from := run.plan.get_end()
	var town := (run.region.town - from).angle()
	for degrees: float in [_random.randf_range(-25.0, 25.0), 0.0, 40.0, -40.0, 80.0, -80.0, 120.0, -120.0, 180.0]:
		var to := from + Vector2.from_angle(town + deg_to_rad(degrees)) * minf(380.0, from.distance_to(run.region.town))
		if way is NTWayPencil:
			way.point_at(from)
			way.press()
			for step in range(1, 25):
				way.point_at(from.lerp(to, step / 24.0))
			if way.release():
				return true
		else:
			way.point_at(to)
			if way.press():
				return true
	return false


func _get_badness(proposal: NTTrackProposal) -> float:
	return proposal.seconds + run.estimate_time_after(proposal.line) + (proposal.rail - proposal.length) * 0.05
