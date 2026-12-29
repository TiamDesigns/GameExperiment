class_name NTTrackRun
extends RefCounted
## One trip from town to town: the land, the track, the black fog and what the train meets.
## It holds the rules only, so a test can play it without pictures.

signal met(site: NTRegionSite)
signal arrived
signal lost

const FIRST_TRACK := 330.0
## New track has to stay this far inside the edge of the map.
const EDGE := 25.0
const SHORTEST := 60.0
## The train is up to 15 m wide on two parallel tracks, so lines need this much room between their middles.
const TRACK_GAP := 24.0
## The train arrives when it is this close to the next town.
const TOWN_REACH := 100.0

enum State { WAITING, RIDING, MEETING, ARRIVED, LOST }

var settings: NTTrackLayingSettings
var region: NTRegionMap
var plan: NTTrackPlan
var state := State.WAITING

## The fog covers everything west of this line, in meters.
var fog_x := 0.0
var flares := 0
var seconds := 0.0
## What the train met so far, in order.
var log: Array[NTRegionSite] = []
var meeting: NTRegionSite
## Pieces of track laid so far, also those taken back.
var pieces_laid := 0

var nose := 0.0
var _train_length := 0.0
var _last_look := -INF
## One way finder for each level of care, and the version of the map it was made for.
var _finders: Dictionary[float, AStarGrid2D] = {}
var _finder_versions: Dictionary[float, int] = {}


func _init(new_settings: NTTrackLayingSettings, map_seed: int, train_length := 92.0) -> void:
	settings = new_settings
	region = NTRegionMap.new(map_seed, settings.site_count)
	plan = NTTrackPlan.new(region.start, 0.0, FIRST_TRACK, settings.rail_stock)
	flares = settings.flares
	fog_x = -settings.fog_head_start
	_train_length = train_length
	nose = train_length


## Moves the fog and checks what the train reached. The nose is how far the train is along the track, in meters.
func advance(delta: float, new_nose: float) -> void:
	nose = new_nose
	if state != State.RIDING:
		return
	seconds += delta
	fog_x += settings.fog_speed * delta
	var at := get_train_place()
	if nose - _last_look >= NTRegionMap.CELL:
		_last_look = nose
		plan.pick_up_behind(nose - _train_length)
		region.uncover(at, settings.sight)
	if _has_arrived(at):
		state = State.ARRIVED
		arrived.emit()
		return
	if at.x < fog_x:
		state = State.LOST
		lost.emit()
		return
	for site in region.sites:
		if not site.visited and site.at.distance_to(at) < settings.site_reach:
			_meet(site)
			return


## Returns the time from the end of a line to the town if nothing is in the way, in seconds. Facing away from it costs extra.
func estimate_time_after(line: PackedVector2Array) -> float:
	var offset := region.town - line[line.size() - 1]
	if offset.length() < TOWN_REACH:
		return 0.0
	var turn := absf(angle_difference(NTTrackShapes.get_end_heading(line, plan.get_end()), offset.angle()))
	return (offset.length() + turn * 110.0) / settings.train_speed


## Goes on after a fight or a find.
func leave_site() -> void:
	if state != State.MEETING:
		return
	if meeting.is_battle():
		fog_x += settings.fog_gain_per_battle
	meeting = null
	state = State.RIDING


func get_train_place() -> Vector2:
	return plan.get_point_at(nose)


## Returns the top speed on the ground under the engine.
func get_top_speed() -> float:
	if state != State.RIDING:
		return 0.0
	match region.get_ground(get_train_place()):
		NTRegionMap.Ground.DUNES:
			return settings.train_speed * settings.dune_speed_share
		NTRegionMap.Ground.HILLS:
			return settings.train_speed * settings.hill_speed_share
	return settings.train_speed


## Returns how far the fog is behind the tail of the train, in meters. Below zero it has reached the last car.
func get_fog_distance() -> float:
	return plan.get_point_at(maxf(nose - _train_length, 0.0)).x - fog_x


## Returns the time until the track ends at top speed, in seconds.
func get_seconds_of_track() -> float:
	return maxf(plan.get_length() - nose, 0.0) / settings.train_speed


