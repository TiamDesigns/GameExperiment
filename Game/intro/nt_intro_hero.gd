class_name NTIntroHero
extends Node3D
## One hero in the row, which faces +Z. It steps out of the dark when it is looked at, and forward when it is called.

const FIGURE: Shader = preload("res://intro/shaders/intro_figure.gdshader")
## How far a hero comes forward, in meters.
const CALLED_STEP := 1.75
const TAKEN_STEP := 0.7
const TURN_AWAY_SECONDS := 1.4

## What the hero is doing now. The screen sets these.
var is_looked_at := false
var is_called := false
var is_taken := false
## Somebody else is in front, so this one stands back in the dark.
var is_behind := false

var hero := ""
var is_stand_in := true

var _home := Vector3.ZERO
var _paints: Array[ShaderMaterial] = []
var _light := OmniLight3D.new()
var _step := 0.0
var _highlight := 0.0
var _lit := 1.0
var _boarding := 0.0
var _is_boarding := false
var _time := 0.0
var _body := Node3D.new()


func setup(new_hero: String, home: Vector3) -> void:
	hero = new_hero
	_home = home
	position = home
	name = hero.capitalize()
	_time = home.x * 1.7
	add_child(_body)
	var accent := NTIntroSettings.get_accent(hero)
	var model := NTIntroSettings.load_hero_model(hero)
	is_stand_in = model == null
	if is_stand_in:
		var figure := MeshInstance3D.new()
		figure.mesh = NTHeroStandIn.make(hero)
		figure.material_override = _make_paint(accent, null)
		_body.add_child(figure)
	else:
		_body.add_child(model.instantiate())
		for part: MeshInstance3D in _body.find_children("*", "MeshInstance3D", true, false):
			for surface in part.mesh.get_surface_count():
				var old := part.get_active_material(surface)
				var picture := (old as BaseMaterial3D).albedo_texture if old is BaseMaterial3D else null
				if picture != null:
					part.set_surface_override_material(surface, _make_paint(accent, picture))
	_light.light_color = accent.lerp(Color(1.0, 0.78, 0.5), 0.6)
	_light.omni_range = 4.5
	_light.position = Vector3(-0.7, 2.5, 1.5)
	_light.light_energy = 0.0
	add_child(_light)


## Turns around and walks back to the train.
func board() -> void:
	_is_boarding = true


## Returns the space the hero takes up, for the mouse. It is in world space.
func get_space() -> AABB:
	return AABB(global_position + Vector3(-0.7, 0.0, -0.4), Vector3(1.4, 2.15, 0.8))


func _process(delta: float) -> void:
	_time += delta
	var smooth := 1.0 - exp(-5.0 * delta)
	var step := CALLED_STEP if is_called else TAKEN_STEP if is_taken else 0.0
	_step = lerpf(_step, step, smooth)
	_highlight = lerpf(_highlight, 1.0 if is_looked_at or is_called else 0.0, smooth)
	_lit = lerpf(_lit, 0.30 if is_behind and not is_called else 1.1 if is_called or is_looked_at or is_taken else 0.68, smooth)
	if _is_boarding:
		_boarding = minf(_boarding + delta, 60.0)
		_body.rotation.y = smoothstep(0.0, TURN_AWAY_SECONDS, _boarding) * PI
	position = _home + Vector3(0.0, 0.0, _step - maxf(_boarding - TURN_AWAY_SECONDS * 0.6, 0.0) * 1.2)
	# Breathing keeps the row alive.
	_body.scale.y = 1.0 + sin(_time * 1.6) * 0.006
	_light.light_energy = _highlight * 0.8
	for paint in _paints:
		paint.set_shader_parameter("highlight", _highlight)
		paint.set_shader_parameter("lit", _lit)


func _make_paint(accent: Color, picture: Texture2D) -> ShaderMaterial:
	var paint := ShaderMaterial.new()
	paint.shader = FIGURE
	paint.set_shader_parameter("accent", accent)
	if picture != null:
		paint.set_shader_parameter("albedo_tex", picture)
		paint.set_shader_parameter("has_picture", true)
	_paints.append(paint)
	return paint
