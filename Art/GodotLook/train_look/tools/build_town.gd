extends "res://train_look/tools/build_scenes.gd"
## Writes scenes/town_arrival.tscn, a planned railway town with the train pulling in. Run after build_models.gd:
## godot --headless -s train_look/tools/build_town.gd
## Running it again overwrites changes made by hand. It also prints every building's footprint, and stops if two overlap or one stands in the train's way.
##
## The plan, seen from the front of the train: the line runs along z and the train travels towards -z.
## Town side (-x): station, main street, market square and the sacred tower. Homes lie towards the gate (+z), the old shrine ground lies ahead of the engine (-z).
## Working side (+x): coal, water, the forge and the pipeworks.
## The line, the station and the gate stand on level ground. The town climbs gently to the square and the tower, and low hills lie around it.

## Middle of the main street. The station, the street and the tower share this line.
const STREET := 33.6
## Everything this far from the middle of the line must stay clear, in metres. The widest carriage reaches 7.17.
const TRAIN_HALF := 7.3
var _prints: Array = []

func build() -> void:
	_waves.frequency = 1.0 / 46.0; _waves.fractal_octaves = 1; _waves.seed = 7
	start("TownArrival")
	top.set_script(load(R + "arrival.gd"))
	environment(func(e: Environment):
		var sky := Sky.new(); sky.sky_material = shader_mat("nt_night_sky.gdshader"); sky.radiance_size = Sky.RADIANCE_SIZE_32
		e.background_mode = Environment.BG_SKY; e.sky = sky
		e.ambient_light_color = Color("97a3c4"); e.ambient_light_energy = 0.95
		e.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
		e.fog_enabled = true; e.fog_mode = Environment.FOG_MODE_DEPTH; e.fog_light_color = Color("2a3a55"); e.fog_depth_begin = 100; e.fog_depth_end = 320; e.fog_density = 0.75; e.fog_sky_affect = 0.0
		e.glow_intensity = 0.8; e.glow_strength = 1.0)
	sun(Color("dfe6f6"), 1.35, Vector3(-0.60, -0.86, -0.44))
	top.get_node("MainLight").directional_shadow_max_distance = 200.0
	# The ground falls away behind the town, past the last tree and past the last carriage's starting place.
	edge_d = 165.0
	var paths := streets()
	train({"emission_energy": 1.9, "glass_glow": 3.0, "contrast": 1.12, "weather": 0.0, "soft_paint": true, "glint": 0.4, "shine": 1.15, "shine_color": Color(1.0, 0.80, 0.52)}, 1.0)
	var track := top.get_node("Track")
	for i in [-9, -8, -7, -6, 8, 9, 10, 11, 12, 13, 14, 15]: inst(R + "train/Godot/SM_Track_Straight.glb", track, Transform3D(Basis(), Vector3(0, 0, i * 16.8)))
	aura()
	smoke("Night")
	headlamp()
	group("Walking")
	var t := group("Town")
	station(t); street(t); square(t); homes(t); gate(t); works(t); shrine_ground(t)
	level_lots()
	green(t)
	lift(t)
	# The far side ends before the ground falls away, the near side behind the works.
	walking(Vector3(-21.0, GY + 0.05, STREET), [[-1, 0, 98], [1, 0, 44], [0, -1, 40], [0, 1, 118]])
	barrier()
	shrine_bed()
	var picture := growth()
	ground({"base": Color("7d7264"), "sett_dark": Color("5c5d66"), "sett_light": Color("7d7c82"), "grass_dark": Color("35492f"), "grass_light": Color("4b633f"), "grass": 1.0, "detail": 0.0,
		"meadow": picture, "meadow_area": Vector4(HILLY.position.x, HILLY.position.y, HILLY.size.x, HILLY.size.y)}.merged(paths), 330.0, true, HILLY)
	meadow(t, picture)
	soften()
	townsfolk()
	hills(t)
	camera({"ink_color": Color(0.035, 0.03, 0.045), "fade_start": 90.0, "fade_end": 260.0})
	check()
	finish("town_arrival.tscn")

