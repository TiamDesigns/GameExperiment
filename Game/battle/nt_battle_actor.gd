class_name NTBattleActor
extends Node3D
## One fighter on the battle stage. It faces -Z.
##
## With no figure it builds a plain stand-in. To use a real model, put its scene's path in "figures" in data/BattleRules.json:
## - its feet are at 0 and it faces +Z, as the hero and monster models do;
## - moves it has no animation for are hinted at by leaning, turning and sliding the whole model;
## - an AnimationPlayer anywhere inside it may hold idle, run, windup, strike, cast, hurt, dodge, parry, down and cheer.
##   Every clip is optional. windup is stretched so that it ends exactly when the hit lands.

var height := 1.8
var width := 0.8
var home := Transform3D.IDENTITY
var is_down := false
var _figure: Node3D
var _player: AnimationPlayer
var _arm: Node3D
var _tween: Tween
var _breath := 0.0
## The model itself, or null for a stand-in.
var _model: Node3D

## look_index picks one of the figures. It wraps around.
func setup(d: Dictionary, look_index := 0) -> void:
	height = d.height
	width = d.width
	var look := preload("res://train_look/nt_look.gd").new()
	look.aura_strength = 0.0
	var paths: Array = d.get("figures", [])
	var path: String = paths[look_index % paths.size()] if not paths.is_empty() else ""
	if path != "" and ResourceLoader.exists(path):
		_figure = Node3D.new()
		_arm = Node3D.new()
		_figure.add_child(_arm)
		_model = (load(path) as PackedScene).instantiate()
		_model.rotation.y = PI
		# The painted heroes carry solid shapes for the testing area. Here they would push the camera away.
		for body: Node in _model.find_children("*", "CollisionObject3D", true, false):
			body.free()
		_figure.add_child(_model)
		var found := _model.find_children("*", "AnimationPlayer", true, false)
		if not found.is_empty():
			_player = found[0]
	else:
		_figure = _stand_in(d)
	look.add_child(_figure)
	add_child(look)
	play("idle")

## Plays a named move. seconds is how long a windup lasts before the hit, or how long another move takes.
func play(move: String, seconds := 0.35) -> void:
	if is_down and move != "down":
		return
	var clip := _find_clip(move)
	if clip != "":
		var fit := _player.get_animation(clip).length / maxf(seconds, 0.05) if move == "windup" else 1.0
		_player.play(clip, 0.1, fit)
		if move != "idle":
			return
	if _arm:
		_stand_in_move(move, seconds)

## Returns the model's own animation for a move, or an empty string. The monsters write "Idle" and the battle "idle".
func _find_clip(move: String) -> String:
	if _player:
		for clip in _player.get_animation_list():
			if clip.to_lower() == move:
				return clip
	return ""

## Moves to a place on the stage in the given time.
func go(to: Vector3, seconds: float) -> Signal:
	var t := create_tween()
	t.set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
	t.tween_property(self, "position", to, seconds)
	return t.finished

func fall() -> void:
	play("down", 0.6)
	is_down = true

func head() -> Vector3:
	return global_position + Vector3.UP * height

func _process(delta: float) -> void:
	_breath += delta
	if _arm and not is_down:
		_arm.position.y = height * 0.55 + sin(_breath * 2.2) * 0.015 * height
		if _model and not _player:
			# The hero models have no skeleton, so they breathe as a whole.
			_model.scale.y = 1.0 + sin(_breath * 2.2) * 0.008

