extends Node3D
## Drives the train into town: it cruises in, brakes to a stop at the platform, then the doors open, the ramps drop and the platform's bridge folds down onto the deck.
## Position depends only on time, so a recording is the same on every computer. Space starts it again and puts a walking hero back at the start. Until the ramps are down, invisible barriers keep heroes off the line. F turns the film cameras on and off.
## Record: godot --path . --write-movie out.avi --fixed-fps 30 res://train_look/scenes/town_arrival.tscn -- film

## How far up the line the train starts, in metres.
@export var start_distance_m := 180.0
@export var cruise_speed_mps := 12.0
## Higher stops harder. 1 is about what a gentle passenger stop feels like.
@export var braking_mps2 := 1.0
## Off leaves the camera free to fly.
@export var film := true
## The recording ends here, in seconds.
@export var film_length := 36.0
const WHEEL_RADIUS := 0.47
const RAMP_UP := deg_to_rad(82.0)
const RAMP_DOWN := deg_to_rad(-36.0)
## Seconds after the stop when the doors begin to move, and how long they take.
const DOORS_AFTER := 0.8
const RAMP_TIME := 1.8

var _t := 0.0
var _movers: Array = []
var _wheels: Array = []
var _ramps: Array = []
var _doors: Array = []
## The bridge stands upright at the platform's edge until the train has stopped.
const BRIDGE_UP := deg_to_rad(88.0)
const BRIDGE_DOWN := deg_to_rad(4.0)
var _bridges: Array = []
var _barrier: StaticBody3D
var _wisps: ShaderMaterial
var _camera: Camera3D
var _quit := false

func _ready() -> void:
	_quit = "film" in OS.get_cmdline_user_args()
	_light_furnace()
	for n in ["Train", "SpiritAura", "Effects", "Headlamp"]: _movers.append(get_node(n))
	_camera = $ArtCamera
	_bridges = get_node("Town/Bridges").get_children()
	_barrier = get_node("Walking/LineBarrier")
	_wisps = $SpiritAura/Wisps0.material_override
	for car in $Train/NightTrain.get_children():
		for n in car.get_children():
			if n.name.begins_with("Train_Wheelset"): _wheels.append([n, n.basis])
			elif n.name.begins_with("Carriage_Ramp"):
				# The platform is level with the deck, so the car beside it keeps its town-side ramp up.
				if not (car.name == "Car3" and n.position.x < 0.0): _ramps.append([n, signf(n.position.x)])
				else: _set_ramp(n, -1.0, 0.0)
			elif n.name.begins_with("Carriage_Door"): _doors.append([n, signf(n.position.z), car.name == "Car3" and n.position.x < 0.0])
	_apply()

## Puts the live fire in the engine's pit. A scene that build_town.gd wrote after 2026-12-28 already has one.
func _light_furnace() -> void:
	if has_node("Train/Furnace"): return
	var fire := NTFurnaceFire.new()
	fire.name = "Furnace"
	fire.position = Vector3(0.0, 2.8, 0.3)
	fire.painters.append($Train)
	fire.spirit_light = $SpiritAura
	fire.has_test_key = true
	$Train.add_child(fire)

## Seconds until the train stands still.
func stop_time() -> float:
	var brake := cruise_speed_mps / braking_mps2
	return (start_distance_m - 0.5 * cruise_speed_mps * brake) / cruise_speed_mps + brake

## Metres left to the stopping point, and the speed, at time t.
func motion(t: float) -> Vector2:
	var brake := cruise_speed_mps / braking_mps2
	var cruise := stop_time() - brake
	if t < cruise: return Vector2(start_distance_m - cruise_speed_mps * t, cruise_speed_mps)
	var left := maxf(stop_time() - t, 0.0)
	return Vector2(0.5 * braking_mps2 * left * left, braking_mps2 * left)

func _process(delta: float) -> void:
	_t += delta
	_apply()
	if _quit and _t >= film_length: get_tree().quit()

func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_RIGHT: film = false
	if e is InputEventKey and e.pressed and not e.echo:
		if e.physical_keycode == KEY_SPACE:
			_t = 0.0
			for h in get_tree().get_nodes_in_group("heroes"):
				if h is NTWalker: h.back_to_start()
		elif e.physical_keycode == KEY_F: film = not film
		elif e.physical_keycode in [KEY_R, KEY_G]: film = false