## x and z of both ends, half width in metres, paved. The more a street is used, the wider and better paved it is.
const STREETS := [
	[-20.0, 27.0, -20.0, 40.0, 3.6, 1],   # Station forecourt.
	[-20.0, 33.6, -46.0, 33.6, 3.6, 1],   # Main street.
	[-53.0, 30.0, -61.0, 30.0, 8.6, 1],   # Market square.
	[-53.0, 37.2, -61.0, 37.2, 8.6, 1],
	[-61.0, 33.6, -70.0, 33.6, 3.0, 1],   # Tower steps.
	[-21.5, 42.0, -21.5, 94.0, 1.8, 0],   # Home lane, from the forecourt to the gate.
	[-21.5, 66.0, -26.0, 66.0, 3.4, 0],   # Well yard.
	[-19.5, 26.0, -19.5, 4.0, 1.6, 0],    # Pilgrims' path to the shrine ground.
	[-19.5, 4.0, -13.0, -7.0, 1.6, 0],
	[-10.0, -2.6, -46.0, 0.0, 1.8, 0],    # The old line.
	[-57.0, 22.0, -57.0, 2.0, 1.2, 0],    # Back way from the square to the first engine.
	[14.8, -24.0, 14.8, 40.0, 2.4, 0],    # Works road.
	[-16.0, -24.0, 15.0, -24.0, 1.8, 0],  # Crossing in front of the engine.
	[-16.0, -24.0, -13.0, -10.0, 1.4, 0],
	[14.8, 40.0, 31.0, 52.0, 1.2, 0],     # Track to the windmill.
	[-68.5, 44.0, -66.0, 62.0, 1.2, 0],   # Way out to the fields.
]

func streets() -> Dictionary:
	var a := PackedVector4Array(); var b := PackedVector4Array()
	for s in STREETS: a.append(Vector4(s[0], s[1], s[2], s[3])); b.append(Vector4(s[4], s[5], 0, 0))
	a.resize(32); b.resize(32)
	return {"nt_paths": a, "nt_path_info": b, "nt_path_count": STREETS.size()}

## The part of the ground that has hills and grass, in metres. Heights are set one metre apart.
const HILLY := Rect2(-100, -46, 146, 166)
## Low rounded hills: middle x and z, reach and height in metres.
const RISES := [
	[-80, 35, 17, 1.1], [-93, 58, 17, 2.9], [-90, 2, 20, 3.1], [-73, -20, 16, 2.6], [-32, -20, 12, 1.3], [-60, 78, 17, 3.0], [-36, 68, 13, 0.8],
	[-84, 100, 18, 2.6], [36, 57, 11, 1.8], [39, 4, 9, 1.9], [35, -26, 13, 2.0], [34, 82, 13, 2.2], [-52, 2, 9, 0.5], [-76, -40, 16, 2.0]]
const BLEND := 7.0
var _pads: Array = []
var _waves := FastNoiseLite.new()

## The land before buildings: level by the line, then rising gently. Slopes stay walkable everywhere.
func land(x: float, z: float) -> float:
	var far := Vector2(x + 27.0, z - 37.0).length()
	# Far land has fewer mesh corners, so it only gets broad shapes.
	var h := 0.95 + 0.85 * _waves.get_noise_2d(x, z) * (1.0 - smoothstep(80.0, 120.0, far))
	h += 0.35 * _waves.get_noise_2d(x * 2.1 + 90.0, z * 2.1) * (1.0 - smoothstep(60.0, 90.0, far))
	for r in RISES: h += r[3] * exp(-Vector2(x - r[0], z - r[1]).length_squared() / (r[2] * r[2]))
	h += 3.0 * smoothstep(75.0, 170.0, far) * (0.6 + 0.8 * _waves.get_noise_2d(x * 0.25, z * 0.25))
	# The square is level, about 1.5 m above the line.
	h = lerpf(1.5, h, smoothstep(0.0, 10.0, _outside(Rect2(-71, 21, 26, 25), Vector2(x, z))))
	if x < 0.0:
		# The forecourt pushes the slope back, and the main street climbs behind it. Elsewhere the lane runs along a low terrace.
		var hall := smoothstep(8.0, 20.0, z) * (1.0 - smoothstep(48.0, 60.0, z))
		var foot := lerpf(13.5 if z < 30.0 else 11.5, 24.0, hall)
		h *= smoothstep(foot, foot + lerpf(9.0, 21.0, hall), -x)
	else:
		var yard := 1.0 - smoothstep(40.0, 52.0, z)
		var foot := lerpf(12.5, 28.0, yard)
		h *= smoothstep(foot, foot + 10.0, x)
	# The old line and the town wall need level ground too.
	h *= smoothstep(2.6, 10.0, Vector2(x, z).distance_to(Geometry2D.get_closest_point_to_segment(Vector2(x, z), Vector2(0, -3.4), Vector2(-52, 0.6))))
	h *= smoothstep(2.5, 15.0, Vector2(x, z).distance_to(Geometry2D.get_closest_point_to_segment(Vector2(x, z), Vector2(-42, GATE_Z), Vector2(42, GATE_Z))))
	return maxf(h, 0.0)

func _outside(r: Rect2, p: Vector2) -> float:
	return Vector2(maxf(maxf(r.position.x - p.x, p.x - r.end.x), 0.0), maxf(maxf(r.position.y - p.y, p.y - r.end.y), 0.0)).length()

