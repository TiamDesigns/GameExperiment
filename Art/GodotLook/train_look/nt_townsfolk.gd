class_name NTTownsfolk
extends Node3D
## Gives every house in the scene somebody who lives there. Put one node with this script in a town.

## Higher puts more people in each room.
@export_range(0, 4) var people_per_room := 1
## Another number gives a town of different people.
@export var seed_number := 7

func _ready() -> void:
	# The houses may enter the scene after this node.
	_move_in.call_deferred()

func _move_in() -> void:
	var count := 0
	for h: NTHouse in get_tree().get_nodes_in_group("houses"):
		for room in h.rooms.size():
			for i in people_per_room:
				count += 1
				var p := NTTownsperson.new()
				p.name = "Person%d" % count
				p.house = h
				p.room = room
				p.seed_number = seed_number * 1000 + count
				add_child(p)