## Checks a line that starts at the end of the track, and works out what it costs.
func propose(line: PackedVector2Array, name_key := "") -> NTTrackProposal:
	var proposal := NTTrackProposal.new()
	proposal.line = line
	proposal.name_key = name_key
	proposal.length = line.size() * NTTrackShapes.STEP
	if proposal.length < SHORTEST:
		proposal.problem = NTTrackProposal.Problem.TOO_SHORT
		return proposal
	var unknown := 0
	for at in line:
		var ground := region.get_known_ground(at)
		proposal.rail += _get_rail_cost(ground)
		match ground:
			NTRegionMap.Ground.CANYON, NTRegionMap.Ground.WATER:
				proposal.bridge += NTTrackShapes.STEP
			NTRegionMap.Ground.ROCK:
				proposal.rock += NTTrackShapes.STEP
			NTRegionMap.Ground.DUNES:
				proposal.dunes += NTTrackShapes.STEP
			NTRegionMap.Ground.HILLS:
				proposal.hills += NTTrackShapes.STEP
		unknown += 0 if region.is_seen(at) else 1
	proposal.unknown_share = unknown / float(line.size())
	var slower := proposal.dunes * (1.0 / settings.dune_speed_share - 1.0) + proposal.hills * (1.0 / settings.hill_speed_share - 1.0)
	proposal.seconds = (proposal.length + slower) / settings.train_speed
	for site in region.sites:
		if not site.visited and (site.hinted or region.is_seen(site.at)) and _is_near(site.at, line, settings.site_reach):
			proposal.hints += 1
	proposal.problem = _find_problem(proposal)
	return proposal


## Lays a proposal. Returns false if it isn't legal.
func lay(proposal: NTTrackProposal) -> bool:
	if proposal == null or not proposal.is_legal() or state == State.ARRIVED or state == State.LOST:
		return false
	var costs := PackedFloat32Array()
	for at in proposal.line:
		costs.append(_get_rail_cost(region.get_ground(at)))
	plan.lay(proposal.line, costs)
	pieces_laid += 1
	if state == State.WAITING:
		state = State.RIDING
	return true


## Track closer than this can't be taken back, because the train couldn't stop in time.
func get_safe_distance() -> float:
	return nose + settings.train_speed * settings.train_speed / (2.0 * NTTrainDrive.BRAKING) + 15.0


## Shoots a flare that uncovers a part of the map. Returns false without one.
func fire_flare(at: Vector2) -> bool:
	if flares <= 0:
		return false
	flares -= 1
	region.uncover(at, settings.flare_sight)
	return true


## Finds a way over the known ground from the end of the track. A higher care avoids bridges, rock and dunes more.
func find_way(to: Vector2, care := 1.0) -> PackedVector2Array:
	var from := plan.get_end()
	# Starting a little ahead keeps the way from turning back through the track.
	var ahead := _clamp_inside(from + Vector2.from_angle(plan.get_end_heading()) * 35.0)
	var way := PackedVector2Array([ahead])
	way.append_array(_get_finder(care).get_point_path(_to_cell(ahead), _to_cell(_clamp_inside(to))))
	way.append(_clamp_inside(to))
	return way


## Returns true if the train is at the next town.
func _has_arrived(at: Vector2) -> bool:
	return at.distance_to(region.town) < TOWN_REACH


func _meet(site: NTRegionSite) -> void:
	site.visited = true
	region.uncover(site.at, 60.0)
	meeting = site
	log.append(site)
	state = State.MEETING
	match site.kind:
		NTRegionSite.Kind.RAILS:
			plan.rail_left += 200.0
		NTRegionSite.Kind.LOOKOUT:
			region.uncover(site.at, 320.0)
		NTRegionSite.Kind.RUIN:
			flares += 1
	met.emit(site)


func _get_rail_cost(ground: NTRegionMap.Ground) -> float:
	match ground:
		NTRegionMap.Ground.CANYON, NTRegionMap.Ground.WATER:
			return NTTrackShapes.STEP * settings.bridge_cost
		NTRegionMap.Ground.ROCK:
			return NTTrackShapes.STEP * settings.rock_cost
	return NTTrackShapes.STEP