## The land with a level place under every building. The ground eases back to its own height within 7 m of a wall.
func height(x: float, z: float) -> float:
	var own_height := land(x, z)
	var sum := own_height * 0.08; var weight := 0.08
	for p in _pads:
		var d := _outside(p[0], Vector2(x, z))
		if d <= 0.0: return p[1]
		if d < BLEND:
			var w := pow(1.0 - d / BLEND, 2.0) / d
			sum += w * p[1]; weight += w
	return sum / weight

func _rect(b: AABB) -> Rect2: return Rect2(b.position.x, b.position.z, b.size.x, b.size.z)

func level_lots() -> void:
	for f in _prints:
		var r := _rect(f.box)
		if not _soft(f.name) and maxf(r.size.x, r.size.y) > 2.4: _pads.append([r, land(r.get_center().x, r.get_center().y)])
	# Neighbors on a slope move towards each other's height, so the gap between two houses never turns into a cliff.
	var fixed := _pads.map(func(p): return p[1] < 0.05)
	for turn in 60:
		for i in _pads.size():
			for j in range(i + 1, _pads.size()):
				var a: Rect2 = _pads[i][0]; var b: Rect2 = _pads[j][0]
				var gap := Vector2(maxf(maxf(a.position.x - b.end.x, b.position.x - a.end.x), 0.0), maxf(maxf(a.position.y - b.end.y, b.position.y - a.end.y), 0.0)).length()
				var over: float = absf(_pads[i][1] - _pads[j][1]) - 0.25 * gap - 0.1
				if over <= 0.0 or gap > 8.0 or (fixed[i] and fixed[j]): continue
				var way := signf(_pads[j][1] - _pads[i][1])
				if not fixed[i]: _pads[i][1] += way * over * (1.0 if fixed[j] else 0.5)
				if not fixed[j]: _pads[j][1] -= way * over * (1.0 if fixed[i] else 0.5)

## Raises everything that was placed at the height of the line onto the hills.
func lift(p: Node) -> void:
	for f in _prints:
		var at: Vector3 = f.node.position
		var c := _rect(f.box).get_center()
		var y := height(at.x, at.z) if _soft(f.name) else height(c.x, c.y)
		if _soft(f.name) and y > 0.0: y -= 0.06 if f.name.begins_with("Plant_") else 0.12  # Hides the gap on the lower side of a slope.
		f.node.position.y += y; f.box.position.y += y
	for l: OmniLight3D in p.find_children("*", "OmniLight3D", false, false): l.position.y += height(l.position.x, l.position.z)

var _ground_shape: HeightMapShape3D
func floor_shape() -> void:
	_ground_shape = HeightMapShape3D.new()
	_ground_shape.map_width = int(HILLY.size.x) + 1; _ground_shape.map_depth = int(HILLY.size.y) + 1
	var d := PackedFloat32Array(); var top_height := 0.0; var steep := 0.0
	for j in _ground_shape.map_depth:
		for i in _ground_shape.map_width:
			var y := height(HILLY.position.x + i, HILLY.position.y + j)
			if i > 0: steep = maxf(steep, absf(y - d[d.size() - 1]))
			if j > 0: steep = maxf(steep, absf(y - d[d.size() - _ground_shape.map_width]))
			top_height = maxf(top_height, y); d.append(y)
	_ground_shape.map_data = d
	print("Hills: up to %.1f m high, steepest slope %d degrees" % [top_height, rad_to_deg(atan(steep))])
	var path := R + "meshes/Scene_town_arrival_Heights.res"
	ResourceSaver.save(_ground_shape, path); _ground_shape.take_over_path(path)
	var c := HILLY.get_center()
	solid("Floor", _ground_shape, Transform3D(Basis(), Vector3(c.x, GY, c.y)))

## The same sums as nt_noise.gdshaderinc and nt_town_paths.gdshaderinc, so the grass stops where the shader paints bare ground.
func _nh(p: Vector2) -> float:
	var q := Vector3(p.x, p.y, p.x) * 0.1031
	q -= q.floor()
	q += Vector3.ONE * q.dot(Vector3(q.y, q.z, q.x) + Vector3.ONE * 33.33)
	return fposmod((q.x + q.y) * q.z, 1.0)

func _fbm(p: Vector2) -> float:
	var a := 0.5; var s := 0.0
	for k in 4:
		var i := p.floor(); var f := p - i; f = f * f * (Vector2.ONE * 3.0 - 2.0 * f)
		s += a * lerpf(lerpf(_nh(i), _nh(i + Vector2(1, 0)), f.x), lerpf(_nh(i + Vector2(0, 1)), _nh(i + Vector2(1, 1)), f.x), f.y)
		p = Vector2(1.6 * p.x - 1.2 * p.y, 1.2 * p.x + 1.6 * p.y); a *= 0.5
	return s / 0.9375

