extends SceneTree
## Walks a stand-in hero along routes through a town and reports where it gets stuck or stands at the wrong height. Exits with 1 if a route fails.
## Run: godot --headless --fixed-fps 60 --path . -s train_look/tools/test_walking.gd -- town_arrival    (or night_town)
## After moving buildings, change the routes below to match.

## Ground, station platform and train deck, in metres.
const G := -0.26
const P := 4.14
const D := 4.4
## Name, start, then the places to reach with the height the feet should have there. In a town with hills, heights count from the ground at that place.
const ROUTES := {
	"town_arrival": [
		["Street, square and tower door", Vector3(-21, 0, 33.6), [Vector3(-45, G, 33.6), Vector3(-61, G, 33.6), Vector3(-69, G, 33.6)]],
		["Stairs, platform, bridge, deck to the engine, and back down the other stairs", Vector3(-21, 0, 45.8), [
			Vector3(-11.35, G, 51.5), Vector3(-11.35, P, 40), Vector3(-8.6, P, 38.7), Vector3(-8.6, P, 28.5), Vector3(-3.6, D, 28.5), Vector3(3.4, D, 28.5),
			Vector3(1.2, D, 26.6), Vector3(1.2, D, 23.8), Vector3(3.3, D, 21), Vector3(3.3, D, 11), Vector3(1.2, D, 9.6), Vector3(1.2, D, 7.2), Vector3(3.3, D, 4), Vector3(3.3, D, -2),
			Vector3(3.3, D, 4), Vector3(1.2, D, 7.2), Vector3(1.2, D, 9.6), Vector3(3.3, D, 11), Vector3(3.3, D, 21), Vector3(1.2, D, 23.8), Vector3(1.2, D, 26.6),
			Vector3(3.4, D, 28.5), Vector3(-3.6, D, 28.5), Vector3(-8.6, P, 28.5), Vector3(-11.35, P, 27), Vector3(-11.35, G, 16.2)]],
		["Home lane to the gate", Vector3(-21.5, 0, 44), [Vector3(-21.5, G, 94)]],
		["Pilgrims' path to the altar", Vector3(-19.5, 0, 25), [Vector3(-19.5, G, 4), Vector3(-13.6, G, -4)]],
		["Moon gate", Vector3(-19.5, 0, 17), [Vector3(-19.5, G, 10)]],
		["Through the wheel arch", Vector3(-12, 0, -2.5), [Vector3(-21, 0, -1.9), Vector3(-31, 0, -1.2)]],
		["Over the crossing to the works and the windmill", Vector3(-16, 0, -24), [Vector3(0, -0.08, -24), Vector3(14.8, G, -24), Vector3(14.8, G, 38), Vector3(29, G, 50.5)]],
		["Up the stepped shrine", Vector3(-25.6, 0, -14.3), [Vector3(-28.6, 0.89, -16.05)]],
		["Tea pagoda's porch", Vector3(-41.6, 0, 30.5), [Vector3(-41.6, 0.34, 25.9), Vector3(-39.4, 0.34, 25.9)]],
		["Courtyard hall's porch", Vector3(-64, 0, 22), [Vector3(-64, 0.44, 17.4)]],
		["Back way from the square", Vector3(-57, 0, 21.5), [Vector3(-57, G, 5)]],
		["Out to the fields and over the hill behind the houses", Vector3(-68, 0, 46), [Vector3(-69, G, 50), Vector3(-66, G, 62), Vector3(-60, G, 78), Vector3(-50, G, 84)]],
		["Over the hills by the first engine", Vector3(-57, 0, 5), [Vector3(-62, G, -6), Vector3(-73, G, -20), Vector3(-90, G, 2)]],
	],
	"night_town": [
		["Round the rocks and through the wheel arch", Vector3(-10, 0, 2), [Vector3(-14, G, -5.6), Vector3(-17, G, -8.6), Vector3(-24, G, -8.6), Vector3(-28.6, G, -5), Vector3(-28.6, -0.08, -1.4), Vector3(-22.6, -0.08, -1.8)]],
		["Round the front of the engine", Vector3(-10, 0, 2), [Vector3(-8.2, G, -4), Vector3(-8.2, G, -7.5), Vector3(-6, G, -19), Vector3(6, G, -19), Vector3(10.6, G, -6)]],
		["Station tower's door", Vector3(-10, 0, 2), [Vector3(-12.6, G, -1.6)]],
	],
}
const NEAR_M := 0.35
const GIVE_UP_TICKS := 900
var _failed := 0
var _hills: HeightMapShape3D
var _hills_middle: Vector3

func _init() -> void:
	_run()

func _run() -> void:
	# Nodes added before the first frame aren't in the tree yet.
	await process_frame
	var args := OS.get_cmdline_user_args()
	var scene := args[0] if args.size() else "town_arrival"
	var town: Node = load("res://train_look/scenes/%s.tscn" % scene).instantiate()
	root.add_child(town)
	current_scene = town
	var floor: CollisionShape3D = town.get_node("Walking/Floor/Shape")
	_hills = floor.shape as HeightMapShape3D
	_hills_middle = floor.global_position
	var hero := NTWalker.new()
	hero.read_keys = false
	hero.position = town.get_node("HeroStart").position
	town.add_child(hero)
	if scene == "town_arrival": await _train_keeps_heroes_off(town, hero)
	for r in ROUTES[scene]: await _route(hero, r)
	print("%d problems" % _failed)
	quit(1 if _failed else 0)

func _say(ok: bool, text: String) -> void:
	if not ok: _failed += 1
	print("OK    " if ok else "FAIL  ", text)

## Pushes the hero at the line for as long as the train moves.
func _train_keeps_heroes_off(town: Node, hero: NTWalker) -> void:
	town.film = false
	hero.global_position = Vector3(-14, 0, -24)
	hero.go = Vector2(0, -1)
	var nearest := INF
	while town._t < town.stop_time():
		await physics_frame
		nearest = minf(nearest, absf(hero.global_position.x))
	hero.go = Vector2.ZERO
	_say(nearest > 7.6, "Hero kept %.1f m from the middle of the line until the train stopped" % nearest)
	town._t = 100.0
	for i in 5: await physics_frame

## Metres the ground rises above the level of the line at this place.
func _rise(at: Vector3) -> float:
	if _hills == null: return 0.0
	return NTMeadow.height_at(_hills, at.x - _hills_middle.x + (_hills.map_width - 1) * 0.5, at.z - _hills_middle.z + (_hills.map_depth - 1) * 0.5)

func _route(hero: NTWalker, r: Array) -> void:
	hero.global_position = r[1] + Vector3.UP * _rise(r[1])
	hero.velocity = Vector3.ZERO
	for i in 20: await physics_frame
	var ticks := 0
	for to: Vector3 in r[2]:
		var waited := 0
		while Vector2(hero.global_position.x - to.x, hero.global_position.z - to.z).length() > NEAR_M and waited < GIVE_UP_TICKS:
			var way := to - hero.global_position
			hero.go = Vector2(-way.z, -way.x).normalized()
			await physics_frame
			waited += 1
		ticks += waited
		if waited >= GIVE_UP_TICKS or absf(hero.global_position.y - to.y - _rise(to)) > NEAR_M:
			hero.go = Vector2.ZERO
			_say(false, "%s: at %s instead of %s" % [r[0], hero.global_position.snapped(Vector3.ONE * 0.01), to])
			return
	hero.go = Vector2.ZERO
	_say(true, "%s (%.0f s)" % [r[0], ticks / 60.0])
