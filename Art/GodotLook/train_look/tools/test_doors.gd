extends SceneTree
## Checks that every building with rooms can be lived in. Exits with 1 if anything fails.
## For each room: a townsperson walks out of the door and back in, a hero walks in and out, the upper part hides only while the hero is inside, and the walls hold.
## Run: godot --headless --fixed-fps 60 --path . -s train_look/tools/test_doors.gd
## With "-- town_arrival" it also lets a town run for two minutes and counts who came out of which house.

const MODELS := "res://train_look/models/"
const APART_M := 40.0
const GIVE_UP_TICKS := 1500
const TOWN_SECONDS := 120
var _failed := 0

func _init() -> void:
	_run()

func _say(ok: bool, text: String) -> void:
	if not ok: _failed += 1
	print("OK    " if ok else "FAIL  ", text)

func _run() -> void:
	# Nodes added before the first frame aren't in the tree yet.
	await process_frame
	var args := OS.get_cmdline_user_args()
	if args.size(): await _town(args[0])
	else: await _houses()
	print("%d problems" % _failed)
	quit(1 if _failed else 0)

func _houses() -> void:
	var world := Node3D.new()
	root.add_child(world)
	current_scene = world
	var floor := StaticBody3D.new()
	var plane := CollisionShape3D.new()
	plane.shape = WorldBoundaryShape3D.new()
	floor.add_child(plane)
	world.add_child(floor)
	var hero := NTWalker.new()
	hero.read_keys = false
	hero.position = Vector3(0, 0, 100)
	world.add_child(hero)
	var count := 0
	for file in ResourceLoader.list_directory(MODELS):
		var house: Node3D = (load(MODELS + file) as PackedScene).instantiate()
		if not house.has_node("House"):
			house.free()
			continue
		house.position.x = count * APART_M
		count += 1
		world.add_child(house)
		var home: NTHouse = house.get_node("House")
		for room in home.rooms.size():
			await _room(file.get_basename() + (", room %d" % (room + 1) if home.rooms.size() > 1 else ""), home, room, hero, world)
	print("%d buildings" % count)

func _room(title: String, home: NTHouse, room: int, hero: NTWalker, world: Node3D) -> void:
	var person := NTTownsperson.new()
	person.house = home
	person.room = room
	person.rest_seconds = Vector2(1000, 1000)
	person.seed_number = room
	world.add_child(person)
	for i in 30: await physics_frame
	var stands := absf(person.global_position.y - home.place(room, "inside").y)
	person.go_out()
	var out := await _until(person, &"outside", home.place(room, "outside"))
	person.go_home()
	var back := await _until(person, &"inside", home.place(room, "inside"))
	_say(stands < 0.2 and out and back, "%s: somebody walks out and back in%s" % [title, "" if out and back else " (stands %.2f, out %s, back %s, %s at %s)" % [stands, out, back, person.state, person.global_position - home.global_position]])
	person.queue_free()

	hero.global_position = home.place(room, "outside") + Vector3.UP * 0.2
	hero.velocity = Vector3.ZERO
	for i in 20: await physics_frame
	var shown := _upper_shown(home)
	var entered := await _walk(hero, home.place(room, "sill")) and await _walk(hero, home.place(room, "inside"))
	for i in 10: await physics_frame
	var cut := not _upper_shown(home)
	# Pushes against the three walls without the door.
	var held := true
	var in_door := home.place(room, "sill") - home.place(room, "outside")
	in_door = Vector3(in_door.x, 0, in_door.z).normalized()
	for way in [in_door, in_door.cross(Vector3.UP), -in_door.cross(Vector3.UP)]:
		await _walk(hero, home.place(room, "inside"))
		hero.go = _keys(way)
		for i in 150: await physics_frame
		hero.go = Vector2.ZERO
		held = held and home.room_at(hero.global_position) == room
		await _walk(hero, home.place(room, "inside"))
	var left := await _walk(hero, home.place(room, "sill")) and await _walk(hero, home.place(room, "outside"))
	for i in 20: await physics_frame
	_say(entered and left and shown and cut and held and _upper_shown(home), "%s: a hero goes in and out%s" % [title, "" if entered and left and cut and held else " (in %s, out %s, view opens %s, walls hold %s, at %s)" % [entered, left, cut, held, hero.global_position - home.global_position]])

func _upper_shown(home: NTHouse) -> bool:
	return home._uppers.all(func(u): return u.cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY)

func _keys(way: Vector3) -> Vector2:
	return Vector2(-way.z, -way.x).normalized()

func _until(person: NTTownsperson, state: StringName, at: Vector3) -> bool:
	for i in GIVE_UP_TICKS:
		if person.state == state: return Vector2(person.global_position.x - at.x, person.global_position.z - at.z).length() < 0.4 and absf(person.global_position.y - at.y) < 0.35
		await physics_frame
	return false

func _walk(hero: NTWalker, to: Vector3) -> bool:
	for i in 400:
		var way := to - hero.global_position
		if Vector2(way.x, way.z).length() < 0.2:
			hero.go = Vector2.ZERO
			return absf(way.y) < 0.35
		hero.go = _keys(way) * minf(1.0, Vector2(way.x, way.z).length() * 1.5)
		await physics_frame
	hero.go = Vector2.ZERO
	return false

## Lets everybody in a town live their lives for a while.
func _town(scene: String) -> void:
	var town: Node = load("res://train_look/scenes/%s.tscn" % scene).instantiate()
	root.add_child(town)
	current_scene = town
	for i in 10: await physics_frame
	var people := get_nodes_in_group("townsfolk")
	_say(people.size() > 0, "%d people live in %d houses" % [people.size(), get_nodes_in_group("houses").size()])
	var been := {}
	var trips := [0]
	for p: NTTownsperson in people:
		p.arrived.connect(func(what: StringName):
			if what == &"leaving": been[p] = true
			if what == &"returning": trips[0] += 1)
	for i in TOWN_SECONDS * 60: await physics_frame
	for p: NTTownsperson in people:
		var home := p.house.get_parent()
		if not been.has(p): _say(false, "%s at %s: nobody came out, %s at %s" % [home.name, home.global_position.snapped(Vector3.ONE * 0.1), p.state, p.global_position.snapped(Vector3.ONE * 0.1)])
		elif p.global_position.y < -2.0: _say(false, "%s: fell through the ground" % home.name)
	_say(been.size() == people.size(), "%d of %d came out within %d s, and went home %d times" % [been.size(), people.size(), TOWN_SECONDS, trips[0]])