## Metres from bare ground into grass. Negative is bare.
func grass_distance(p: Vector2) -> float:
	var ragged := (_fbm(p * 0.35) - 0.5) * 3.0 + (_fbm(p * 1.6) - 0.5) * 1.2
	var d := absf(p.x) - 9.0 + ragged
	for s in STREETS:
		var near := Geometry2D.get_closest_point_to_segment(p, Vector2(s[0], s[1]), Vector2(s[2], s[3])).distance_to(p)
		d = minf(d, near - s[4] + ragged * (0.2 if s[5] else 0.7))
	return d

## Where grass grows: red for short grass, green for tall grass. Patches, not an even sprinkle, with more around buildings and none inside them.
func growth() -> ImageTexture:
	var n := FastNoiseLite.new(); n.frequency = 1.0 / 26.0; n.fractal_octaves = 2; n.seed = 5
	var im := Image.create_empty(int(HILLY.size.x) + 1, int(HILLY.size.y) + 1, false, Image.FORMAT_RGB8)
	for j in im.get_height():
		for i in im.get_width():
			var at := HILLY.position + Vector2(i, j)
			var patch := smoothstep(-0.16, 0.26, n.get_noise_2d(at.x, at.y))
			var street := INF; var wall_m := INF
			for s in STREETS: street = minf(street, Geometry2D.get_closest_point_to_segment(at, Vector2(s[0], s[1]), Vector2(s[2], s[3])).distance_to(at) - s[4])
			for p in _pads: wall_m = minf(wall_m, _outside(p[0], at))
			for b in _bushes: patch = maxf(patch, 1.0 - smoothstep(1.2, 4.0, at.distance_to(b)))
			var short := maxf(0.4 + 0.6 * patch, 0.85 * (1.0 - smoothstep(1.0, 3.0, wall_m)))
			var tall := smoothstep(0.55, 1.0, patch) * smoothstep(1.2, 4.5, street) * smoothstep(12.0, 16.0, absf(at.x))
			if wall_m <= 0.0: short = 0.0; tall = 0.0
			# Thins out towards the edge, so no straight line shows where the grass ends.
			var rim := smoothstep(0.8, 1.6, grass_distance(at)) * smoothstep(0.0, 14.0, minf(minf(i, im.get_width() - 1 - i), minf(j, im.get_height() - 1 - j)))
			im.set_pixel(i, j, Color(short * rim, tall * rim, 0))
	return ImageTexture.create_from_image(im)

func meadow(p: Node, picture: Texture2D) -> void:
	var g := NTMeadow.new(); g.name = "Meadow"; g.position.y = GY; g.ground = _ground_shape; g.growth = picture; g.corner = HILLY.position
	g.short_look = shader_mat("nt_grass.gdshader", {"low": Color("33462c"), "high": Color("6d8a52"), "placed": true})
	g.tall_look = shader_mat("nt_grass.gdshader", {"low": Color("2f4229"), "high": Color("879a5a"), "placed": true})
	own(g, p)

## The softer paint, without rust and streaks, on everything in the scene.
func soften() -> void:
	for n in top.find_children("*", "Node3D", true, false):
		if n is NTLook: n.soft_paint = true; n.weather = 0.0

## Somebody lives in every room, and comes out of the door now and then.
func townsfolk() -> void:
	group("Townsfolk").set_script(load(R + "nt_townsfolk.gd"))

func headlamp() -> void:
	var g := group("Headlamp")
	var l := SpotLight3D.new(); l.name = "Beam"; l.position = Vector3(-1.6, 6.2, -11.5); l.rotation_degrees.x = -7.0
	l.spot_range = 60.0; l.spot_angle = 24.0; l.light_energy = 9.0; l.light_color = Color("ffdfa6"); l.spot_attenuation = 0.9
	own(l, g)

## Places a model and remembers the ground it covers. Doors face +z, so yaw 90 faces the line from the town side.
func lot(p: Node, n: String, x: float, z: float, yaw := 0.0, s := 1.0) -> void:
	put(p, n, x, z, yaw, s)
	var node: Node3D = p.get_child(p.get_child_count() - 1)
	var box := AABB(); var first := true
	for m: MeshInstance3D in node.find_children("*", "MeshInstance3D", true, false):
		var xf := Transform3D(); var q: Node = m
		while q != p: xf = q.transform * xf; q = q.get_parent()
		var b: AABB = xf * m.mesh.get_aabb()
		box = b if first else box.merge(b); first = false
	_prints.append({"name": n, "box": box, "node": node})

