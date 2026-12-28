extends SceneTree
# Writes SK_Abomination_Haze.tscn: the model playing its idle, with haze that sinks from the cloak, circles the body and lies on the ground.
# Run: godot --headless --path . -s build_scene.gd

func curve(points: Array) -> CurveTexture:
	var c := Curve.new()
	for p in points: c.add_point(p)
	var t := CurveTexture.new(); t.curve = c; return t

func ramp(color: Color, stops: Array) -> GradientTexture1D:
	var g := Gradient.new(); var o := PackedFloat32Array(); var k := PackedColorArray()
	for s in stops: o.append(s.x); k.append(Color(color, s.y))
	g.offsets = o; g.colors = k
	var t := GradientTexture1D.new(); t.gradient = g; return t

func puff(size: float) -> QuadMesh:
	var m := StandardMaterial3D.new()
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.albedo_texture = load("res://T_Haze.png")
	m.vertex_color_use_as_albedo = true
	m.roughness = 1.0
	m.metallic_specular = 0.0
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	m.billboard_keep_scale = true
	m.particles_anim_h_frames = 2
	m.particles_anim_v_frames = 2
	m.particles_anim_loop = false
	m.proximity_fade_enabled = true      # no hard line where a puff meets the ground or the body
	m.proximity_fade_distance = 0.35
	var q := QuadMesh.new(); q.size = Vector2(size, size); q.material = m; return q

func emitter(label: String, amount: int, life: float, size: float) -> GPUParticles3D:
	var p := GPUParticles3D.new(); p.name = label
	p.amount = amount; p.lifetime = life; p.preprocess = life; p.fixed_fps = 30
	p.draw_pass_1 = puff(size); p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	p.local_coords = false               # haze stays behind when the creature moves
	p.visibility_aabb = AABB(Vector3(-4, -2.5, -4), Vector3(8, 6, 8))
	var m := ParticleProcessMaterial.new(); p.process_material = m
	m.anim_offset_min = 0.0; m.anim_offset_max = 1.0
	m.angle_min = -180; m.angle_max = 180; m.angular_velocity_min = -14; m.angular_velocity_max = 14
	m.scale_curve = curve([Vector2(0, 0.45), Vector2(0.5, 0.85), Vector2(1, 1)])
	m.turbulence_enabled = true; m.turbulence_noise_strength = 0.6; m.turbulence_noise_scale = 2.2; m.turbulence_noise_speed = Vector3(0, -0.25, 0)
	m.turbulence_influence_min = 0.03; m.turbulence_influence_max = 0.08
	return p

func _init():
	var root := Node3D.new(); root.name = "Abomination"
	var model = load("res://SK_Abomination.glb").instantiate(PackedScene.GEN_EDIT_STATE_INSTANCE); model.name = "Model"; root.add_child(model)
	var player: AnimationPlayer = model.find_children("*", "AnimationPlayer")[0]
	for a in player.get_animation_list(): print("animation ", a, " length ", player.get_animation(a).length, " loop ", player.get_animation(a).loop_mode, " tracks ", player.get_animation(a).get_track_count())
	player.autoplay = player.get_animation_list()[0]
	var green := Color(0.50, 0.66, 0.55)

	# 1. Sinks off the shoulders and cloak
	var fall := emitter("HazeFalling", 40, 4.6, 0.85); fall.position = Vector3(0, 1.42, 0.25)
	var m: ParticleProcessMaterial = fall.process_material
	m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX; m.emission_box_extents = Vector3(0.55, 0.16, 0.65)
	m.direction = Vector3(0, -1, 0); m.spread = 35; m.initial_velocity_min = 0.08; m.initial_velocity_max = 0.22
	m.gravity = Vector3(0, -0.13, 0); m.damping_min = 0.02; m.damping_max = 0.05
	m.scale_min = 0.6; m.scale_max = 1.15
	m.color_ramp = ramp(green, [Vector2(0, 0), Vector2(0.15, 0.5), Vector2(0.6, 0.34), Vector2(1, 0)])
	root.add_child(fall)

	# 2. Two sources circle the body and leave a sinking spiral behind them
	var orbit := Node3D.new(); orbit.name = "Orbit"; orbit.position = Vector3(0, 1.25, 0.3); root.add_child(orbit)
	for i in 2:
		var s := emitter("HazeCircling%d" % (i + 1), 30, 3.2, 0.55)
		s.position = Vector3(1.0 if i == 0 else -1.0, 0.12 if i == 0 else -0.25, 0)
		m = s.process_material
		m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE; m.emission_sphere_radius = 0.07
		m.direction = Vector3(0, -1, 0); m.spread = 20; m.initial_velocity_min = 0.03; m.initial_velocity_max = 0.1
		m.gravity = Vector3(0, -0.14, 0)
		m.scale_min = 0.55; m.scale_max = 0.95
		m.color_ramp = ramp(green.lightened(0.12), [Vector2(0, 0), Vector2(0.25, 0.36), Vector2(0.55, 0.28), Vector2(1, 0)])
		orbit.add_child(s)
	var turn := AnimationPlayer.new(); turn.name = "OrbitPlayer"; root.add_child(turn)
	var an := Animation.new(); an.length = 6.0; an.loop_mode = Animation.LOOP_LINEAR
	var tr := an.add_track(Animation.TYPE_VALUE); an.track_set_path(tr, "Orbit:rotation")
	an.track_insert_key(tr, 0.0, Vector3.ZERO); an.track_insert_key(tr, 6.0, Vector3(0, TAU, 0))
	var lib := AnimationLibrary.new(); lib.add_animation("orbit", an); turn.add_animation_library("", lib); turn.autoplay = "orbit"

	# 3. Spreads out low over the ground
	var low := emitter("HazeGround", 34, 5.0, 1.15); low.position = Vector3(0, 0.16, 0.15)
	m = low.process_material
	m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_RING; m.emission_ring_axis = Vector3.UP
	m.emission_ring_radius = 1.2; m.emission_ring_inner_radius = 0.15; m.emission_ring_height = 0.12
	m.direction = Vector3(0, 0, 1); m.spread = 180; m.flatness = 1.0; m.initial_velocity_min = 0.05; m.initial_velocity_max = 0.16
	m.gravity = Vector3.ZERO
	m.scale_min = 0.7; m.scale_max = 1.2
	m.color_ramp = ramp(green.darkened(0.12), [Vector2(0, 0), Vector2(0.25, 0.42), Vector2(0.65, 0.3), Vector2(1, 0)])
	root.add_child(low)

	for n in [fall, orbit, turn, low] + orbit.get_children(): n.owner = root
	model.owner = root
	root.set_editable_instance(model, true)     # so the autoplay setting on the model's player is saved
	var pack := PackedScene.new(); print("pack ", pack.pack(root)); print("save ", ResourceSaver.save(pack, "res://SK_Abomination_Haze.tscn")); quit()