## A board-game piece: round for heroes, and many-sided for enemies.
func _stand_in(d: Dictionary) -> Node3D:
	var body := Node3D.new()
	var main := _paint(Color(d.color as String))
	var pale := _paint(Color(d.color as String).lightened(0.35))
	var dark := _paint(Color(d.color as String).darkened(0.6))
	var steel := _paint(Color("8d929c"))
	var h := height
	var w := width
	var sides := 5 if d.has("pattern") else 32
	_ring(body, dark, w * 0.42, w * 0.46, h * 0.07, h * 0.035, sides)
	_ring(body, main, w * 0.17, w * 0.38, h * 0.62, h * 0.38, sides)
	_ring(body, pale, w * 0.32, w * 0.26, h * 0.05, h * 0.71, sides)
	var skull := SphereMesh.new()
	skull.radius = minf(h * 0.12, w * 0.27)
	skull.height = skull.radius * 2.0
	skull.radial_segments = sides
	skull.rings = 3 if sides == 5 else 16
	_piece(body, skull, main, Vector3(0, h * 0.72 + skull.radius, 0))
	# The nose shows which way a stand-in faces.
	var nose := PrismMesh.new()
	nose.size = Vector3(0.07, 0.12, 0.12) * (h / 1.8)
	_piece(body, nose, pale, Vector3(0, h * 0.72 + skull.radius, -skull.radius))
	_arm = Node3D.new()
	_arm.position = Vector3(w * 0.5, h * 0.55, -0.05)
	body.add_child(_arm)
	var pole := CylinderMesh.new()
	pole.top_radius = 0.035 * h / 1.8
	pole.bottom_radius = pole.top_radius
	pole.height = d.weapon
	_piece(_arm, pole, dark, Vector3(0, d.weapon * 0.12, -0.12))
	var tip := BoxMesh.new()
	tip.size = Vector3(0.1, 0.15, 0.24) * (h / 1.8)
	_piece(_arm, tip, steel, Vector3(0, d.weapon * 0.62, -0.12))
	return body

func _ring(to: Node3D, paint: Material, top: float, bottom: float, tall: float, up: float, sides: int) -> void:
	var c := CylinderMesh.new()
	c.top_radius = top
	c.bottom_radius = bottom
	c.height = tall
	c.radial_segments = sides
	_piece(to, c, paint, Vector3(0, up, 0))

func _paint(c: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	# nt_look.gd reads this name to know that the color is paint, not bronze.
	m.resource_name = "M_Painted_StandIn"
	m.albedo_color = c
	return m

func _piece(to: Node3D, mesh: PrimitiveMesh, paint: Material, at: Vector3) -> void:
	var p := MeshInstance3D.new()
	mesh.material = paint
	p.mesh = mesh
	p.position = at
	to.add_child(p)

## Poses are [lean forward in degrees, turn in degrees, slide back in metres, lift in metres, arm swing in degrees].
func _stand_in_move(move: String, seconds: float) -> void:
	if _tween:
		_tween.kill()
	_tween = create_tween()
	_tween.set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	match move:
		"run":
			_pose([16, 0, 0, 0, 15], 0.12)
		"windup":
			# A slow draw back, then a fast swing over the last tenth of a second, so the hit can be read.
			_pose([-14, 24, 0.18, 0.05, 105], maxf(seconds - 0.11, 0.05))
			_tween.set_ease(Tween.EASE_IN)
			_pose([24, -18, -0.35, 0, -75], 0.11)
		"strike":
			_pose([24, -18, -0.35, 0, -75], 0.09)
			_tween.tween_interval(0.12)
			_pose([0, 0, 0, 0, 0], seconds)
		"cast":
			_pose([-8, 0, 0, 0.08, 60], seconds * 0.6)
			_pose([10, 0, 0, 0, -50], seconds * 0.2)
			_tween.tween_interval(0.25)
			_pose([0, 0, 0, 0, 0], 0.3)
		"hurt":
			_pose([-20, 14, 0.3, 0, 30], 0.07)
			_pose([0, 0, 0, 0, 0], 0.35)
		"dodge":
			_pose([-12, 28, 0.95, 0.12, 20], 0.12)
			_tween.tween_interval(0.12)
			_pose([0, 0, 0, 0, 0], 0.3)
		"parry":
			_pose([8, -32, -0.12, 0, -25], 0.06)
			_tween.tween_interval(0.14)
			_pose([0, 0, 0, 0, 0], 0.3)
		"cheer":
			_pose([-6, 0, 0, 0.1, 20], 0.25)
			_pose([0, 0, 0, 0, 10], 0.3)
		"down":
			_pose([-84, 0, 0.2, 0.12, 70], seconds)
		_:
			_pose([0, 0, 0, 0, 0], 0.3)

func _pose(p: Array, seconds: float) -> void:
	_tween.tween_property(_figure, "rotation", Vector3(deg_to_rad(-p[0]), deg_to_rad(p[1]), 0), seconds)
	_tween.parallel().tween_property(_figure, "position", Vector3(0, p[3], p[2]), seconds)
	_tween.parallel().tween_property(_arm, "rotation", Vector3(deg_to_rad(p[4]), 0, 0), seconds)
