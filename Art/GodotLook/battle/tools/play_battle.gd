extends SceneTree
## Plays battles by pressing real keys, to test them, take pictures or record a film.
##
## Test every arena, party size and enemy group, and check what the camera shows:
##   godot --headless --fixed-fps 30 -s battle/tools/play_battle.gd -- test
## Take a picture 0.6 seconds into each new shot, into a folder:
##   godot --fixed-fps 30 -s battle/tools/play_battle.gd -- pictures deck_day 2 0 <folder>
## Record a film (arena, party size, enemy group):
## Add "parry" to parry every hit, "steady" for the still camera, "zh" for Chinese, "draft" for quick pictures and "small" for a 720p film.
##   godot --fixed-fps 30 --write-movie battle.avi -s battle/tools/play_battle.gd -- film deck_day 2 0

const Reply := NTBattleRules.Reply
## What the player does for each hit in turn. "" lets it land.
const REPLIES := ["E", "E", "E", "Q", "", "E"]
var battle: NTBattle
var folder := ""
var fails := 0
var _hits := 0
var _over := false
var _won := false
var _last := ""
var _shot_time := 0.0
var _taken := {}
var _seen := {}
var _always_parry := false

func _init() -> void:
	_go.call_deferred()

func _go() -> void:
	var a := OS.get_cmdline_user_args()
	var mode: String = a[0] if a.size() > 0 else "test"
	if mode == "test":
		var only: String = a[1] if a.size() > 1 else ""
		for arena: String in NTBattle.ARENAS:
			if only != "" and only != arena:
				continue
			for size in [1, 2, 3, 4]:
				for foes in 3:
					await _play(arena, size, foes)
		_report()
	else:
		folder = a[4] if mode == "pictures" else ""
		if folder != "" or "small" in a: root.scaling_3d_scale = 1.0
		if "small" in a: root.content_scale_size = Vector2i(1920, 1080)
		if a.has("steady"): NTBattle._kept["moves"] = false
		if a.has("zh"): NTBattle._kept["language"] = "zh"
		_always_parry = a.has("parry")
		await _play(a[1], int(a[2]), int(a[3]))
		for i in 75: await process_frame
	quit(1 if fails > 0 else 0)

func _play(arena: String, size: int, foes: int) -> void:
	NTBattle._kept["party"] = size
	NTBattle._kept["encounter"] = foes
	_over = false
	_hits = 0
	_last = ""
	var level: Node = (load("res://battle/scenes/battle_%s.tscn" % arena) as PackedScene).instantiate()
	battle = level.get_node("Battle")
	battle.finished.connect(func(won: bool) -> void:
		_over = true
		_won = won)
	battle.hit_coming.connect(_on_hit)
	root.add_child(level)
	if "draft" in OS.get_cmdline_user_args():
		# Quick pictures: no smoke, smooth edges or soft shadows.
		level.find_child("Effects", true, false).free()
		root.msaa_3d = Viewport.MSAA_DISABLED
		RenderingServer.directional_shadow_atlas_set_size(2048, true)
	var time := 0.0
	var wait := 0.0
	var turn := 0
	while not _over and time < 240.0:
		await process_frame
		var d := root.get_process_delta_time()
		time += d
		wait -= d
		_look(d, arena)
		var hud := battle.hud
		if wait <= 0.0 and not hud.menu.is_empty():
			# Reads the menu like a player: the strongest action it can pay for.
			var best := _best(hud.menu)
			if hud.picked != best:
				_press(KEY_S)
				wait = 0.28
			elif wait < -1.0:
				_press(KEY_F)
				wait = 0.9
				turn += 1
		elif wait <= 0.0 and not hud.marked.is_empty():
			_press(KEY_F)
			wait = 0.6
	if not _over:
		fails += 1
		print("FAIL ", arena, " party ", size, " enemies ", foes, " never ended")
	elif folder == "":
		print("%s party %d enemies %d: %s after %d seconds, %d hits" % [arena, size, foes, "won" if _won else "lost", time, _hits])
	if folder != "" or "film" in OS.get_cmdline_user_args():
		for i in 60:
			await process_frame
			_look(root.get_process_delta_time(), arena)
	else:
		level.queue_free()
		await process_frame

func _best(menu: Array) -> int:
	var best := 0
	var most := -1
	for i in menu.size():
		var a: Dictionary = battle.rules.data.actions[menu[i].action]
		var many := battle.rules.living(battle.rules.enemies).size() if a.get("all", false) else 1
		var worth := int(a.get("damage", 0)) * many
		if menu[i].usable and worth > most:
			most = worth
			best = i
	return best

