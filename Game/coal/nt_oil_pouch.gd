class_name NTOilPouch
extends Node3D
## The oil pods on a hero's belt. The first pod a hero picks adds it to them.

const POD := Color(0.2, 0.85, 0.9)
const NODE_NAME := "OilPouch"

var count := 0
var _pods: Array[MeshInstance3D] = []


## Returns how many pods a hero carries.
static func get_count(hero: NTHero) -> int:
	var pouch := hero.get_node_or_null(NODE_NAME) as NTOilPouch
	return pouch.count if pouch != null else 0


## Hangs one pod on a hero's belt. Returns false if there is no room.
static func give_to(hero: NTHero, max_count: int) -> bool:
	if get_count(hero) >= max_count:
		return false
	var pouch := hero.get_node_or_null(NODE_NAME) as NTOilPouch
	if pouch == null:
		pouch = NTOilPouch.new()
		pouch.name = NODE_NAME
		hero.add_child(pouch)
	pouch._set_count(pouch.count + 1)
	return true


## Takes one pod off a hero's belt. Returns false if there is none.
static func drop_from(hero: NTHero) -> bool:
	if get_count(hero) <= 0:
		return false
	var pouch := hero.get_node(NODE_NAME) as NTOilPouch
	pouch._set_count(pouch.count - 1)
	return true


func _process(_delta: float) -> void:
	var hero := get_parent() as NTHero
	rotation.y = atan2(-hero.facing.z, hero.facing.x)


func _set_count(new_count: int) -> void:
	count = new_count
	while _pods.size() < count:
		var ball := SphereMesh.new()
		ball.radius = 0.15
		ball.height = 0.36
		# On the back, one beside the other, so they are easy to see from the camera.
		var side := -0.17 if _pods.size() % 2 == 0 else 0.17
		_pods.append(NTLook.add_mesh(self, ball, Vector3(-0.3, 1.2, side), POD, NTLook.HERO_LINE_PIXELS))
	for index in _pods.size():
		_pods[index].visible = index < count
