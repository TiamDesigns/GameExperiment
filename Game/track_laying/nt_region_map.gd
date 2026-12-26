class_name NTRegionMap
extends RefCounted
## The land between two towns, made from a seed when the game starts.
##
## The player always sees the general terrain, as an old survey map would show it: rough shapes, no details.
## The exact ground and the places on it stay hidden until something uncovers them.
## A position is in meters. X goes east, toward the next town, and Y goes south. In the 3D world that Y is Z.

enum Ground { FLATS, DUNES, ROCK, CANYON, WATER, OASIS, HILLS }

const SIZE := Vector2(1600.0, 1000.0)
const CELL := 10.0
const COLUMNS := 160
const ROWS := 100
## The old map only knows the ground in blocks of this many cells.
const SURVEY_CELLS := 5
## No sites and no rough ground this close to either town.
const TOWN_CLEARING := 110.0
## The highest hill, in meters above the plain.
const HILL_HEIGHT := 14.0

var map_seed := 0
var start := Vector2.ZERO
var town := Vector2.ZERO
var sites: Array[NTRegionSite] = []

## Goes up every time something is uncovered, so a picture of the map knows when to update.
var seen_version := 0

var _ground := PackedByteArray()
var _survey := PackedByteArray()
var _seen := PackedByteArray()
var _height := PackedFloat32Array()


func _init(new_seed: int, site_count := 32) -> void:
	map_seed = new_seed
	var random := RandomNumberGenerator.new()
	random.seed = new_seed
	start = Vector2(20.0, random.randf_range(300.0, 700.0))
	town = Vector2(1420.0, random.randf_range(250.0, 750.0))
	_make_ground(random)
	_make_survey()
	_make_sites(random, site_count)
	_seen.resize(COLUMNS * ROWS)
	uncover(start, 150.0)
	uncover(start + Vector2(170.0, 0.0), 140.0)
	uncover(start + Vector2(330.0, 0.0), 130.0)
	uncover(town, 90.0)


## Returns the exact ground, also where the player hasn't been.
func get_ground(at: Vector2) -> Ground:
	return _ground[_index(at)] as Ground


## Returns the ground as far as the player knows it: exact where they have looked, rough everywhere else.
func get_known_ground(at: Vector2) -> Ground:
	var index := _index(at)
	return (_ground[index] if _seen[index] > 0 else _survey[index]) as Ground


func is_seen(at: Vector2) -> bool:
	return _seen[_index(at)] > 0


## Returns how high the land is, from -1 at the bottom of a canyon to 1 on top of a plateau.
func get_height(at: Vector2) -> float:
	return _height[_index(at)]


## Returns how far the ground is above the plain, in meters. Only hills count, because track goes through rock and over canyons on the level.
## The track itself is still level. This is here for the climbs that coal and momentum will need.
func get_climb_height(at: Vector2) -> float:
	return get_height(at) * HILL_HEIGHT if get_ground(at) == Ground.HILLS else 0.0


## Uncovers everything within a radius. Returns true if anything there was new.
func uncover(at: Vector2, radius: float) -> bool:
	var found := false
	var low := Vector2i(((at - Vector2.ONE * radius) / CELL).floor()).maxi(0)
	var high := Vector2i(((at + Vector2.ONE * radius) / CELL).ceil())
	for row in range(low.y, mini(high.y, ROWS - 1) + 1):
		for column in range(low.x, mini(high.x, COLUMNS - 1) + 1):
			var index := row * COLUMNS + column
			if _seen[index] == 0 and at.distance_to((Vector2(column, row) + Vector2.ONE * 0.5) * CELL) <= radius:
				_seen[index] = 255
				found = true
	if found:
		seen_version += 1
	return found


## Returns the share of the map that is uncovered, from 0 to 1.
func get_seen_share() -> float:
	return 1.0 - _seen.count(0) / float(_seen.size())


## One pixel per cell: red is the exact ground, green the rough ground of the old map.
func make_ground_image() -> Image:
	var bytes := PackedByteArray()
	bytes.resize(COLUMNS * ROWS * 2)
	for index in COLUMNS * ROWS:
		bytes[index * 2] = _ground[index] * 32
		bytes[index * 2 + 1] = _survey[index] * 32
	return Image.create_from_data(COLUMNS, ROWS, false, Image.FORMAT_RG8, bytes)


func make_height_image() -> Image:
	var bytes := PackedByteArray()
	bytes.resize(COLUMNS * ROWS)
	for index in COLUMNS * ROWS:
		bytes[index] = roundi(remap(_height[index], -1.0, 1.0, 0.0, 255.0))
	return Image.create_from_data(COLUMNS, ROWS, false, Image.FORMAT_R8, bytes)


func make_seen_image() -> Image:
	return Image.create_from_data(COLUMNS, ROWS, false, Image.FORMAT_R8, _seen)


func _index(at: Vector2) -> int:
	return clampi(floori(at.y / CELL), 0, ROWS - 1) * COLUMNS + clampi(floori(at.x / CELL), 0, COLUMNS - 1)


