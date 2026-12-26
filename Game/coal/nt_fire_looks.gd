class_name NTFireLooks
extends Node3D
## A placeholder picture of the fire under the hole in the deck: a tray of coal, flames and a light. It only reads the coal drive.

const COAL_SIZE := 0.4
const SPACING := 0.6
## The coal lies on both sides of the flames, so players can count it.
const COLUMN_SPACING := 1.4
const TRAY_SIZE := Vector3(2.7, 0.08, 5.9)
const FLAME_COUNT := 5
const FADE_SPEED := 6.0
const TRAY := Color(0.12, 0.12, 0.14)

const COLORS: Dictionary[NTCoalDrive.Fire, Color] = {
	NTCoalDrive.Fire.OUT: Color(0.05, 0.05, 0.06),
	NTCoalDrive.Fire.BURNING: Color(1.0, 0.42, 0.08),
	NTCoalDrive.Fire.PEAK: Color(0.15, 0.5, 1.0),
	NTCoalDrive.Fire.SMOTHERED: Color(0.5, 0.1, 0.06),
	NTCoalDrive.Fire.BANKED: Color(0.65, 0.24, 0.06),
}
const FLAME_HEIGHTS: Dictionary[NTCoalDrive.Fire, float] = {
	NTCoalDrive.Fire.OUT: 0.0,
	NTCoalDrive.Fire.BURNING: 1.6,
	NTCoalDrive.Fire.PEAK: 2.6,
	NTCoalDrive.Fire.SMOTHERED: 0.6,
	NTCoalDrive.Fire.BANKED: 0.25,
}

var drive: NTCoalDrive
## The color of the flames now. It fades when the fire changes.
var shown_color := COLORS[NTCoalDrive.Fire.OUT]

var _height := 0.0
var _time := 0.0
var _coal: Array[MeshInstance3D] = []
var _flames: Array[MeshInstance3D] = []
var _coal_glow := StandardMaterial3D.new()
var _flame_glow := StandardMaterial3D.new()
var _light := OmniLight3D.new()


func _ready() -> void:
	var rows := ceili(drive.settings.max_coal / 2.0)
	# The model has burning coal painted in the hole. The tray hides it, so an empty fire looks empty.
	NTLook.add_box(self, Vector3.ZERO, TRAY_SIZE, TRAY)
	for glow: StandardMaterial3D in [_coal_glow, _flame_glow]:
		glow.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	for index in drive.settings.max_coal:
		var box := BoxMesh.new()
		box.size = Vector3.ONE * COAL_SIZE
		@warning_ignore("integer_division")
		var piece := _add_glowing(box, Vector3((index % 2 - 0.5) * COLUMN_SPACING, COAL_SIZE * 0.5, (index / 2 - (rows - 1) * 0.5) * SPACING), _coal_glow)
		piece.rotation_degrees.y = index * 37.0
		_coal.append(piece)
	for index in FLAME_COUNT:
		var cone := CylinderMesh.new()
		cone.top_radius = 0.0
		cone.bottom_radius = 0.28
		cone.height = 1.0
		_flames.append(_add_glowing(cone, Vector3((index % 2 - 0.5) * 0.36, 0.0, (index - (FLAME_COUNT - 1) * 0.5) * SPACING * 0.8), _flame_glow))
	_light.position.y = 2.5
	_light.omni_range = 14.0
	add_child(_light)


func _process(delta: float) -> void:
	_time += delta
	var share := minf(1.0, FADE_SPEED * delta)
	shown_color = shown_color.lerp(COLORS[drive.fire], share)
	_height = lerpf(_height, FLAME_HEIGHTS[drive.fire], share)
	for index in _coal.size():
		_coal[index].visible = index < ceili(drive.coal)
	for index in _flames.size():
		# Different speeds keep the flames from moving together.
		var height := _height * (1.0 + 0.25 * sin(_time * (9.0 + index * 2.3) + index * 1.7))
		_flames[index].visible = height > 0.05
		_flames[index].scale.y = maxf(height, 0.01)
		_flames[index].position.y = COAL_SIZE + height * 0.5
	_coal_glow.albedo_color = shown_color.darkened(0.45)
	_flame_glow.albedo_color = shown_color
	_light.light_color = shown_color
	_light.light_energy = _height * 1.2


## Returns how many pieces of coal are visible.
func get_visible_coal() -> int:
	return _coal.filter(func(piece: MeshInstance3D) -> bool: return piece.visible).size()


func _add_glowing(mesh: Mesh, at: Vector3, glow: Material) -> MeshInstance3D:
	var piece := MeshInstance3D.new()
	piece.mesh = mesh
	piece.position = at
	piece.material_override = glow
	piece.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(piece)
	return piece
