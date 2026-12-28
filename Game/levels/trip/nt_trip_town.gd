class_name NTTripTown
extends Node3D
## TiamDesigns's arrival town as the end of a trip. The game's own train, track and camera take the place of the ones in that scene.
##
## Its middle is where the engine stands. The line runs along +X, and the town lies on the left side of the train.

const TOWN: PackedScene = preload("res://train_look/scenes/town_arrival.tscn")
const GROUND: Shader = preload("res://levels/trip/trip_town_ground.gdshader")
const REPLACED: Array[String] = ["Train", "Track", "SpiritAura", "Effects", "Headlamp", "HeroStart", "ArtCamera", "Townsfolk"]
## The part of the town's ground that is used, in the game's directions. The region's land takes over outside it.
const AREA := Rect2(-120.0, -100.0, 165.0, 145.0)
## The tip of the engine stops here, in meters after the middle of the engine.
const STOP := 16.6
## The car beside the platform. Its ramp on the town's side stays up.
const PLATFORM_CAR := 2
const BRIDGE_UP := deg_to_rad(88.0)
const BRIDGE_DOWN := deg_to_rad(4.0)
## The town is only drawn this close to the camera.
const SEEN_FROM := 420.0

var environment: Environment
var sun: DirectionalLight3D
var sky: ShaderMaterial
var short_grass: Material
var tall_grass: Material

var _heights: HeightMapShape3D
var _corner := Vector2.ZERO
var _town: Node3D
var _bridges: Array[Node] = []
var _seen: Array[Node3D] = []
var _ground_paint: ShaderMaterial
var _in_the_way: Array[MeshInstance3D] = []
## The upper parts of houses, each with its house. The house hides its own while the hero is inside.
var _uppers: Dictionary[MeshInstance3D, NTHouse] = {}


func _init() -> void:
	name = "Town"
	_town = TOWN.instantiate()
	# Its script drives the other train in.
	_town.set_script(null)
	for part in REPLACED:
		_town.get_node(part).free()
	for wall in _town.get_node("Walking").get_children():
		if wall.name.begins_with("Border") or wall.name == "LineBarrier":
			wall.free()
	var look := _town.get_node("Look") as WorldEnvironment
	look.environment = look.environment.duplicate(true)
	environment = look.environment
	sky = environment.sky.sky_material as ShaderMaterial
	sun = _town.get_node("MainLight") as DirectionalLight3D
	var meadow := _town.find_children("*", "NTMeadow", true, false)[0] as NTMeadow
	_heights = meadow.ground
	_corner = meadow.corner
	short_grass = meadow.short_look
	tall_grass = meadow.tall_look
	_clip_ground(_town.get_node("Ground") as MeshInstance3D)
	_bridges = _town.get_node("Town/Bridges").get_children()
	for part: String in ["Town", "Ground"]:
		_seen.append(_town.get_node(part) as Node3D)
	for part: String in ["Rail_TownGate", "Rail_WaterTower", "Rail_CoalHopper"]:
		for mesh: MeshInstance3D in _town.get_node("Town/" + part).find_children("*", "MeshInstance3D", true, false):
			_in_the_way.append(mesh)
	for house: NTHouse in _town.find_children("*", "NTHouse", true, false):
		for pattern: String in ["*_Upper", "*_Roof"]:
			for mesh: MeshInstance3D in house.get_parent().find_children(pattern, "MeshInstance3D", true, false):
				_uppers[mesh] = house
	# The scene was made for a train that faces -Z.
	_town.basis = NTModel.GLB_TO_GAME
	add_child(_town)
	set_bridges_open(0.0)
	_town.ready.connect(add_people.bind(_town, 7))


## Hides the town while nobody can see it.
func show_from(eye: Vector3) -> void:
	var is_near := eye.distance_to(global_position) < SEEN_FROM
	for part in _seen:
		part.visible = is_near
	# Doors and people rest while nobody can see them.
	_town.process_mode = Node.PROCESS_MODE_INHERIT if is_near else Node.PROCESS_MODE_DISABLED