func _apply() -> void:
	var m := motion(_t)
	for n: Node3D in _movers: n.position.z = m.x
	# Rolling towards -z turns the top of each wheel forward.
	var angle := fposmod(-(start_distance_m - m.x) / WHEEL_RADIUS, TAU)
	for w in _wheels: w[0].basis = Basis(Vector3.RIGHT, angle) * w[1]
	_wisps.set_shader_parameter("drag", m.y / cruise_speed_mps)
	var open := (_t - stop_time() - DOORS_AFTER) / RAMP_TIME
	for d in _doors: d[0].position.z = d[1] * lerpf(0.8, 2.08, 0.0 if d[2] else smoothstep(0.0, 1.0, open))
	# A small bounce when the ramp lands.
	var fall := clampf(open - 0.5, 0.0, 1.0)
	var k := fall * fall
	if open > 1.5: k = 1.0 - 0.06 * absf(sin((open - 1.5) * 9.0)) * exp(-(open - 1.5) * 5.0)
	for r in _ramps: _set_ramp(r[0], r[1], k)
	for b in _bridges: _set_bridge(b, k)
	var closed := open < 1.5
	if (_barrier.collision_layer != 0) != closed: _barrier.collision_layer = 1 if closed else 0
	if film: _shoot(_t)

## The bridge's own +z points away from its hinge, and is turned towards the train.
func _set_bridge(n: Node3D, k: float) -> void:
	n.basis = Basis(Vector3.UP, PI / 2.0) * Basis(Vector3.RIGHT, -lerpf(BRIDGE_UP, BRIDGE_DOWN, k))

## side is -1 on the town side. The ramp's own -x points away from its hinge.
func _set_ramp(n: Node3D, side: float, k: float) -> void:
	var a := lerpf(RAMP_UP, RAMP_DOWN, k)
	var out := Vector3(side * cos(a), sin(a), 0.0)
	var x := -out
	var z := Vector3(0, 0, -side)
	n.basis = Basis(x, z.cross(x), z)

## Start and end in seconds, camera from and to, target from and to, field of view.
## Each shot shows one reason for the plan. See the report.
const SHOTS := [
	[0.0, 5.0, Vector3(-110, 55, -10), Vector3(-100, 47, 0), Vector3(-22, 0, 48), Vector3(-20, 0, 46), 40.0],
	[5.0, 9.6, Vector3(17.5, 4.2, 66), Vector3(17.0, 5.2, 62), Vector3(0, 6.5, 100), Vector3(-1, 5.0, 70), 46.0],
	[9.6, 14.6, Vector3(-25.5, 4.6, 62), Vector3(-23.5, 4.2, 57), Vector3(-7, 4.6, 36), Vector3(-8, 4.4, 30), 46.0],
	[14.6, 22.2, Vector3(29.8, 14.0, -40), Vector3(31.0, 21.0, -37), Vector3(0.0, 3.0, -4), Vector3(-6.0, 2.5, 8), 34.0],
	[22.2, 26.0, Vector3(-14.6, 2.6, 42.6), Vector3(-14.9, 3.4, 44.0), Vector3(-7.4, 2.2, 51.0), Vector3(-7.4, 2.4, 52.5), 48.0],
	[26.0, 30.2, Vector3(-27.4, 6.2, 33.6), Vector3(-33.4, 5.2, 33.6), Vector3(-76, 8.4, 33.6), Vector3(-76, 8.4, 33.6), 46.0],
	[30.2, 99.0, Vector3(33, 25, -30), Vector3(48, 52, -46), Vector3(-6, 2.0, 12), Vector3(-26, 0, 30), 38.0],
]

func _shoot(t: float) -> void:
	for s in SHOTS:
		if t < s[1]:
			var end: float = minf(s[1], film_length)
			var k := smoothstep(0.0, 1.0, clampf((t - s[0]) / (end - s[0]), 0.0, 1.0))
			_camera.fov = s[6]
			_camera.look_at_from_position(s[2].lerp(s[3], k), s[4].lerp(s[5], k))
			return