func station(p: Node) -> void:
	# The platform is as high as the deck, and its edge stops 35 cm from the carriages.
	lot(p, "Rail_StationHall", -11.05, STREET, 90)
	lamp(p, -11.0, 6.4, STREET - 4.5, 9, 1.8); lamp(p, -11.0, 6.4, STREET + 4.5, 9, 1.8); lamp(p, -17.5, 3.0, STREET, 9, 1.0)
	for z in [27.4, 39.8]: lot(p, "Town_StreetLamp", -23.4, z, 90, 0.9); lamp(p, -22.4, 3.6, z, 10, 2.2)

	# Stairs up to both ends of the platform, between its columns. The bridge folds down onto the deck where its fence is open, at the front ladder of the third car. The camp stands in the way at the rear one.
	lot(p, "Rail_PlatformStairs", -11.35, STREET + 8.12); lot(p, "Rail_PlatformStairs", -11.35, STREET - 8.12, 180)
	for z in [STREET + 15.4, STREET - 15.4]: lamp(p, -13.2, 1.6, z, 6, 1.0)
	var g := Node3D.new(); g.name = "Bridges"; own(g, p)
	inst(R + "models/Rail_BoardingBridge.tscn", g, Transform3D(Basis(Vector3.UP, PI / 2.0) * Basis(Vector3.RIGHT, -deg_to_rad(88.0)), Vector3(-7.68, 4.30, STREET - 5.1)))

## Keeps heroes off the line while the train moves, and away from the places where its ramps land. arrival.gd switches it off when the ramps are down.
func barrier() -> void:
	var b := solid("LineBarrier", block(Vector3(0.2, 14.0, 330.0)), Transform3D(Basis(), Vector3(0, 0, 40.0)))
	b.get_child(0).position.x = -7.45
	var c := CollisionShape3D.new(); c.name = "Shape2"; c.shape = b.get_child(0).shape; c.position.x = 7.45; own(c, b)
	for z in [16.8, 33.6, 50.4, 67.2]:
		for s in [-1, 1]:
			if z == 33.6 and s < 0: continue  # The platform is here, and this ramp stays up.
			var r := CollisionShape3D.new(); r.name = "Ramp%d" % b.get_child_count(); r.shape = block(Vector3(2.2, 4.0, 3.4)); r.position = Vector3(s * 8.5, 1.5, z - 40.0); own(r, b)

func street(p: Node) -> void:
	lot(p, "Town_RailTorii", -25.4, STREET, 90)
	# Narrow fronts on the street, long sides running back.
	lot(p, "House_CornerInn", -31.6, 23.6, 0); lamp(p, -31.0, 2.4, 29.6, 8, 1.6)
	lot(p, "House_TeaPagoda", -41.6, 22.6, 0); lamp(p, -41.6, 2.4, 29.4, 8, 1.6)
	lot(p, "House_CarriageTenement", -32.4, 43.0, 180); lamp(p, -32.4, 2.6, 37.6, 8, 1.4)
	lot(p, "House_TallGable", -42.6, 43.4, 180); lamp(p, -42.6, 2.4, 37.8, 8, 1.4)

func square(p: Node) -> void:
	lot(p, "House_DomedBazaar", -52.0, 14.8, 0); lamp(p, -52.0, 2.4, 21.6, 9, 1.8)
	lot(p, "House_CourtyardHall", -64.0, 14.6, 0); lamp(p, -64.0, 2.6, 21.4, 9, 1.8)
	lot(p, "House_WindCatcher", -52.4, 51.2, 180); lamp(p, -52.4, 2.4, 46.4, 8, 1.4)
	lot(p, "House_TallGable", -61.4, 52.0, 180); lamp(p, -61.4, 2.4, 46.4, 8, 1.4)
	lot(p, "House_StationTower", -76.2, STREET, 90, 1.15); lamp(p, -67.6, 3.0, STREET, 11, 2.0); lamp(p, -76.2, 21.5, STREET, 16, 2.0, "ff7a2a")
	# The middle stays open. The fountain and stalls stand beside the walking line.
	lot(p, "Town_Fountain", -51.6, 25.2); lamp(p, -51.6, 2.6, 25.2, 6, 0.5, "38c8ff")
	lot(p, "Town_StallFruit", -50.6, 42.0, 180); lamp(p, -50.6, 2.0, 40.4, 6, 1.4)
	lot(p, "Town_StallWares", -56.4, 42.4, 180); lamp(p, -56.4, 2.0, 40.8, 6, 1.4)
	lot(p, "Town_StallFruit", -62.2, 42.0, 180); lamp(p, -62.2, 2.0, 40.4, 6, 1.4)
	for z in [30.2, 37.0]:
		lot(p, "Town_StoneLantern", -65.2, z, 90); lamp(p, -65.2, 2.0, z, 5, 1.0)
	lot(p, "Shrine_SacredWheel", -69.4, 24.6, 45); lamp(p, -68.0, 2.0, 25.6, 6, 0.9)

