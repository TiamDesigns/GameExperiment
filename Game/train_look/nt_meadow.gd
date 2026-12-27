@tool
class_name NTMeadow
extends Node3D
## Grows grass on hilly ground when the scene opens: short tufts everywhere, thicker in patches, with taller grass in the middle of the patches.
## build_town.gd makes the ground heights and the picture that says where grass grows.

## Heights of the ground, one per metre, above this node.
@export var ground: HeightMapShape3D
## Red is how thick the short grass grows, green where tall grass grows. One pixel per metre, the same grid as the ground.
@export var growth: Texture2D
## Place of the grid's first corner (x, z) in metres.
@export var corner := Vector2.ZERO
## Tries for short tufts. Higher is thicker grass and slower to draw.
@export var short_tufts := 90000
## Tries for tall tufts.
@export var tall_tufts := 60000
## Grass further from the camera than this isn't drawn, in metres.
@export var see_metres := 190.0
@export var seed_number := 11
@export var short_look: Material
@export var tall_look: Material

## Grass is drawn in squares this wide, so squares outside the view cost nothing.
const SQUARE := 24.0

func _ready() -> void:
	if ground == null or growth == null:
		return
	var picture := growth.get_image()
	if picture.is_compressed():
		picture.decompress()
	var r := RandomNumberGenerator.new()
	r.seed = seed_number
	_grow(r, picture, 0, short_tufts, _tuft(r, 9, 0.22, 0.50, 0.24, 0.05), short_look)
	_grow(r, picture, 1, tall_tufts, _tuft(r, 11, 0.50, 0.95, 0.26, 0.06), tall_look)

## Height of the ground above this node, in metres.
static func height_at(map: HeightMapShape3D, x: float, z: float) -> float:
	var w := map.map_width
	var i := clampi(int(x), 0, w - 2)
	var j := clampi(int(z), 0, map.map_depth - 2)
	var d := map.map_data
	var u := clampf(x - i, 0.0, 1.0)
	return lerpf(lerpf(d[j * w + i], d[j * w + i + 1], u), lerpf(d[(j + 1) * w + i], d[(j + 1) * w + i + 1], u), clampf(z - j, 0.0, 1.0))

func _tuft(r: RandomNumberGenerator, blades: int, low: float, high: float, wide: float, blade: float) -> Mesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in blades:
		var a := (i + r.randf()) * TAU / blades
		var out := Vector3(cos(a), 0, sin(a))
		var root := out * r.randf() * wide
		var side := Vector3(-sin(a), 0, cos(a)) * blade
		var tall := r.randf_range(low, high)
		var points := [root - side, root + side, root + out * tall * 0.45 + Vector3.UP * tall]
		for k in 3:
			st.set_normal(Vector3.UP)
			st.set_uv(Vector2(0, 1.0 if k == 2 else 0.0))
			st.add_vertex(points[k])
	return st.commit()

func _grow(r: RandomNumberGenerator, picture: Image, channel: int, tries: int, tuft: Mesh, look: Material) -> void:
	var size := Vector2(ground.map_width - 1, ground.map_depth - 1)
	# A plain array is much quicker to read than the shape's own copy.
	var heights := ground.map_data
	var w := ground.map_width
	var squares := {}
	for n in tries:
		var x := r.randf() * size.x
		var z := r.randf() * size.y
		var i := int(x)
		var j := int(z)
		var thick: float = picture.get_pixel(i, j)[channel]
		if r.randf() >= thick:
			continue
		var u := x - i
		var v := z - j
		var at := j * w + i
		var y := lerpf(lerpf(heights[at], heights[at + 1], u), lerpf(heights[at + w], heights[at + w + 1], u), v)
		# Tufts in the middle of a patch are bigger, so patches have a soft shape.
		var big := r.randf_range(0.7, 1.15) * lerpf(0.75, 1.2, thick)
		var b := Basis(Vector3.UP, r.randf() * TAU).scaled(Vector3.ONE * big)
		var key := Vector2i(int(x / SQUARE), int(z / SQUARE))
		if not squares.has(key):
			squares[key] = []
		squares[key].append([Transform3D(b, Vector3(corner.x + x, y - 0.03, corner.y + z)), Color(r.randf(), 0, 0)])
	for key in squares:
		var many: Array = squares[key]
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		mm.mesh = tuft
		mm.instance_count = many.size()
		for k in many.size():
			mm.set_instance_transform(k, many[k][0])
			mm.set_instance_color(k, many[k][1])
		var g := MultiMeshInstance3D.new()
		g.multimesh = mm
		g.material_override = look
		g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		g.visibility_range_end = see_metres
		add_child(g)
