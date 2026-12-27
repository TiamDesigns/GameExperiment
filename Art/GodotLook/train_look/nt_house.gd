class_name NTHouse
extends Node3D
## Makes the building it belongs to one that people can use: its doors open for anyone who comes near, a lamp lights the room, and the upper part goes out of sight while a hero is inside.
## It reads what the model says about itself: empty nodes Room1, Room2 ... and door meshes Door1, Door2 ... (see Art/Environment/README.md). build_models.gd adds it to every model that has rooms.

## Everyone who opens doors: the heroes, and the people who live in the town.
const VISITORS: Array[StringName] = [&"heroes", &"townsfolk"]
const LIGHTS := {
	"warm": {"color": Color("ffd09a"), "energy": 1.5},
	"hearth": {"color": Color("ffbe85"), "energy": 1.6},
	"forge": {"color": Color("ffb274"), "energy": 1.6},
}
## Lower opens doors later, in metres from the doorway.
@export_range(0.5, 5.0) var door_reach_metres := 1.9
## Higher opens doors faster.
@export_range(0.5, 10.0) var doors_per_second := 2.6
## Higher makes rooms brighter.
@export_range(0.0, 3.0) var lamp_strength := 1.0

## One entry for each room: node, size, inside, sill, outside, cut, lamp, open (0 to 1).
var rooms: Array[Dictionary] = []
var _doors: Array[Dictionary] = []
var _uppers: Array[MeshInstance3D] = []
var _wait := 0.0
var _hero_inside := false

func _ready() -> void:
	add_to_group("houses")
	var model := get_parent()
	for n: Node3D in model.find_children("Room*", "Node3D", true, false):
		if not n.has_meta("extras"): continue
		var room: Dictionary = n.get_meta("extras").duplicate()
		room.node = n
		room.space = n.get_parent()
		room.open = 0.0
		room.wanted = false
		room.lamp = _lamp(n, room)
		rooms.append(room)
	for d: Node3D in model.find_children("Door*", "Node3D", true, false):
		if d.has_meta("extras"): _doors.append({"node": d, "shut": d.rotation.y, "swing": deg_to_rad(float(d.get_meta("extras").swing)), "room": _nearest_room(d)})
	# The station's roof is a part of its own, because heroes also walk under it outside the room.
	for part in ["*_Upper", "*_Roof"]:
		for u: MeshInstance3D in model.find_children(part, "MeshInstance3D", true, false): _uppers.append(u)
	# Houses take turns, so they never all look around in the same frame.
	_wait = randf() * 0.1

## A place in the world from a room's notes: "inside", "sill" (just within the door) or "outside".
func place(room: int, what: String) -> Vector3:
	var p: Array = rooms[room][what]
	return (rooms[room].space as Node3D).global_transform * Vector3(p[0], p[1], p[2])

## Which room this place in the world is in, or -1.
func room_at(at: Vector3) -> int:
	for i in rooms.size():
		var p: Vector3 = (rooms[i].node as Node3D).global_transform.affine_inverse() * at
		if absf(p.x) < rooms[i].size[0] * 0.5 + 0.1 and absf(p.z) < rooms[i].size[1] * 0.5 + 0.1 and p.y > -0.6 and p.y < 3.0: return i
	return -1

func is_open(room: int) -> bool:
	return rooms[room].open > 0.9

func _lamp(at: Node3D, room: Dictionary) -> OmniLight3D:
	var look: Dictionary = LIGHTS.get(room.light, LIGHTS.warm)
	var l := OmniLight3D.new()
	l.light_color = look.color
	l.set_meta("energy", look.energy)
	l.omni_range = maxf(room.size[0], room.size[1]) * 0.75 + 0.8
	l.position.y = 1.9
	l.visible = false
	at.add_child(l)
	return l

func _nearest_room(d: Node3D) -> int:
	var best := 0
	for i in rooms.size():
		if d.global_position.distance_to(place(i, "sill")) < d.global_position.distance_to(place(best, "sill")): best = i
	return best

func _process(delta: float) -> void:
	_wait -= delta
	if _wait <= 0.0:
		_wait = 0.1
		_look_around()
	for r in rooms:
		var before: float = r.open
		r.open = move_toward(before, 1.0 if r.wanted else 0.0, delta * doors_per_second)
		if r.open == before: continue
		# The lamp only burns while the room can be seen, because a town has many rooms.
		var lamp: OmniLight3D = r.lamp
		lamp.visible = r.open > 0.0
		lamp.light_energy = lamp.get_meta("energy") * lamp_strength * r.open
		for d in _doors:
			if rooms[d.room] == r: d.node.rotation.y = d.shut + d.swing * smoothstep(0.0, 1.0, r.open)

func _look_around() -> void:
	var hero_inside := false
	for r in rooms: r.wanted = false
	for group in VISITORS:
		for v: Node3D in get_tree().get_nodes_in_group(group):
			if v.global_position.distance_squared_to(global_position) > 400.0: continue
			var inside := room_at(v.global_position)
			if group == &"heroes" and inside >= 0:
				hero_inside = true
				rooms[inside].wanted = true
			for i in rooms.size():
				if v.global_position.distance_to(place(i, "sill")) < door_reach_metres: rooms[i].wanted = true
	if hero_inside != _hero_inside:
		_hero_inside = hero_inside
		for u in _uppers: u.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY if hero_inside else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
