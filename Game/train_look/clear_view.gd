extends Node3D
## Keeps smoke and steam from hiding the heroes. Put it on the node that holds the smoke and steam emitters, which moves with the train.
##
## With no hero in the level the smoke looks like the concept art. As soon as there is one:
## - the wind carries smoke and steam off the deck, to the side facing away from the camera;
## - the puffs get smaller and thinner;
## - a plume that still comes between the camera and a hero fades until the hero is clear again.

## Every node in this group is kept in view. Add each hero to it.
@export var hero_group := &"heroes"
## Off shows the smoke as in the concept art, even with heroes about.
@export var enabled := true
## How solid smoke is while playing. Lower is easier to see through.
@export_range(0.0, 1.0) var play_opacity := 0.55
## How solid a plume is while it covers a hero. Lower shows the hero better.
@export_range(0.0, 1.0) var covered_opacity := 0.04
## Size of the puffs while playing. Higher makes thicker plumes.
@export_range(0.2, 1.5) var play_size := 0.65
## How far the plumes lean over in the wind while playing, in degrees. Higher clears the deck sooner.
@export_range(0.0, 85.0) var play_lean_degrees := 40.0
## How fast a plume fades out and back. Higher is quicker.
@export_range(0.5, 20.0) var fade_speed := 6.0

## Rough path of a plume in its own space at 60 steps a second: speed up, speed along the wind, push along the wind, widest radius and life in seconds.
const PATHS := {"Smoke": [2.2, 1.4, 0.8, 3.2, 3.4], "Steam": [2.0, 1.2, 0.4, 1.6, 2.4]}
var _side := -1.0
var _start := {}

func _ready() -> void:
	for e in get_children():
		if _kind(e) != "": _start[e] = {"scale": e.scale, "basis": e.basis.orthonormalized(), "opacity": 1.0}

func _kind(e: Node) -> String:
	if not e.is_class("EffekseerEmitter3D"): return ""
	for k in PATHS:
		if k in e.effect.resource_path: return k
	return ""

func _process(delta: float) -> void:
	var cam := get_viewport().get_camera_3d()
	if cam == null: return
	var heroes: Array = []
	if enabled: heroes = get_tree().get_nodes_in_group(hero_group)
	var playing := not heroes.is_empty()
	# The camera's view across the train picks the side. The gap in the middle stops it flipping back and forth.
	var across := (global_basis.inverse() * -cam.global_basis.z).x
	if absf(across) > 0.2: _side = signf(across)
	for e in _start:
		var s: Dictionary = _start[e]
		var want := 1.0
		if playing:
			var wind := Vector3(_side, 0.0, 0.35).normalized()
			e.basis = Basis(Vector3.UP, atan2(wind.x, wind.z)) * Basis(Vector3.RIGHT, deg_to_rad(play_lean_degrees))
			e.scale = s.scale * play_size
			want = lerpf(play_opacity, covered_opacity, _cover(e, cam, heroes))
		else:
			e.basis = s.basis
			e.scale = s.scale
		s.opacity = lerpf(s.opacity, want, 1.0 - exp(-fade_speed * delta))
		e.color = Color(1, 1, 1, s.opacity)

## 0 when the plume is clear of every hero on the screen, 1 when it covers one.
func _cover(e: Node3D, cam: Camera3D, heroes: Array) -> float:
	var p: Array = PATHS[_kind(e)]
	var size: float = e.scale.x
	var most := 0.0
	for i in 9:
		var t: float = p[4] * i / 8.0
		var at := e.global_transform * Vector3(0.0, p[0] * t, p[1] * t + 0.5 * p[2] * t * t)
		var radius: float = lerpf(0.25, 1.0, i / 8.0) * p[3] * size
		for h in heroes:
			var chest: Vector3 = h.global_position + Vector3.UP * 0.9
			var gap := at.distance_to(Geometry3D.get_closest_point_to_segment(at, chest, cam.global_position))
			most = maxf(most, 1.0 - smoothstep(radius + 0.6, radius + 1.8, gap))
	return most
