class_name NTMapTable
extends Node3D
## The table with the map, on the platform of car 1. A hero who uses it opens the track map.

signal opened

const REACH := 1.9
const CAR := 1


func _ready() -> void:
	add_to_group("usable")
	const WOOD := Color(0.42, 0.27, 0.17)
	NTLook.add_box(self, Vector3(0.0, 0.88, 0.0), Vector3(2.0, 0.1, 1.0), WOOD)
	for x: float in [-0.88, 0.88]:
		for z: float in [-0.38, 0.38]:
			NTLook.add_box(self, Vector3(x, 0.42, z), Vector3(0.12, 0.84, 0.12), WOOD.darkened(0.2))
	NTLook.add_box(self, Vector3(-0.1, 0.95, 0.0), Vector3(1.5, 0.03, 0.8), Color(0.88, 0.79, 0.58))
	NTLook.add_box(self, Vector3(-0.2, 0.975, 0.05), Vector3(1.0, 0.02, 0.07), Color(0.62, 0.17, 0.12), 0.0)
	NTLook.add_box(self, Vector3(0.24, 0.975, -0.12), Vector3(0.07, 0.02, 0.4), Color(0.62, 0.17, 0.12), 0.0)
	# The lamp makes the table easy to find from the game camera.
	NTLook.add_box(self, Vector3(0.82, 1.15, -0.3), Vector3(0.2, 0.4, 0.2), Color(1.0, 0.82, 0.42))


## Puts the table on car 1. Do this again after the train is rebuilt.
func put_on(train: NTTrain) -> void:
	if get_parent() != null:
		get_parent().remove_child(self)
	train.get_car(CAR).add_child(self)
	global_transform = train.get_table_place(CAR)


func can_use(hero: NTHero) -> bool:
	return hero.get_car_stood_on() == CAR and hero.global_position.distance_to(global_position) < REACH


func use(_hero: NTHero) -> void:
	opened.emit()


func get_use_text() -> String:
	return "Track.Use.MapTable"