func homes(p: Node) -> void:
	# All on the far side of the lane, so the strip beside the last two cars stays open for boarding.
	lot(p, "House_TallGable", -31.6, 56.6, 90); lamp(p, -26.0, 2.4, 56.6, 8, 1.4)
	lot(p, "House_WindCatcher", -33.6, 66.0, 90); lamp(p, -28.4, 2.4, 66.0, 7, 1.2)
	lot(p, "House_CornerInn", -32.0, 76.4, 90); lamp(p, -26.4, 2.4, 76.4, 8, 1.4)
	lot(p, "Town_Well", -25.0, 66.0, 90)
	lot(p, "Town_StreetLamp", -18.6, 50.4, 90, 0.9); lamp(p, -17.8, 3.6, 50.4, 10, 2.2)
	lot(p, "Town_StreetLamp", -18.6, 71.0, 90, 0.9); lamp(p, -17.8, 3.6, 71.0, 10, 2.2)
	lot(p, "Tree_Oak", -16.8, 64.4, 30, 0.8)
	lot(p, "Tree_Blossom", -41.4, 57.0, 0, 0.9)
	lot(p, "Tree_Blossom", -41.0, 74.0, 90, 0.9)
	# Traveling traders camp just inside the gate.
	lot(p, "House_Yurt", -29.6, 87.6, 90); lamp(p, -25.0, 2.0, 87.6, 7, 1.4)
	lot(p, "House_Yurt", -39.6, 88.2, 60)
	lot(p, "Town_Brazier", -25.0, 94.0); lamp(p, -25.0, 2.2, 94.0, 8, 1.8, "ff8a3a")

const GATE_Z := 100.0
func gate(p: Node) -> void:
	# Larger than the model, because the new engine chimney is taller than the arch was made for.
	lot(p, "Rail_TownGate", 0, GATE_Z, 180, 1.35)
	for s in [-1, 1]: lamp(p, s * 14.6, 4.2, GATE_Z - 5.4, 11, 2.2)
	for i in 3:
		lot(p, "Town_WallSegment", -21.3 - i * 6.1, GATE_Z, 180); lot(p, "Town_WallSegment", 21.3 + i * 6.1, GATE_Z, 180)
	lot(p, "House_WatchTower", -39.4, GATE_Z - 0.6, 180); lamp(p, -39.4, 12.0, GATE_Z - 5.0, 8, 1.2)

func works(p: Node) -> void:
	# The chute lines up with the fuel hole when the engine stops, and ends above the deck's edge.
	lot(p, "Rail_CoalHopper", 10.4, 0.3, -90); lamp(p, 6.2, 4.6, 0.3, 7, 1.8, "ff7a2a")
	# Water beside the deck boiler, near the end of the platform.
	lot(p, "Rail_WaterTower", 11.4, 16.8, -90)
	lot(p, "House_Workshop", 23.6, 3.4, -90); lamp(p, 17.0, 2.2, 3.4, 10, 1.8)
	lot(p, "House_Pipeworks", 23.6, 16.4, -90); lamp(p, 17.8, 2.4, 16.4, 8, 1.4)
	lot(p, "House_BoilerHearth", 24.4, 30.4, -90); lamp(p, 17.0, 2.4, 30.4, 8, 1.6)
	for a in [[22.4, -7.6, 1.2, 20], [28.2, -8.6, 1.5, 80], [23.0, -12.4, 1.3, 140]]: lot(p, "Rock_CoalSeam", a[0], a[1], a[3], a[2])
	lot(p, "Town_StreetLamp", 11.4, 8.4, -90, 0.9); lamp(p, 10.6, 3.6, 8.4, 10, 2.2)
	lot(p, "Town_StreetLamp", 11.4, 36.0, -90, 0.9); lamp(p, 10.6, 3.6, 36.0, 10, 2.2)
	lot(p, "Town_Windmill", 35.0, 55.0, -140); lamp(p, 32.6, 2.0, 51.4, 7, 1.2)

