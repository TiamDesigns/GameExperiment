extends Node3D
# Plays the delivered idle in Godot for the preview film, and measures foot slip on the way.
var c: Camera3D
var t := 0.0
var s: Skeleton3D
var first := {}
var slip := 0.0
func _ready():
	var m = load("res://SK_ShellBehemoth.glb").instantiate(); add_child(m)
	var e = WorldEnvironment.new(); e.environment = Environment.new(); e.environment.background_mode = Environment.BG_COLOR; e.environment.background_color = Color(.80, .76, .69)
	e.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.environment.ambient_light_color = Color(.86, .9, 1); e.environment.ambient_light_energy = .5; add_child(e)
	var l = DirectionalLight3D.new(); l.rotation_degrees = Vector3(-50, -30, 0); l.light_energy = 1.0; l.shadow_enabled = true; l.directional_shadow_max_distance = 40; add_child(l)
	var g = MeshInstance3D.new(); g.mesh = PlaneMesh.new(); g.mesh.size = Vector2(80, 80); g.position.y = -.03; var mt = StandardMaterial3D.new(); mt.albedo_color = Color(.60, .53, .43); mt.roughness = 1; g.material_override = mt; add_child(g)
	c = Camera3D.new(); add_child(c); c.fov = 36; c.current = true
	s = m.find_children("*", "Skeleton3D", true, false)[0]
	var p: AnimationPlayer = m.find_children("*", "AnimationPlayer", true, false)[0]
	for n in p.get_animation_list(): print("clip ", n, " length ", p.get_animation(n).length, " loop ", p.get_animation(n).loop_mode, " tracks ", p.get_animation(n).get_track_count())
	print("bones ", s.get_bone_count()); p.play(p.get_animation_list()[0]); view()
func view():
	var k = int(t / 6.0)
	if k == 0: c.look_at_from_position(Vector3(4.1, 2.7, 6.4), Vector3(0, 1.0, .35))
	elif k == 1: c.look_at_from_position(Vector3(8.2, 1.7, .6), Vector3(0, 1.0, .1))
	else: c.look_at_from_position(Vector3(1.6, 2.0, 6.2), Vector3(.4, .85, .9))
func _process(d):
	t += d; view()
	for n in ["front", "mid", "rear"]:
		for q in ["_L", "_R", ".L", ".R"]:
			var i = s.find_bone("foot_" + n + q)
			if i < 0: continue
			var o = s.get_bone_global_pose(i).origin
			if not first.has(i): first[i] = o
			slip = max(slip, o.distance_to(first[i]))
	if t >= 18.0: print("feet followed ", first.size(), " slip m ", slip); get_tree().quit()