func _make_ground(random: RandomNumberGenerator) -> void:
	var rock := _make_noise(random, 1.0 / 210.0)
	var dunes := _make_noise(random, 1.0 / 260.0)
	var water := _make_noise(random, 1.0 / 170.0)
	var hills := _make_noise(random, 1.0 / 230.0)
	var canyons := _make_canyons(random)
	_ground.resize(COLUMNS * ROWS)
	_height.resize(COLUMNS * ROWS)
	for index in COLUMNS * ROWS:
		@warning_ignore("integer_division")
		var at := (Vector2(index % COLUMNS, index / COLUMNS) + Vector2.ONE * 0.5) * CELL
		# Towns stand on open ground. The effect fades out around them.
		var clearing := minf(at.distance_to(start), minf(at.distance_to(start + Vector2(clampf(at.x - start.x, 0.0, 330.0), 0.0)), at.distance_to(town)))
		var openness := 0.8 * (1.0 - smoothstep(TOWN_CLEARING, TOWN_CLEARING + 90.0, clearing))
		var rock_here := rock.get_noise_2dv(at) - openness
		var water_here := water.get_noise_2dv(at) - openness
		var ground := Ground.FLATS
		var height := 0.0
		if _is_in_canyon(at, canyons) and openness <= 0.0:
			ground = Ground.CANYON
			height = -1.0
		elif rock_here > 0.27:
			ground = Ground.ROCK
			height = clampf(0.25 + (rock_here - 0.27) * 2.6, 0.0, 1.0)
		elif water_here > 0.44:
			ground = Ground.WATER
			height = -0.3
		elif water_here > 0.33:
			ground = Ground.OASIS
		elif hills.get_noise_2dv(at) - openness > 0.27:
			ground = Ground.HILLS
			height = clampf((hills.get_noise_2dv(at) - openness - 0.27) * 3.2, 0.0, 1.0)
		elif dunes.get_noise_2dv(at) - openness > 0.16:
			ground = Ground.DUNES
			height = 0.1
		_ground[index] = ground
		_height[index] = height


## Canyons run north to south, so every trip has to deal with them. Each has a few natural crossings.
func _make_canyons(random: RandomNumberGenerator) -> Array[Dictionary]:
	var canyons: Array[Dictionary] = []
	for middle: float in [610.0, 1090.0]:
		var gaps: Array[float] = []
		for gap in random.randi_range(1, 2):
			gaps.append(random.randf_range(120.0, 880.0))
		canyons.append({
			"x": middle + random.randf_range(-90.0, 90.0),
			"bend": random.randf_range(40.0, 90.0),
			"phase": random.randf_range(0.0, TAU),
			"from": random.randf_range(-200.0, 250.0),
			"to": random.randf_range(750.0, 1200.0),
			"gaps": gaps,
		})
	return canyons


func _is_in_canyon(at: Vector2, canyons: Array[Dictionary]) -> bool:
	for canyon in canyons:
		if at.y < canyon.from or at.y > canyon.to:
			continue
		var middle: float = canyon.x + canyon.bend * sin(at.y / 130.0 + canyon.phase) + 14.0 * sin(at.y / 31.0)
		if absf(at.x - middle) > 21.0:
			continue
		if not (canyon.gaps as Array[float]).any(func(gap: float) -> bool: return absf(at.y - gap) < 45.0):
			return true
	return false


## The old map shows the most common ground of each block. A canyon is too big to miss, so it always shows.
func _make_survey() -> void:
	_survey.resize(COLUMNS * ROWS)
	for top in range(0, ROWS, SURVEY_CELLS):
		for left in range(0, COLUMNS, SURVEY_CELLS):
			var counts := PackedInt32Array([0, 0, 0, 0, 0, 0, 0])
			for cell in SURVEY_CELLS * SURVEY_CELLS:
				@warning_ignore("integer_division")
				counts[_ground[(top + cell / SURVEY_CELLS) * COLUMNS + left + cell % SURVEY_CELLS]] += 1
			counts[Ground.CANYON] *= 3
			var most := 0
			for ground in counts.size():
				if counts[ground] > counts[most]:
					most = ground
			for cell in SURVEY_CELLS * SURVEY_CELLS:
				@warning_ignore("integer_division")
				_survey[(top + cell / SURVEY_CELLS) * COLUMNS + left + cell % SURVEY_CELLS] = most


func _make_sites(random: RandomNumberGenerator, count: int) -> void:
	# Four in ten are fights. The order is fixed, so every map has a fair mix.
	var kinds: Array[NTRegionSite.Kind] = [
		NTRegionSite.Kind.NEST, NTRegionSite.Kind.SURVIVORS, NTRegionSite.Kind.AMBUSH, NTRegionSite.Kind.COAL, NTRegionSite.Kind.LOOKOUT,
		NTRegionSite.Kind.NEST, NTRegionSite.Kind.RUIN, NTRegionSite.Kind.AMBUSH, NTRegionSite.Kind.RAILS, NTRegionSite.Kind.SURVIVORS]
	var tries := 0
	while sites.size() < count and tries < count * 60:
		tries += 1
		var at := Vector2(random.randf_range(180.0, SIZE.x - 60.0), random.randf_range(60.0, SIZE.y - 60.0))
		var ground := get_ground(at)
		if ground == Ground.CANYON or ground == Ground.WATER:
			continue
		if at.distance_to(town) < TOWN_CLEARING or at.distance_to(start) < 430.0:
			continue
		if sites.any(func(other: NTRegionSite) -> bool: return other.at.distance_to(at) < 120.0):
			continue
		var kind := kinds[sites.size() % kinds.size()]
		# An ambush never shows on the old map.
		sites.append(NTRegionSite.new(kind, at, kind != NTRegionSite.Kind.AMBUSH and random.randf() < 0.65))


func _make_noise(random: RandomNumberGenerator, frequency: float) -> FastNoiseLite:
	var noise := FastNoiseLite.new()
	noise.seed = random.randi()
	noise.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	noise.frequency = frequency
	noise.fractal_octaves = 3
	return noise
