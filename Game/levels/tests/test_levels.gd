extends NTTest


func test_town_is_solid_and_the_train_stands_in_it() -> void:
	var level := add((load("res://levels/test_town.tscn") as PackedScene).instantiate()) as Node3D
	var hero := level.get_node("Hero") as NTHero
	var train := level.get_node("Train") as NTTrain
	hero.controls_enabled = false
	await steps(60)
	check(hero.is_on_ground(), "the hero stands on the ground of the town")
	check(train.get_car(0).global_position.length() < 0.1 and train.get_speed() == 0.0, "the train stands where the town was built around it")
	var house := (level.find_child("House_BoilerHearth", true, false) as Node3D).global_position
	var nearest := INF
	for step in 600:
		var way := house - hero.global_position
		nearest = minf(nearest, Vector2(way.x, way.z).length())
		hero.run_toward(way)
		await steps()
	note("the hero got to %.1f m from the middle of the house" % nearest)
	check(nearest > 1.5 and nearest < 8.0, "the hero walks up to a house and not through it")
