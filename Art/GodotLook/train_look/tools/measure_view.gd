extends Node
## Measures how much of the deck the smoke and steam hide. It draws only the effects, once on black and once on white:
## the difference is how much light still comes through. Run measure_view.tscn at 20 fixed frames a second with: -- out.csv [scene] [live|still] [turns, such as 0,45]
const DECK_Y := 5.4
const NEAR_RADIUS_M := 8.0
## Name, distance from the hero in metres, degrees down, vertical field of view.
const CAMERAS := [["game 25 m", 25.0, 50.0, 36.0], ["steep 25 m", 25.0, 60.0, 36.0], ["far 55 m", 55.0, 50.0, 36.0], ["close 12 m", 12.0, 45.0, 50.0], ["low 8 m", 8.0, 22.0, 60.0]]
## Degrees round the train. 0 looks at the side in the concept art, 90 looks back along the train from in front of it.
const TURNS := [0, 45, 90, 135, 180, 225, 270, 315]
var env := Environment.new()
var cam := Camera3D.new()

func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var s: Node = load("res://train_look/scenes/%s.tscn" % (a[1] if a.size() > 1 else "day_sand")).instantiate()
	for n in s.get_children():
		if n.name != "Effects": n.free()
	env.background_mode = Environment.BG_COLOR
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	var we := WorldEnvironment.new(); we.environment = env
	add_child(we); add_child(s); add_child(cam); cam.make_current()
	get_viewport().scaling_3d_scale = 1.0
	for i in 200: await get_tree().process_frame
	var out := FileAccess.open(a[0], FileAccess.WRITE)
	out.store_line("camera,turn,x,z,hero,near")
	var hero := Node3D.new()
	if a.size() > 2 and a[2] == "live": hero.add_to_group("heroes"); add_child(hero)
	var turns: Array = TURNS if a.size() < 4 else Array(a[3].split(",")).map(func(t): return int(t))
	for turn in turns:
		var turned := true
		for c in CAMERAS:
			for z in range(-6, 33, 6):
				for x in [-3.5, 3.5]:
					var at := Vector3(x, DECK_Y, z)
					var yaw := deg_to_rad(turn); var down := deg_to_rad(c[2])
					hero.global_position = at
					cam.fov = c[3]
					cam.global_position = at + Vector3(cos(yaw) * cos(down), sin(down), -sin(yaw) * cos(down)) * c[1]
					cam.look_at(at)
					# Let the fade settle, and after a turn also let the old smoke blow away.
					for i in ((90 if turned else 10) if a.size() > 2 and a[2] == "live" else 1): await get_tree().process_frame
					turned = false
					var b := await grab(Color.BLACK)
					var w := await grab(Color.WHITE)
					out.store_line("%s,%d,%.1f,%d,%.3f,%.3f" % [c[0], turn, x, z, body(b, w, at), around(b, w, at)])
	await b_save(a[0])
	out.close()
	get_tree().quit()

func grab(c: Color) -> Image:
	env.background_color = c
	await get_tree().process_frame
	await RenderingServer.frame_post_draw
	return get_viewport().get_texture().get_image()

## Share of light that still comes through at a point in the world, or -1 when it is off the screen.
func through(b: Image, w: Image, at: Vector3) -> float:
	if cam.is_position_behind(at): return -1.0
	var p := cam.unproject_position(at) * Vector2(b.get_size()) / get_viewport().get_visible_rect().size
	if p.x < 0 or p.y < 0 or p.x >= b.get_width() or p.y >= b.get_height(): return -1.0
	return clampf(w.get_pixelv(p).srgb_to_linear().g - b.get_pixelv(p).srgb_to_linear().g, 0.0, 1.0)

func body(b: Image, w: Image, at: Vector3) -> float:
	var t := 0.0
	for h in [0.1, 0.5, 0.9, 1.3, 1.7]: t += through(b, w, at + Vector3.UP * h)
	return t / 5.0

## Share of the deck within reach of the hero where at least half of the light comes through.
func around(b: Image, w: Image, at: Vector3) -> float:
	var n := 0; var ok := 0
	for x in range(-4, 5):
		for z in range(int(-NEAR_RADIUS_M), int(NEAR_RADIUS_M) + 1):
			var q := Vector3(x, DECK_Y + 0.9, at.z + z)
			if q.distance_to(at) > NEAR_RADIUS_M: continue
			var t := through(b, w, q)
			if t < 0.0: continue
			n += 1
			if t > 0.5: ok += 1
	return float(ok) / maxi(n, 1)

func b_save(path: String) -> void:
	(await grab(Color.WHITE)).save_png(path + ".png")