func _on_hit(seconds: float) -> void:
	var key: String = "E" if _always_parry else REPLIES[_hits % REPLIES.size()]
	_hits += 1
	if key == "": return
	# About 0.13 seconds early, as a good player would be.
	await create_timer(seconds - 0.13).timeout
	_press(KEY_E if key == "E" else KEY_Q)

func _press(key: Key) -> void:
	for down: bool in [true, false]:
		var e := InputEventKey.new()
		e.physical_keycode = key
		e.keycode = key
		e.pressed = down
		Input.parse_input_event(e)

## Follows the camera: takes pictures, and measures what is in view once a shot has settled.
func _look(delta: float, arena: String) -> void:
	var cam := battle.camera
	var shot := cam.shot_name()
	if shot != _last:
		_last = shot
		_shot_time = 0.0
	_shot_time += delta
	if folder != "":
		var wait := {"strike": 0.75, "defend": 1.75, "defend_all": 1.9, "command": 0.95, "cast": 0.55, "intro": 0.4, "reveal": 2.2, "victory": 1.2}
		# Drawing is slow without a graphics card, so only the frames just before a picture are drawn.
		var due: float = wait.get(shot, 0.6)
		var wanted: bool = not "only" in OS.get_cmdline_user_args() or shot in OS.get_cmdline_user_args()
		RenderingServer.render_loop_enabled = wanted and _shot_time >= due - 0.15 and not _taken.has(shot)
		if wanted and _shot_time >= due and not _taken.has(shot):
			_taken[shot] = true
			root.get_texture().get_image().save_png("%s/%s_%s.png" % [folder, arena, shot])
			# A list of shots after "only" ends the run as soon as it has them all.
			var args := OS.get_cmdline_user_args()
			var at := args.find("only")
			if at > 0 and Array(args.slice(at + 1)).all(func(k: String) -> bool: return _taken.has(k)):
				quit()
		return
	if battle._heroes.is_empty() or shot in ["intro", "reveal", "defeat"]:
		return
	var s: Dictionary = _seen.get_or_add(shot, {"frames": 0, "near": INF, "a": 0, "b": 0, "b_frames": 0, "a_frames": 0, "foes": 0, "foes_seen": 0, "where": ""})
	var eye := cam.global_position
	for f: NTBattleActor in battle._foes + battle._heroes:
		if f.is_down: continue
		var p := Geometry3D.get_closest_point_to_segment(eye, f.global_position, f.global_position + Vector3.UP * f.height)
		var gap := eye.distance_to(p) - f.width * 0.5
		if gap < s.near:
			s.near = gap
			s.where = arena
	if _shot_time < 0.7 and shot != "impact": return
	s.frames += 1
	# On the deck, the railings are 4.8 m from the middle. Outside them the camera would film through a fence.
	if arena != "sand_day" and absf(eye.x) > 4.8: s.outside = s.get("outside", 0) + 1
	for who: String in ["a", "b"]:
		var f: Node3D = cam._a if who == "a" else cam._b
		if f is NTBattleActor and not f.is_down:
			s[who + "_frames"] += 1
			if _in_view(cam, f) and cam.share_seen(eye, f) >= 0.5: s[who] += 1
	for f in battle._foes:
		if f.is_down: continue
		s.foes += 1
		var chest := cam.unproject_position(f.global_position + Vector3.UP * f.height * 0.7)
		if battle.hud.menu_rows().any(func(r: Rect2) -> bool: return r.has_point(chest)): s.covered = s.get("covered", 0) + 1
		if _in_view(cam, f) and cam.share_seen(eye, f) >= 0.34: s.foes_seen += 1

## In view means that the head and the middle of the body are on the screen.
func _in_view(cam: Camera3D, f: NTBattleActor) -> bool:
	for up: float in [0.5, 0.92]:
		var p := f.global_position + Vector3.UP * f.height * up
		if cam.is_position_behind(p) or not Rect2(Vector2.ZERO, root.get_visible_rect().size).has_point(cam.unproject_position(p)):
			return false
	return true

func _report() -> void:
	print("\nshot          frames  hero or subject  its target  all enemies  nearest body")
	for k: String in _seen:
		var s: Dictionary = _seen[k]
		print("%-13s %6d  %15s  %10s  %11s  %8.2f m (%s)" % [k, s.frames, _share(s.a, s.a_frames), _share(s.b, s.b_frames), _share(s.foes_seen, s.foes), s.near, s.where])
	var c: Dictionary = _seen.command
	print("\nenemies behind the menu: ", _share(c.get("covered", 0), c.foes))
	for k: String in _seen:
		if _seen[k].has("outside"): print("outside the railings: ", k, " ", _share(_seen[k].outside, _seen[k].frames))
	print("fails: ", fails)

func _share(part: int, whole: int) -> String:
	return "-" if whole == 0 else "%d%%" % (100 * part / whole)
