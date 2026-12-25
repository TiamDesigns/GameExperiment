class_name NTBattleCamera
extends Camera3D
## Films the battle. Each moment has a named shot in data/BattleCamera.json, placed from the fighters, so it works in any arena.

## Off keeps one wide view for the whole fight, for people who get motion sick.
var moves := true
## Off stops the camera shaking on hits.
var shakes := true

var _data: Dictionary
var _shot := ""
var _a: Node3D
var _b: Node3D
var _party: Array[NTBattleActor] = []
var _foes: Array[NTBattleActor] = []
var _party_mark: Node3D
var _foe_mark: Node3D
var _side := 1.0
var _time := 0.0
var _from := {}
var _now := {"eye": Vector3.ZERO, "look": Vector3.FORWARD, "fov": 42.0}
var _shake := 0.0
var _hit_seed := 0.0

## party_mark and foe_mark stand in the middle of each side. The steady view uses them.
func setup(data: Dictionary, party: Array[NTBattleActor], foes: Array[NTBattleActor], party_mark: Node3D, foe_mark: Node3D) -> void:
	_party_mark = party_mark
	_foe_mark = foe_mark
	_data = data
	_party = party
	_foes = foes
	near = 0.1
	far = 600.0
	_shot = ""
	if attributes == null:
		attributes = CameraAttributesPractical.new()

## Goes to a shot that looks from a toward b. Both must stay alive while the shot is up.
## If one of them is about to run somewhere, give runner and the global place it runs to, so the view suits the moment it arrives.
func show_shot(shot: String, a: Node3D, b: Node3D, runner: Node3D = null, runs_to := Vector3.ZERO) -> void:
	if not moves:
		shot = "steady"
		a = _party_mark
		b = _foe_mark
	if shot == _shot and a == _a and b == _b:
		return
	_from = _now.duplicate()
	_shot = shot
	_a = a
	_b = b
	_time = 0.0
	if runner:
		var before := runner.global_position
		runner.global_position = runs_to
		_side = _best_side(shot, a, b)
		runner.global_position = before
	else:
		_side = _best_side(shot, a, b)
	_step(0.0)

func shake(strength := 1.0) -> void:
	if shakes and moves:
		_shake = strength
		_hit_seed += 7.3

## Tries both shoulders and a few places between them, and returns the one that shows the fight best.
func _best_side(shot: String, a: Node3D, b: Node3D) -> float:
	var best := 1.0
	var least := INF
	for side: float in [1.0, -1.0, 0.7, -0.7, 0.4, -0.4, 1.4, -1.4]:
		# The usual place, over the right shoulder, wins ties.
		var cost := absf(side - 1.0) * 0.1
		var at := place(shot, a, b, side)
		for f in _foes:
			if not f.is_down:
				cost += (1.0 - (share_seen(at.eye, f) if _in_frame(at, f) else 0.0)) * (4.0 if f == b else 1.0)
		if a is NTBattleActor:
			cost += (1.0 - share_seen(at.eye, a)) * 2.0
		# Too close to a fighter is as bad as hiding one. This happens where a railing holds the camera in.
		for f: NTBattleActor in _foes + _party:
			if not f.is_down:
				cost += clampf(1.6 - at.eye.distance_to(f.global_position + Vector3.UP * minf(at.eye.y - f.global_position.y, f.height)), 0.0, 1.0) * 2.0
		if _crowded(at.eye):
			cost += 1.5
		if cost < least:
			least = cost
			best = side
	return best

## True when a fighter's head and middle would be inside the picture from a camera place.
func _in_frame(at: Dictionary, f: NTBattleActor) -> bool:
	var view := Transform3D(Basis.looking_at(at.look - at.eye), at.eye).affine_inverse()
	var up := tan(deg_to_rad(at.fov * 0.5)) * 0.96
	var screen := get_viewport().get_visible_rect().size
	for share: float in [0.5, 0.95]:
		var p := view * (f.global_position + Vector3.UP * f.height * share)
		if p.z >= 0.0 or absf(p.y) > -p.z * up or absf(p.x) > -p.z * up * screen.x / screen.y:
			return false
	return true

## True when scenery is right in front of the lens, where it would fill the picture.
func _crowded(eye: Vector3) -> bool:
	var ball := SphereShape3D.new()
	ball.radius = 0.9
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = ball
	q.transform = Transform3D(Basis.IDENTITY, eye)
	return not get_world_3d().direct_space_state.intersect_shape(q, 1).is_empty()

func shot_name() -> String:
	return _shot

func _process(delta: float) -> void:
	if _shot != "" and is_instance_valid(_a) and is_instance_valid(_b):
		_step(delta)

