extends SceneTree
## Writes the three battle levels from the look test's levels:
## godot --headless -s battle/tools/build_battles.gd
## Running it again overwrites changes made by hand.

const LEVELS := {
	# The free deck at the front of car 3. The fight faces the engine.
	"deck_day": ["day_sand", Vector3(0, 4.415, 29.6), 0.0],
	"deck_night": ["night_town", Vector3(0, 4.415, 29.6), 0.0],
	# On the sand beside the train, turned so that the train fills the background.
	"sand_day": ["day_sand", Vector3(-17.5, -0.26, 24.0), -38.0],
}

func _init() -> void:
	for n: String in LEVELS:
		var l: Array = LEVELS[n]
		var top := Node3D.new()
		top.name = "Battle" + n.to_pascal_case()
		var level: Node3D = (load("res://train_look/scenes/%s.tscn" % l[0]) as PackedScene).instantiate()
		level.name = "Level"
		top.add_child(level)
		level.owner = top
		var b := Node3D.new()
		b.name = "Battle"
		b.set_script(load("res://battle/battle.gd"))
		b.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(l[2])), l[1])
		top.add_child(b)
		b.owner = top
		if n == "sand_day":
			# The look test's ground has no collision, so the camera needs a floor to stay above.
			var floor_body := StaticBody3D.new()
			floor_body.name = "SandFloor"
			floor_body.position.y = -0.26
			var shape := CollisionShape3D.new()
			shape.shape = WorldBoundaryShape3D.new()
			floor_body.add_child(shape)
			top.add_child(floor_body)
			floor_body.owner = top
			shape.owner = top
		var p := PackedScene.new()
		p.pack(top)
		print(n, " ", error_string(ResourceSaver.save(p, "res://battle/scenes/battle_%s.tscn" % n)))
		top.free()
	quit()
