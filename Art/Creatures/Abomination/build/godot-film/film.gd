extends Node3D
var cam: Camera3D; var sun; var e; var gm
func _ready():
	var env = WorldEnvironment.new(); e = Environment.new()
	e.background_mode = Environment.BG_COLOR; e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment = e; add_child(env)
	sun = DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-50, 35, 0); sun.shadow_enabled = true; add_child(sun)
	var g = MeshInstance3D.new(); g.mesh = PlaneMesh.new(); g.mesh.size = Vector2(80, 80); gm = StandardMaterial3D.new(); g.material_override = gm; add_child(g)
	cam = Camera3D.new(); add_child(cam); cam.keep_aspect = Camera3D.KEEP_WIDTH
	add_child(load("res://SK_Abomination_Haze.tscn").instantiate())
	var mode = OS.get_cmdline_user_args()[0] if OS.get_cmdline_user_args().size() else "night"
	if mode == "night":
		e.background_color = Color("#161a26"); gm.albedo_color = Color("#262b38"); sun.light_energy = .55; e.ambient_light_energy = .45; e.ambient_light_color = Color("#a9b8e8")
	else:
		e.background_color = Color("#cdbf9f"); gm.albedo_color = Color("#8d7657"); sun.light_energy = .75; e.ambient_light_energy = .35; e.ambient_light_color = Color.WHITE
	cam.fov = 42
	if mode == "game" :
		var a = deg_to_rad(50.0); var y = deg_to_rad(30.0); cam.fov = 20
		var h = MeshInstance3D.new(); h.mesh = CapsuleMesh.new(); h.mesh.height = 1.8; h.mesh.radius = .3; h.position = Vector3(-1.7, .9, .3); var hm = StandardMaterial3D.new(); hm.albedo_color = Color("#466eaa"); h.material_override = hm; add_child(h)
		cam.look_at_from_position(Vector3(0, .8, 0) + Vector3(sin(y) * cos(a), sin(a), cos(y) * cos(a)) * 25, Vector3(0, .8, 0))
	else: cam.look_at_from_position(Vector3(2.7, 1.7, 4.9), Vector3(0, .95, 0))