func _step(delta: float) -> void:
	_time += delta
	var s: Dictionary = _data.shots[_shot]
	var want := place(_shot, _a, _b, _side, _time)
	var t := 1.0 if s.blend <= 0.0 or _from.is_empty() else clampf(_time / s.blend, 0.0, 1.0)
	t = t * t * (3.0 - 2.0 * t)
	if t >= 1.0:
		_now = want
	else:
		_now = {"eye": (_from.eye as Vector3).lerp(want.eye, t), "look": (_from.look as Vector3).lerp(want.look, t), "fov": lerpf(_from.fov, want.fov, t)}
	_now.eye = _keep_off(_now.eye)
	_shake = maxf(0.0, _shake - delta * 4.0)
	var jolt := Vector3(sin(_time * 71.0 + _hit_seed), sin(_time * 93.0 + _hit_seed * 2.0), 0.0) * _shake * _shake * float(_data.shake_metres)
	fov = _now.fov
	look_at_from_position(_now.eye, _now.look)
	global_position += global_basis * jolt
	var lens: CameraAttributesPractical = attributes
	lens.dof_blur_far_enabled = s.blur > 0.0
	lens.dof_blur_far_distance = (_now.eye as Vector3).distance_to(_b.global_position) + s.blur
	lens.dof_blur_far_transition = 14.0
	lens.dof_blur_amount = 0.045

## Works out where a shot puts the camera, without moving it. side is 1 for the right shoulder and -1 for the left.
func place(shot: String, a: Node3D, b: Node3D, side: float, seconds := 0.0) -> Dictionary:
	var s: Dictionary = _data.shots[shot]
	var from := a.global_position
	var to := b.global_position
	var ahead := to - from
	ahead.y = 0.0
	ahead = ahead.normalized() if ahead.length() > 0.05 else -a.global_basis.z
	if s.has("orbit"):
		ahead = ahead.rotated(Vector3.UP, deg_to_rad(s.orbit * seconds))
	var right := ahead.cross(Vector3.UP)
	# Big fighters get more room.
	var tall := maxf(1.0, maxf(_tall(a), _tall(b) * 0.72) / 1.8)
	var look: Vector3 = from.lerp(to, s.look) + Vector3.UP * s.look_up * tall
	var sway: float = s.drift * (1.0 - exp(-seconds * 0.5)) * 2.0
	var eye: Vector3 = from - ahead * s.back * tall + right * side * (s.side * tall + sway) + Vector3.UP * s.up * lerpf(1.0, tall, 0.5)
	return {"eye": _clear(from.lerp(to, minf(s.look, 0.3)) + Vector3.UP * 1.4, eye), "look": look, "fov": float(s.fov)}

func _tall(n: Node3D) -> float:
	return (n as NTBattleActor).height if n is NTBattleActor else 1.8

## Pulls the camera in when part of the train or town is in the way.
func _clear(anchor: Vector3, eye: Vector3) -> Vector3:
	if not is_inside_tree() or eye.distance_to(anchor) > 12.0:
		return eye
	# First at knee height, so the camera stays inside railings and doesn't film through them.
	var knee := Vector3(anchor.x, anchor.y - 0.7, anchor.z)
	var share := _free_share(knee, Vector3(eye.x, knee.y, eye.z))
	eye = Vector3(lerpf(anchor.x, eye.x, share), eye.y, lerpf(anchor.z, eye.z, share))
	return anchor.lerp(eye, _free_share(anchor, eye))

## How far a ball can move from one point to another before it touches scenery, from 0 to 1.
func _free_share(from: Vector3, to: Vector3) -> float:
	var ball := SphereShape3D.new()
	ball.radius = _data.clear_radius
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = ball
	q.transform = Transform3D(Basis.IDENTITY, from)
	q.motion = to - from
	return get_world_3d().direct_space_state.cast_motion(q)[0]

## Moves the camera sideways out of any fighter it would pass through.
func _keep_off(eye: Vector3) -> Vector3:
	# Moving out of one fighter can end inside the next, so it goes round twice.
	for f: NTBattleActor in _foes + _party + _foes + _party:
		var gap := Vector3(eye.x - f.global_position.x, 0, eye.z - f.global_position.z)
		var room: float = f.width * 0.5 + _data.body_gap
		if f.is_down or eye.y > f.head().y + 0.4 or gap.length() >= room:
			continue
		var out := gap.normalized() if gap.length() > 0.01 else global_basis.x
		eye += out * (room - gap.length())
	return eye

## How much of a fighter shows from a place, from 0 to 1. It tries nine points on the body.
func share_seen(eye: Vector3, who: NTBattleActor) -> float:
	var right := (who.global_position - eye).cross(Vector3.UP).normalized()
	var seen := 0
	for up: float in [0.25, 0.55, 0.85]:
		for across: float in [-0.3, 0.0, 0.3]:
			var p := who.global_position + Vector3.UP * who.height * up + right * who.width * across
			if not _blocked(eye, p, who):
				seen += 1
	return seen / 9.0

func _blocked(eye: Vector3, p: Vector3, who: NTBattleActor) -> bool:
	for f: NTBattleActor in _foes + _party:
		if f == who or f.is_down:
			continue
		var foot := f.global_position
		var near_points := Geometry3D.get_closest_points_between_segments(eye, p, foot, foot + Vector3.UP * f.height * 0.95)
		if near_points[0].distance_to(near_points[1]) < f.width * 0.36:
			return true
	var ray := PhysicsRayQueryParameters3D.create(eye, p)
	return not get_world_3d().direct_space_state.intersect_ray(ray).is_empty()