## Tells the town what color the land around it has, so its ground can fade into it.
func meet_land(color: Color) -> void:
	_ground_paint.set_shader_parameter("land", color)


## Lets the camera look through the gate, the water tower and roofs while they stand between it and the hero. Their shadows stay.
func clear_view(eye: Vector3, hero: Vector3) -> void:
	if not _seen[0].visible:
		return
	for part in _in_the_way:
		_show_part(part, not _is_between(part, eye, hero))
	for part in _uppers:
		_show_part(part, _uppers[part].room_at(hero) < 0 and not _is_between(part, eye, hero))


func _is_between(part: MeshInstance3D, eye: Vector3, hero: Vector3) -> bool:
	var box := part.global_transform * part.get_aabb()
	return box.grow(1.0).has_point(eye) or box.intersects_segment(eye, hero) != null


func _show_part(part: MeshInstance3D, is_shown: bool) -> void:
	part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if is_shown else GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY


## Gives every room of the houses under a node somebody who walks in and out. Another number gives other people.
static func add_people(place: Node3D, number: int) -> void:
	var count := 0
	for house: NTHouse in place.find_children("*", "NTHouse", true, false):
		for room in house.rooms.size():
			count += 1
			var person := NTTownsperson.new()
			person.house = house
			person.room = room
			person.seed_number = number * 1000 + count
			place.add_child(person)


## Folds the platform's bridges onto the deck. 0 is up and 1 is down.
func set_bridges_open(share: float) -> void:
	for bridge: Node3D in _bridges:
		bridge.basis = Basis(Vector3.UP, PI * 0.5) * Basis(Vector3.RIGHT, -lerpf(BRIDGE_UP, BRIDGE_DOWN, share))


## Returns how high the town's ground is, in meters above the rails. The place is measured from the middle of the town.
func get_height(at: Vector2) -> float:
	var inside := at.clamp(AREA.position, AREA.end)
	return NTMeadow.height_at(_heights, inside.y - _corner.x, -inside.x - _corner.y) - 0.26


## Returns how far a place is outside the town's ground, in meters. Inside, it is below zero.
static func get_distance(at: Vector2) -> float:
	var outside := (at - AREA.get_center()).abs() - AREA.size * 0.5
	if outside.x < 0.0 and outside.y < 0.0:
		return maxf(outside.x, outside.y)
	return outside.max(Vector2.ZERO).length()


## Cuts the ground off at the edge of the area. The scene's own ground reaches 330 meters out and bends down at the edge.
func _clip_ground(ground: MeshInstance3D) -> void:
	var mesh := ArrayMesh.new()
	for surface in ground.mesh.get_surface_count():
		var arrays := ground.mesh.surface_get_arrays(surface)
		var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var indices := PackedInt32Array()
		if arrays[Mesh.ARRAY_INDEX] != null:
			indices = arrays[Mesh.ARRAY_INDEX]
		else:
			indices = PackedInt32Array(range(points.size()))
		var kept := PackedInt32Array()
		for first in range(0, indices.size(), 3):
			var middle := (points[indices[first]] + points[indices[first + 1]] + points[indices[first + 2]]) / 3.0
			if AREA.has_point(Vector2(-middle.z, middle.x)):
				kept.append_array(indices.slice(first, first + 3))
		if kept.is_empty():
			continue
		arrays[Mesh.ARRAY_INDEX] = kept
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var old := ground.get_active_material(0) as ShaderMaterial
	var paint := old.duplicate() as ShaderMaterial
	paint.shader = GROUND
	paint.set_shader_parameter("area", Vector4(AREA.position.x, AREA.position.y, AREA.end.x, AREA.end.y))
	_ground_paint = paint
	ground.mesh = mesh
	ground.material_override = paint
