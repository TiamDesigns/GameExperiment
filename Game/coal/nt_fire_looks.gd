class_name NTFireLooks
extends Node3D
## Shows the coal drive on the engine: the pieces of coal that are left, and how the furnace burns. It only reads the drive.

## The coal lies in two rows along the walls of the pit, so players can count it.
const COLUMN_SPACING := 1.75
const SPACING := 0.62
const COAL_SIZE := 0.46
const FADE_SPEED := 6.0
const COAL: Shader = preload("res://coal/nt_coal_glow.gdshader")

## The color of each fire in the coal panel.
const COLORS: Dictionary[NTCoalDrive.Fire, Color] = {
	NTCoalDrive.Fire.OUT: Color(0.05, 0.05, 0.06),
	NTCoalDrive.Fire.BURNING: Color(1.0, 0.42, 0.08),
	NTCoalDrive.Fire.PEAK: Color(0.15, 0.5, 1.0),
	NTCoalDrive.Fire.SMOTHERED: Color(0.5, 0.1, 0.06),
	NTCoalDrive.Fire.BANKED: Color(0.65, 0.24, 0.06),
}
## How high and bright the furnace burns. 1 is a normal fire.
const LEVELS: Dictionary[NTCoalDrive.Fire, float] = {
	NTCoalDrive.Fire.OUT: 0.0,
	NTCoalDrive.Fire.BURNING: 1.0,
	NTCoalDrive.Fire.PEAK: 1.25,
	NTCoalDrive.Fire.SMOTHERED: 0.4,
	NTCoalDrive.Fire.BANKED: 0.2,
}

var drive: NTCoalDrive
var furnace: NTFurnaceFire

var _coal: Array[MeshInstance3D] = []
var _glow := ShaderMaterial.new()


func _ready() -> void:
	_glow.shader = COAL
	var lumps: Array[Mesh] = [_make_lump(1), _make_lump(2), _make_lump(3)]
	var rows := ceili(drive.settings.max_coal / 2.0)
	for index in drive.settings.max_coal:
		var piece := MeshInstance3D.new()
		piece.mesh = lumps[index % lumps.size()]
		piece.material_override = _glow
		@warning_ignore("integer_division")
		piece.position = Vector3((index % 2 - 0.5) * COLUMN_SPACING, COAL_SIZE * 0.3, (index / 2 - (rows - 1) * 0.5) * SPACING)
		piece.rotation_degrees.y = index * 77.0
		add_child(piece)
		_coal.append(piece)
	furnace.level = 0.0
	furnace.perfect = 0.0


func _process(delta: float) -> void:
	var share := minf(1.0, FADE_SPEED * delta)
	furnace.level = _fade(furnace.level, LEVELS[drive.fire], share)
	# Only a perfect burn is blue. It brings the blue windows and the spirit light with it.
	furnace.perfect = _fade(furnace.perfect, 1.0 if drive.fire == NTCoalDrive.Fire.PEAK else 0.0, share)
	for index in _coal.size():
		_coal[index].visible = index < ceili(drive.coal)
	_glow.set_shader_parameter("level", furnace.level)
	_glow.set_shader_parameter("perfect", furnace.perfect)


## Returns how many pieces of coal are visible.
func get_visible_coal() -> int:
	return _coal.filter(func(piece: MeshInstance3D) -> bool: return piece.visible).size()


## Goes part of the way, and all of it at the end, so a finished fade stops changing materials.
func _fade(from: float, to: float, share: float) -> float:
	return to if absf(to - from) < 0.005 else lerpf(from, to, share)


## A lump of coal: a ball with flat, uneven sides.
func _make_lump(number: int) -> Mesh:
	var ball := SphereMesh.new()
	ball.radius = COAL_SIZE * 0.5
	ball.height = COAL_SIZE * 0.85
	ball.radial_segments = 7
	ball.rings = 3
	var points := ball.get_faces()
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	# Without smoothing every side is flat, like broken coal.
	tool.set_smooth_group(-1)
	for point in points:
		# The same corner has to move the same way in every side that uses it.
		var key := point.snapped(Vector3.ONE * 0.01)
		var push := sin(key.x * 37.0 + number * 2.1) * cos(key.z * 41.0 + number) + 0.6 * sin(key.y * 53.0 + key.x * 19.0)
		tool.add_vertex(point * (1.05 + 0.18 * push))
	tool.generate_normals()
	return tool.commit()
