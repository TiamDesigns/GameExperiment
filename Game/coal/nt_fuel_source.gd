class_name NTFuelSource
extends NTUsable
## A place outside the train where heroes take fuel by hand: a coal box, a mining cart or an oil plant.
## It is made of plain shapes until the real models are used.

const WOOD := Color(0.62, 0.42, 0.24)
const DARK_WOOD := Color(0.4, 0.27, 0.17)
const IRON := Color(0.45, 0.47, 0.54)
const RUST := Color(0.66, 0.36, 0.22)
const DARK := Color(0.2, 0.2, 0.24)
const COAL := Color(0.1, 0.1, 0.13)
const LEAF := Color(0.32, 0.62, 0.34)
const COAL_MARKER := Color(1.0, 0.6, 0.2)

@export var settings: NTFuelSourceSettings
@export var coal_settings: NTCoalSettings = preload("res://coal/coal_settings.tres")

var pieces_left := 0

var _size := Vector3.ONE
var _refill_left := 0.0
var _pieces: Array[MeshInstance3D] = []
var _marker: MeshInstance3D


func _ready() -> void:
	super()
	if settings == null:
		settings = NTFuelSourceSettings.new()
	repeat_seconds = coal_settings.seconds_per_piece
	match settings.shape:
		NTFuelSourceSettings.Shape.BOX:
			_build_box()
		NTFuelSourceSettings.Shape.MINING_CART:
			_build_cart()
		NTFuelSourceSettings.Shape.OIL_PLANT:
			_build_plant()
	_add_body()
	# The disc makes fuel easy to find from the high camera.
	var width := Vector2(_size.x, _size.z).length() + 1.3
	_marker = _add_round(Vector3(0.0, 0.01, 0.0), width, width, 0.02, COAL_MARKER if settings.fuel == NTFuelSourceSettings.Fuel.COAL else NTOilPouch.POD, 0.0)
	pieces_left = settings.pieces
	_show_pieces()


func _physics_process(delta: float) -> void:
	super(delta)
	if _refill_left > 0.0:
		_refill_left -= delta
		if _refill_left <= 0.0:
			pieces_left = settings.pieces
			_show_pieces()


func can_use(hero: NTHero) -> bool:
	return pieces_left > 0 and hero.is_on_ground() and _has_room(hero) and get_distance_to(hero.global_position) < hero.settings.reach


func get_use_text() -> String:
	return "Coal.Use.TakeCoal" if settings.fuel == NTFuelSourceSettings.Fuel.COAL else "Coal.Use.TakeOil"


## Returns how far a pair of feet are from its side, in meters. It is 0 inside.
func get_distance_to(feet: Vector3) -> float:
	var local := global_transform.affine_inverse() * feet
	return Vector2(maxf(0.0, absf(local.x) - _size.x * 0.5), maxf(0.0, absf(local.z) - _size.z * 0.5)).length()


func _work(hero: NTHero) -> void:
	if pieces_left <= 0 or not _give(hero):
		return
	pieces_left -= 1
	if pieces_left == 0:
		_refill_left = settings.refill_seconds
	_show_pieces()


func _has_room(hero: NTHero) -> bool:
	if settings.fuel == NTFuelSourceSettings.Fuel.OIL:
		return NTOilPouch.get_count(hero) < coal_settings.max_carried_oil
	return hero.carried_coal < hero.settings.max_carried_coal


func _give(hero: NTHero) -> bool:
	if settings.fuel == NTFuelSourceSettings.Fuel.OIL:
		return NTOilPouch.give_to(hero, coal_settings.max_carried_oil)
	return hero.take_coal()


func _show_pieces() -> void:
	for index in _pieces.size():
		_pieces[index].visible = index < pieces_left
	_marker.visible = pieces_left > 0


func _build_box() -> void:
	_size = Vector3(1.3, 0.7, 1.0)
	NTLook.add_box(self, Vector3(0.0, 0.25, 0.0), Vector3(1.2, 0.5, 0.9), DARK_WOOD)
	for side: float in [-1.0, 1.0]:
		NTLook.add_box(self, Vector3(0.0, 0.35, side * 0.47), Vector3(1.3, 0.7, 0.08), WOOD)
		NTLook.add_box(self, Vector3(side * 0.62, 0.35, 0.0), Vector3(0.08, 0.7, 0.96), WOOD)
	# The open lid leans against the back.
	NTLook.add_box(self, Vector3(0.0, 0.6, -0.68), Vector3(1.3, 1.0, 0.06), WOOD).rotation_degrees.x = -20.0
	_add_coal(2)


func _build_cart() -> void:
	_size = Vector3(2.1, 1.1, 1.3)
	NTLook.add_box(self, Vector3(0.0, 0.65, 0.0), Vector3(1.9, 0.6, 1.1), IRON)
	NTLook.add_box(self, Vector3(0.0, 1.01, 0.0), Vector3(2.1, 0.14, 1.3), RUST)
	for side: float in [-1.0, 1.0]:
		NTLook.add_box(self, Vector3(0.0, 0.04, side * 0.5), Vector3(4.2, 0.08, 0.08), RUST)
		for end: float in [-0.6, 0.6]:
			_add_round(Vector3(end, 0.28, side * 0.58), 0.46, 0.46, 0.12, DARK).rotation_degrees.x = 90.0
	_add_coal(4)


func _build_plant() -> void:
	_size = Vector3(0.7, 2.0, 0.7)
	_add_round(Vector3(0.0, 0.95, 0.0), 0.2, 0.3, 1.9, LEAF.darkened(0.3))
	for index in 6:
		var leaf := _add_round(Vector3(0.55, 0.45, 0.0).rotated(Vector3.UP, index * TAU / 6.0), 0.0, 0.34, 1.3, LEAF)
		leaf.rotation = Vector3(0.0, index * TAU / 6.0, -deg_to_rad(50.0))
	_add_round(Vector3(0.0, 2.1, 0.0), 0.0, 0.8, 0.6, LEAF)
	for index in settings.pieces:
		var ball := SphereMesh.new()
		ball.radius = 0.24
		ball.height = 0.56
		_pieces.append(NTLook.add_mesh(self, ball, Vector3(0.42, 1.45, 0.0).rotated(Vector3.UP, 0.5 + index * TAU / settings.pieces), NTOilPouch.POD))


## Piles the coal up in layers, so it sinks as it is taken.
func _add_coal(in_row: int) -> void:
	for index in settings.pieces:
		@warning_ignore("integer_division")
		var at := Vector3((index % in_row - (in_row - 1) * 0.5) * 0.44, _size.y - 0.05 + index / (in_row * 2) * 0.32, (index / in_row % 2 - 0.5) * 0.44)
		var piece := NTLook.add_box(self, at, Vector3.ONE * 0.38, COAL)
		piece.rotation_degrees.y = index * 37.0
		_pieces.append(piece)


func _add_round(center: Vector3, top_width: float, bottom_width: float, height: float, color: Color, line := NTLook.SCENERY_LINE_PIXELS) -> MeshInstance3D:
	var mesh := CylinderMesh.new()
	mesh.top_radius = top_width * 0.5
	mesh.bottom_radius = bottom_width * 0.5
	mesh.height = height
	return NTLook.add_mesh(self, mesh, center, color, line)


func _add_body() -> void:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = _size
	shape.shape = box
	shape.position.y = _size.y * 0.5
	body.add_child(shape)
	add_child(body)