func shrine_ground(p: Node) -> void:
	# The places from the concept art, kept where the front of the train ends up.
	lot(p, "Ruin_WheelArch", -25.4, -1.6, 86); lamp(p, -23.4, 2.0, -1.6, 9, 2.2, "38c8ff")
	lot(p, "Ruin_FlameAltar", -13.0, -10.6, 100, 0.85); lamp(p, -10.8, 1.4, -11.0, 7, 2.4, "ff7a2a")
	lot(p, "Ruin_SunkenEngine", -49.0, 0.6, 80)
	lot(p, "House_CliffShrine", -31.0, -17.4, 60); lamp(p, -26.0, 2.0, -14.4, 7, 1.4)
	lot(p, "Town_MoonGate", -19.5, 13.4, 0)
	var tr := Node3D.new(); tr.name = "ShrineLine"; tr.set_script(load(R + "nt_look.gd")); own(tr, p)
	var half := single_track()
	for i in 7:
		var m := MeshInstance3D.new(); m.mesh = half; m.name = "Line%d" % i
		m.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(90 - 4)), Vector3(-10.6 - i * 5.6, 0, -2.6 + i * 0.39)); own(m, tr)
	# Boards between and beside the rails, so carts can cross while the train stands in the station.
	planks(p, Vector2(-9.0, -24.0), Vector2(9.0, -24.0), 3.2)
	for a in [[-18.6, -31.0, 40, 0.9], [-33.0, 6.0, 90, 0.9], [-43.0, -10.0, 10, 0.95]]:
		lot(p, "Tree_SpikeWillow", a[0], a[1], a[2], a[3]); lamp(p, a[0] + 2.0, 3.2, a[1] - 1.4, 7, 0.9, "ff8a3a")
	for a in [[-39.0, -21.0, 20], [-27.0, 7.4, 80], [-43.4, 9.6, 200]]: lot(p, "Tree_TicketBirch", a[0], a[1], a[2], 0.9)

func green(p: Node) -> void:
	# Tall trees behind the tower set it off from the sky.
	for a in [[-85.0, 27.0], [-86.4, 33.6], [-85.0, 40.2]]: lot(p, "Tree_Cypress", a[0], a[1], a[0] * 9.0, 1.4)
	for a in [[18.0, -20.0, 200, 0.85], [27.0, 41.0, 60, 0.85], [20.6, 62.0, 10, 0.95], [20.0, 84.0, 90, 0.9]]:
		lot(p, "Tree_SpikeWillow", a[0], a[1], a[2], a[3]); lamp(p, a[0] - 1.6, 3.4, a[1] - 1.4, 7, 0.9, "ff8a3a")
	wall(p, [Vector2(19.6, -14.6), Vector2(20.6, -19.0), Vector2(20.0, -25.0)])
	wall(p, [Vector2(-70.4, 53.0), Vector2(-74.6, 48.6), Vector2(-80.0, 46.8)])
	var r := RandomNumberGenerator.new(); r.seed = 41
	var trees := ["Tree_Oak", "Tree_SpikeWillow", "Tree_TicketBirch", "Tree_Oak"]
	# Trees only ring the outside, in small groups, so they never block a street.
	for i in 200:
		var middle := Vector2(r.randf_range(-96, 44), r.randf_range(-38, 116))
		if not (middle.x < -80 or middle.x > 34 or middle.y > 106 or middle.y < -30): continue
		for k in r.randi_range(1, 3):
			var at := middle + Vector2(r.randfn(0, 4.5), r.randfn(0, 4.5))
			if _treed < 38 and absf(at.x) > 16.0 and at.x < 43.0 and _free(at, 4.4):
				lot(p, trees[r.randi() % trees.size()], at.x, at.y, r.randf() * 360.0, r.randf_range(0.8, 1.2)); _treed += 1
	# Low bushes against the sides and backs of the houses. Doors stay clear.
	for f in _prints.duplicate():
		if not f.name.begins_with("House_"): continue
		var b := _rect(f.box); var front: Vector3 = f.node.basis.z.normalized()
		for k in 5:
			var out: Vector2 = [Vector2(1, 0), Vector2(-1, 0), Vector2(0, 1), Vector2(0, -1)][r.randi() % 4]
			if out.dot(Vector2(front.x, front.z)) > 0.5: continue
			var s := r.randf_range(0.45, 0.75); var along := r.randf_range(-0.42, 0.42)
			var at := b.get_center() + out * (b.size * 0.5 + Vector2.ONE * (2.0 * s + 0.4)) + Vector2(absf(out.y), absf(out.x)) * b.size * along
			bush(p, "Plant_JungleUndergrowth", at, s, r)
	# Everywhere else, patches of one plant with the biggest in the middle and open grass between, not evenly like polka dots.
	for i in 400:
		if _bushes.size() > 330: break
		var middle := Vector2(r.randf_range(-97, 43), r.randf_range(-39, 117))
		if _bushes.any(func(q): return q.distance_to(middle) < 6.0): continue
		var main: String = "Plant_JungleUndergrowth" if _bushes.size() % 9 else ["Plant_Bush", "Plant_EmberBush"][r.randi() % 2]
		for k in r.randi_range(3, 8):
			var away := Vector2(r.randfn(0, 1.9), r.randfn(0, 1.9))
			bush(p, main, middle + away, clampf(1.25 - away.length() * 0.17, 0.5, 1.25) * r.randf_range(0.85, 1.1), r)
var _bushes: Array[Vector2] = []
var _treed := 0

