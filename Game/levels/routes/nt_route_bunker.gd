class_name NTRouteBunker
extends NTFuelSource
## The coal on board. A hero carries it from here to the fire. When it is empty, only a coal seam beside the track fills it.

const CAR := 1

var run: NTRouteRun


func _init() -> void:
	settings = (load("res://coal/sources/mining_cart.tres") as NTFuelSourceSettings).duplicate()


## Puts the bunker on car 1, behind the map table, where the boiler never hides it from the camera.
func put_on(train: NTTrain) -> void:
	if get_parent() != null:
		get_parent().remove_child(self)
	train.get_car(CAR).add_child(self)
	global_transform = train.get_platform_transform(CAR).translated_local(Vector3(-2.2, 0.0, 3.9))
	# The full disc would stick out through the side of the train.
	_marker.scale = Vector3(0.9, 1.0, 0.5)
	_marker.position.z = -0.35


func can_use(hero: NTHero) -> bool:
	return run != null and run.supplies.coal > 0 and hero.get_car_stood_on() == CAR and _has_room(hero) and get_distance_to(hero.global_position) < hero.settings.reach


func get_use_text() -> String:
	return "Route.Bunker.Take"


func _physics_process(delta: float) -> void:
	super(delta)
	var shown := mini(run.supplies.coal, settings.pieces) if run != null else 0
	if shown != pieces_left:
		pieces_left = shown
		_show_pieces()


func _work(hero: NTHero) -> void:
	if run.supplies.coal > 0 and _give(hero):
		run.take_coal()


## The deck carries heroes already. A second body that moves with the train would push them around.
func _add_body() -> void:
	pass
