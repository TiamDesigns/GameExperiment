class_name NTIntroCamera
extends Camera3D
## Flies from the title view over the wall, down its face and through the opening to the heroes, in one move without a cut.

## Where the camera is, what it looks at, and how wide it sees, from the title to the heroes. The last place is in front of the den.
const PLACES: Array[Vector3] = [
	Vector3(350.0, 26.0, -14.0),
	Vector3(205.0, 150.0, -18.0),
	Vector3(78.0, 212.0, -14.0),
	Vector3(66.0, 116.0, -8.0),
	Vector3(64.0, 34.0, -4.0),
	Vector3(16.0, 10.0, 2.0),
	Vector3(-13.0, 4.0, 13.5),
	Vector3(-11.0, 1.8, 30.0),
]
const TARGETS: Array[Vector3] = [
	Vector3(0.0, 134.0, 44.0),
	Vector3(-20.0, 198.0, 22.0),
	Vector3(-20.0, 186.0, -4.0),
	Vector3(4.0, 58.0, 0.0),
	Vector3(-20.0, 18.0, 0.0),
	Vector3(-34.0, 7.0, 0.0),
	Vector3(-31.0, 5.0, -8.0),
	Vector3(-13.25, 2.35, 21.6),
]
const WIDTHS: Array[float] = [52.0, 54.0, 60.0, 62.0, 58.0, 54.0, 50.0, 46.0]
const INK: Shader = preload("res://train_look/shaders/nt_ink.gdshader")

## 0 is the title and 1 is at the heroes.
var way := 0.0
## The hero to come closer to, along the row. The hero then stands on the left, beside the words.
var hero_side := 0.0
## 1 is close to that hero.
var closeness := 0.0

var _shown_side := 0.0
var _shown_closeness := 0.0
var _time := 0.0


func _ready() -> void:
	near = 0.2
	far = 2600.0
	var paint := ShaderMaterial.new()
	paint.shader = INK
	paint.render_priority = -100
	paint.set_shader_parameter("ink_color", Color(0.022, 0.022, 0.035))
	paint.set_shader_parameter("outline_px", 2.4)
	# Only outlines, so the picture stays clean.
	paint.set_shader_parameter("crease_px", 0.0)
	paint.set_shader_parameter("step_metres", 0.05)
	paint.set_shader_parameter("fade_start", 60.0)
	paint.set_shader_parameter("fade_end", 200.0)
	var sheet := MeshInstance3D.new()
	var quad := QuadMesh.new()
	quad.size = Vector2(2.0, 2.0)
	sheet.mesh = quad
	sheet.material_override = paint
	sheet.position.z = -1.0
	sheet.extra_cull_margin = 16384.0
	sheet.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(sheet)
	_place(0.0)


func _process(delta: float) -> void:
	_time += delta
	_place(delta)


func _place(delta: float) -> void:
	var smooth := 1.0 - exp(-3.6 * delta)
	_shown_side = lerpf(_shown_side, hero_side, smooth)
	_shown_closeness = lerpf(_shown_closeness, closeness, smooth)
	var at := _follow(PLACES, way)
	var target := _follow(TARGETS, way)
	# Looking past the hero on the right side leaves room for the words.
	var den := NTIntroPlace.get_den().basis
	at += den * Vector3(_shown_side * 0.86 + 0.95, 0.0, -1.5) * _shown_closeness
	target += den * Vector3(_shown_side * 0.86 + 1.85, -0.55, 0.0) * _shown_closeness
	# A slow drift, larger from far away.
	var drift := lerpf(5.0, 0.05, smoothstep(0.0, 1.0, way))
	at += Vector3(0.0, sin(_time * 0.23), sin(_time * 0.17 + 1.0) * 1.6) * drift
	look_at_from_position(at, target)
	fov = _follow_number(WIDTHS, way)


static func _follow(points: Array[Vector3], along: float) -> Vector3:
	var spot := clampf(along, 0.0, 1.0) * (points.size() - 1)
	var from := mini(int(spot), points.size() - 2)
	return points[from].cubic_interpolate(points[from + 1], points[maxi(from - 1, 0)], points[mini(from + 2, points.size() - 1)], spot - from)


static func _follow_number(numbers: Array[float], along: float) -> float:
	var spot := clampf(along, 0.0, 1.0) * (numbers.size() - 1)
	var from := mini(int(spot), numbers.size() - 2)
	return lerpf(numbers[from], numbers[from + 1], smoothstep(0.0, 1.0, spot - from))