func bush(p: Node, n: String, at: Vector2, s: float, r: RandomNumberGenerator) -> void:
	if absf(at.x) < 12.3 or not HILLY.grow(-2.0).has_point(at) or not _free(at, 2.0 * s): return
	for q in _bushes:
		if q.distance_to(at) < 0.9: return
	lot(p, n, at.x, at.y, r.randf() * 360.0, s); _bushes.append(at)
	# Bright jungle leaves, toned down to the green of the grass.
	if n == "Plant_JungleUndergrowth": _prints[-1].node.tint = Color(0.66, 0.70, 0.64)

func _free(at: Vector2, room: float) -> bool:
	for s in STREETS:
		var near := Geometry2D.get_closest_point_to_segment(at, Vector2(s[0], s[1]), Vector2(s[2], s[3]))
		if near.distance_to(at) < s[4] + room + 0.3: return false
	for f in _prints:
		var b: AABB = f.box
		if Rect2(b.position.x, b.position.z, b.size.x, b.size.z).grow(room * (0.3 if _soft(f.name) else 1.0)).has_point(at): return false
	return true

## Plants and rocks may grow into each other, but never into a building.
func _soft(n: String) -> bool:
	return n.begins_with("Plant_") or n.begins_with("Rock_") or n.begins_with("Tree_")

var _shapes := {}
## For each 25 cm of height: the nearest and the furthest point of a model from the middle of the line.
func shape_of(node: Node3D) -> Dictionary:
	if _shapes.has(node): return _shapes[node]
	var o := {}
	for m: MeshInstance3D in node.find_children("*", "MeshInstance3D", true, false):
		if "Aura" in m.name or "Ramp" in m.name: continue  # Ramps are up while the train moves.
		var xf := Transform3D(); var q: Node = m
		while q != top: xf = q.transform * xf; q = q.get_parent()
		var f := m.mesh.get_faces()
		for k in range(0, f.size(), 3):
			var a := xf * f[k]; var b := xf * f[k + 1]; var c := xf * f[k + 2]
			var n := clampi(int(maxf(a.distance_to(b), a.distance_to(c)) / 0.2), 1, 40)
			for i in n + 1:
				for j in n + 1 - i:
					var p := a + (b - a) * (float(i) / n) + (c - a) * (float(j) / n)
					if p.y < 0.05: continue
					var y := int(p.y / 0.25); var x := absf(p.x)
					o[y] = Vector2(minf(o[y].x, x), maxf(o[y].y, x)) if o.has(y) else Vector2(x, x)
	_shapes[node] = o
	return o

## Fails loudly if two footprints overlap, or if anything reaches into the space the train sweeps through.
func check() -> void:
	var bad := 0; var out := []
	var hull := shape_of(top.get_node("Train"))
	for i in _prints.size():
		var b: AABB = _prints[i].box
		out.append([_prints[i].name, snappedf(b.position.x, .01), snappedf(b.position.z, .01), snappedf(b.end.x, .01), snappedf(b.end.z, .01), snappedf(b.end.y, .01)])
		for q in [b.position, b.end, Vector3(b.position.x, 0, b.end.z)]:
			if EDGE_N.dot(Vector2(q.x, q.z)) > edge_d: bad += 1; print("PAST THE EDGE OF THE GROUND ", _prints[i].name); break
		for j in range(i + 1, _prints.size()):
			var c: AABB = _prints[j].box
			if _prints[i].name == "Rail_StationHall" and _prints[j].name == "Rail_PlatformStairs": continue  # They belong together.
			var ox := minf(b.end.x, c.end.x) - maxf(b.position.x, c.position.x); var oz := minf(b.end.z, c.end.z) - maxf(b.position.z, c.position.z)
			if ox > 0.15 and oz > 0.15 and not (_soft(_prints[i].name) and _soft(_prints[j].name)): bad += 1; print("OVERLAP ", _prints[i].name, " / ", _prints[j].name, " %.1f x %.1f m" % [ox, oz], " at ", b.get_center().snapped(Vector3.ONE))
		if b.position.x < TRAIN_HALF and b.end.x > -TRAIN_HALF:
			# Compare the two shapes height by height, because the train is narrow at the top and the gate is an arch.
			var gap := INF; var where := 0.0
			for y in shape_of(_prints[i].node):
				if not hull.has(y): continue
				var g: float = shape_of(_prints[i].node)[y].x - hull[y].y
				if g < gap: gap = g; where = y * 0.25
			print("Beside the train: %s, smallest gap %.2f m, at a height of %.1f m" % [_prints[i].name, gap, where])
			if gap < 0.25: bad += 1; print("IN THE WAY ", _prints[i].name)
	FileAccess.open("user://town_plan.json", FileAccess.WRITE).store_string(JSON.stringify({"lots": out, "streets": STREETS}))
	print("Checked %d lots, %d problems. Plan saved in %s" % [_prints.size(), bad, ProjectSettings.globalize_path("user://town_plan.json")])