func _find_problem(proposal: NTTrackProposal) -> NTTrackProposal.Problem:
	var inside := Rect2(Vector2.ZERO, NTRegionMap.SIZE).grow(-EDGE)
	for at in proposal.line:
		if not inside.has_point(at):
			return NTTrackProposal.Problem.OFF_THE_MAP
	# After the last piece there has to be room to turn around, or the train could get stuck in a corner.
	var heading := NTTrackShapes.get_end_heading(proposal.line, plan.get_end())
	if not _can_turn(proposal.get_end(), heading, 1.0, inside) and not _can_turn(proposal.get_end(), heading, -1.0, inside):
		return NTTrackProposal.Problem.NO_WAY_ON
	if _crosses_track(proposal.line):
		return NTTrackProposal.Problem.CROSSES_TRACK
	if proposal.rail > plan.rail_left:
		return NTTrackProposal.Problem.NOT_ENOUGH_RAIL
	return NTTrackProposal.Problem.NONE


func _can_turn(at: Vector2, heading: float, side: float, inside: Rect2) -> bool:
	# A real bend starts gently, so it needs more room than a circle.
	var radius := NTTrackShapes.MIN_RADIUS + 20.0
	var middle := at + Vector2.from_angle(heading) * 20.0 + Vector2.from_angle(heading + side * PI * 0.5) * radius
	for step in range(1, 5):
		if not inside.has_point(middle + Vector2.from_angle(heading - side * PI * 0.5 + side * PI * 0.25 * step) * radius):
			return false
	return true


func _crosses_track(line: PackedVector2Array) -> bool:
	const NEAR := 8
	var all := plan.get_live_points()
	var first := all.size()
	all.append_array(line)
	var limit := TRACK_GAP * TRACK_GAP
	for index in range(first, all.size()):
		var at := all[index]
		# Points close together along the track are close on the map too, so they don't count.
		var other := 0
		while other < index - NEAR:
			var distance := at.distance_squared_to(all[other])
			if distance < limit:
				return true
			# Far away points can't be reached for a while, so skip them.
			other += maxi(1, floori((sqrt(distance) - TRACK_GAP) / NTTrackShapes.STEP))
	return false


func _is_near(place: Vector2, line: PackedVector2Array, reach: float) -> bool:
	for index in range(0, line.size(), 3):
		if line[index].distance_squared_to(place) < reach * reach:
			return true
	return false


func _get_finder(care: float) -> AStarGrid2D:
	if _finder_versions.get(care, -1) == region.seen_version:
		return _finders[care]
	var finder := AStarGrid2D.new()
	finder.region = Rect2i(0, 0, NTRegionMap.COLUMNS, NTRegionMap.ROWS)
	finder.cell_size = Vector2.ONE * NTRegionMap.CELL
	finder.offset = Vector2.ONE * NTRegionMap.CELL * 0.5
	finder.update()
	for row in NTRegionMap.ROWS:
		for column in NTRegionMap.COLUMNS:
			var extra := 0.0
			match region.get_known_ground((Vector2(column, row) + Vector2.ONE * 0.5) * NTRegionMap.CELL):
				NTRegionMap.Ground.CANYON, NTRegionMap.Ground.WATER:
					extra = 3.0
				NTRegionMap.Ground.ROCK:
					extra = 4.0
				NTRegionMap.Ground.DUNES:
					extra = 0.6
				NTRegionMap.Ground.HILLS:
					extra = 1.0
			if extra > 0.0:
				finder.set_point_weight_scale(Vector2i(column, row), 1.0 + extra * care)
	_finders[care] = finder
	_finder_versions[care] = region.seen_version
	return finder


func _to_cell(at: Vector2) -> Vector2i:
	return Vector2i((at / NTRegionMap.CELL).floor()).clamp(Vector2i.ZERO, Vector2i(NTRegionMap.COLUMNS - 1, NTRegionMap.ROWS - 1))


func _clamp_inside(at: Vector2) -> Vector2:
	return at.clamp(Vector2.ONE * (EDGE + 15.0), NTRegionMap.SIZE - Vector2.ONE * (EDGE + 15.0))
