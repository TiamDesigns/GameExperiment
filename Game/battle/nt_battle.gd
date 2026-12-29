class_name NTBattle
extends Node3D
## Runs one battle: whose turn it is, what the player pressed and which camera shot to show.
## Put it in a level where the fight happens, on the floor, with -Z pointing from the heroes to the enemies.
## It takes over the screen while it is in the tree. In the look test it also takes the ink lines from the level's own camera.

signal finished(won: bool)
## Sent when the player presses on after the end, if the battle is part of a trip.
signal left(won: bool)
## Sent when a hit is on its way, with the seconds until it lands.
signal hit_coming(seconds: float)

const ARENAS := ["deck_day", "deck_night", "sand_day"]
const HERE := "res://battle/"
## Metres from the middle of the stage to each side.
const PARTY_Z := 2.9
const FOE_Z := -2.9
## The acting hero steps this far forward, so the others don't fill the picture.
const STEP_FORWARD := 1.4

## Hero names from data/BattleRules.json, one to four. Empty uses the file's own party.
@export var party: Array[String] = []
## Which group of enemies in data/BattleRules.json to fight.
@export var encounter := 0
## True when the battle is one stop of a trip. It then ends once, leaves the level's camera alone and hides the test options.
@export var in_trip := false

var rules: NTBattleRules
var camera: NTBattleCamera
var hud: NTBattleHud
## Fighter figures by the "id" in the rules' data.
var actors := {}

## Kept while levels change, so the test options stay as they were.
static var _kept := {}

var _heroes: Array[NTBattleActor] = []
var _foes: Array[NTBattleActor] = []
var _party_mark := Marker3D.new()
var _foe_mark := Marker3D.new()
var _round := 0
var _run := 0
var _keys: Array[String] = []
var _hit_in := INF
var _reply := NTBattleRules.Reply.NONE
var _reply_at := 0.0
var _locked := 0.0
var _sounds := {}
## Which of the models in "figures" the heroes wear.
var _figure_set := 0

func _ready() -> void:
	_add_text()
	rules = NTBattleRules.new(_read(HERE + "data/BattleRules.json"))
	camera = NTBattleCamera.new()
	add_child(camera)
	_take_over_view()
	var layer := CanvasLayer.new()
	add_child(layer)
	hud = NTBattleHud.new()
	layer.add_child(hud)
	hud.clicked.connect(_on_clicked)
	add_child(_party_mark)
	add_child(_foe_mark)
	_party_mark.position.z = PARTY_Z
	_foe_mark.position.z = FOE_Z
	for s: String in ["Cue", "Parry", "Dodge", "Hit"]:
		var p := AudioStreamPlayer.new()
		p.stream = load(HERE + "sounds/SW_Battle_%s.wav" % s)
		add_child(p)
		_sounds[s] = p
	if party.is_empty():
		party.assign(rules.data.party)
	for k: String in _kept:
		_set_option(k, _kept[k])
	fight()

func _read(path: String) -> Dictionary:
	return (load(path) as JSON).data

## The text table is loaded here, so the project settings don't need to change.
func _add_text() -> void:
	for l: String in ["en", "zh"]:
		var t: Translation = load(HERE + "text/BattleText.%s.translation" % l)
		if t and TranslationServer.get_translation_object(l) != t:
			TranslationServer.add_translation(t)
	if not TranslationServer.get_locale().begins_with("zh"):
		TranslationServer.set_locale("en")

func _take_over_view() -> void:
	if in_trip:
		var lines := get_viewport().get_camera_3d().get_node_or_null("InkLines")
		if lines:
			camera.add_child(lines.duplicate())
		camera.make_current()
		return
	var old := get_tree().root.find_child("ArtCamera", true, false)
	if old:
		var ink := old.get_node_or_null("InkLines")
		if ink:
			old.remove_child(ink)
			ink.owner = null
			camera.add_child(ink)
		old.queue_free()
	camera.make_current()

# --- The fight ---------------------------------------------------------------

## Starts the fight from the beginning.
func fight() -> void:
	_run += 1
	var run := _run
	_clear_stage()
	rules.start(party, rules.data.encounters[encounter % rules.data.encounters.size()])
	_place(rules.heroes, _heroes, rules.data.heroes, PARTY_Z, 0.0)
	_place(rules.enemies, _foes, rules.data.enemies, FOE_Z, PI)
	camera.setup(_read(HERE + "data/BattleCamera.json"), _heroes, _foes, _party_mark, _foe_mark)
	hud.rules = rules
	hud.camera = camera
	hud.actors = actors
	# Starts from the high camera the game uses for walking around, then drops into the fight.
	camera.show_shot("intro", _party_mark, _foe_mark)
	await _wait(0.9)
	if run != _run: return
	camera.show_shot("reveal", _party_mark, _foe_mark)
	await _wait(2.6)
	_round = 0
	while run == _run and not rules.is_won() and not rules.is_lost():
		_round += 1
		if _round > 1:
			rules.start_round()
		await _play_round(run)
	if run == _run:
		await _finish(run)

func _clear_stage() -> void:
	for a: NTBattleActor in actors.values():
		a.queue_free()
	actors.clear()
	_heroes.clear()
	_foes.clear()
	hud.menu = []
	hud.marked = []
	hud.order = []
	hud.banner = ""
	hud.ring_left = -1.0
	hud.defending = false
	_hit_in = INF
	_keys.clear()

func _place(data: Array[Dictionary], list: Array[NTBattleActor], looks: Dictionary, z: float, turn: float) -> void:
	var n := data.size()
	# Wide monsters need more room beside each other.
	var widest := 0.0
	for f in data:
		widest = maxf(widest, looks[f.key].width)
	for i in n:
		var a := NTBattleActor.new()
		var middle := absf(i - (n - 1) * 0.5) < 0.1
		# In a line of three or more, both sides curve toward the camera, so nobody hides behind the middle one.
		var gap := 1.9 if list == _heroes else maxf(2.3, widest + 0.5)
		a.position = Vector3((i - (n - 1) * 0.5) * gap, 0, z + (0.0 if middle or n < 3 else 0.5))
		a.rotation.y = turn
		add_child(a)
		a.setup(looks[data[i].key], _figure_set)
		a.home = a.transform
		if list == _heroes:
			# clear_view.gd keeps smoke away from everything in this group.
			a.add_to_group("heroes")
		data[i].id = a.get_instance_id()
		actors[data[i].id] = a
		list.append(a)

func _play_round(run: int) -> void:
	var line: Array = rules.living(rules.heroes) + rules.living(rules.enemies)
	while not line.is_empty() and run == _run:
		line = line.filter(func(f: Dictionary) -> bool: return f.health > 0)
		if line.is_empty() or rules.is_won() or rules.is_lost():
			return
		var next: Array = rules.living(rules.heroes) + rules.living(rules.enemies)
		hud.order = line + next
		var f: Dictionary = line.pop_front()
		if rules.heroes.has(f):
			await _hero_turn(f, run)
		else:
			await _enemy_turn(f, run)

func _hero_turn(h: Dictionary, run: int) -> void:
	var a: NTBattleActor = actors[h.id]
	var spot := a.home.origin + Vector3(0, 0, -STEP_FORWARD)
	a.play("run")
	a.go(spot, 0.45)
	camera.show_shot("command", a, _foe_mark)
	await _wait(0.45)
	if run != _run: return
	a.play("idle")
	var choice := await _choose(h, a, run)
	if run != _run: return
	await _act(h, a, choice[0], choice[1], run)
	if run != _run: return
	a.play("run")
	a.go(a.home.origin, 0.4)
	await _wait(0.4)
	if run == _run:
		a.play("idle")

## Lets the player pick an action and then a target. Returns [action, target].
func _choose(h: Dictionary, a: NTBattleActor, run: int) -> Array:
	var list := rules.actions_for(h)
	hud.picked = 0
	while run == _run:
		hud.menu_owner = h
		hud.menu = list.map(func(k: String) -> Dictionary: return {"action": k, "usable": rules.can_use(h, k)})
		camera.show_shot("command", a, _foe_mark)
		var key := await _next_key()
		if run != _run: break
		match key:
			"up": hud.picked = posmod(hud.picked - 1, list.size())
			"down": hud.picked = posmod(hud.picked + 1, list.size())
			"ok":
				var action: String = list[hud.picked]
				if not rules.can_use(h, action):
					continue
				hud.menu = []
				var target = await _choose_target(h, a, action, run)
				hud.marked = []
				if target != null:
					return [action, target]
	return ["Wait", h]

## Returns null when the player goes back to the menu.
func _choose_target(h: Dictionary, a: NTBattleActor, action: String, run: int) -> Variant:
	var d: Dictionary = rules.data.actions[action]
	if d.kind == "self":
		return h
	var list: Array[Dictionary] = rules.living(rules.heroes if d.kind == "ally" else rules.enemies)
	var i := 0
	while run == _run:
		if d.get("all", false):
			hud.marked = list
			camera.show_shot("target_all", a, _foe_mark)
		else:
			hud.marked = [list[i]]
			if d.kind == "ally":
				camera.show_shot("target_ally", actors[list[i].id], _foe_mark)
			else:
				camera.show_shot("target", a, actors[list[i].id])
		var key := await _next_key()
		if run != _run: break
		match key:
			"left", "up": i = posmod(i - 1, list.size())
			# Foes stand from the player's right to left in the list's order only when turned, so go by the screen.
			"right", "down": i = posmod(i + 1, list.size())
			"ok": return list[i]
			"back": return null
	return h

func _act(h: Dictionary, a: NTBattleActor, action: String, target: Dictionary, run: int) -> void:
	var d: Dictionary = rules.data.actions[action]
	var b: Node3D = _foe_mark if d.get("all", false) else actors[target.id]
	match d.kind:
		"melee":
			var gap: float = 1.25 + (b.width * 0.5 if b is NTBattleActor else 0.8)
			var to: Vector3 = b.position + (a.position - b.position).normalized() * gap
			camera.show_shot("strike", a, b, a, to_global(to))
			_face(a, b)
			a.play("run")
			a.go(to, 0.38)
			await _wait(0.38)
			if run != _run: return
			a.play("windup", 0.34)
			await _wait(0.34)
			if run != _run: return
			a.play("strike")
		"cast":
			camera.show_shot("cast", a, b)
			a.play("cast", 0.9)
			# The effect starts so that it lands when the damage shows, but not before the camera has seen the hero cast.
			var hit: float = d.get("effect_hit", 0.4)
			await _wait(0.8)
			if run != _run: return
			_play_effect(d, b)
			camera.show_shot("target_all" if d.get("all", false) else "impact", a, b)
			await _wait(hit)
		_:
			camera.show_shot("target_ally", b if d.kind == "ally" else a, _foe_mark)
			a.play("cast", 0.7)
			_play_effect(d, b)
			await _wait(0.75)
	if run != _run: return
	for r in rules.use(h, action, target):
		_show_result(r)
	await _wait(0.75)
	if run != _run: return
	a.rotation.y = 0.0

## The spells were drawn for a caster 9 metres to the left (-X) of the target, and the heroes stand on the +Z side.
func _play_effect(d: Dictionary, target: Node3D) -> void:
	var path: String = d.get("effect", "")
	if path == "" or not ClassDB.class_exists("EffekseerEmitter3D"):
		return
	var e: Node3D = ClassDB.instantiate("EffekseerEmitter3D")
	e.set("effect", load(path))
	e.set("autoplay", true)
	e.position = target.position
	e.rotation.y = PI * 0.5
	add_child(e)
	get_tree().create_timer(6.0, false).timeout.connect(e.queue_free)

func _show_result(r: Dictionary) -> void:
	var a: NTBattleActor = actors[r.who.id]
	var at := a.global_position + Vector3.UP * a.height * 0.8
	if r.has("heal"):
		hud.popup("+%d" % r.heal, at, hud.TEAL)
	elif r.damage > 0:
		hud.popup(str(r.damage), at, hud.PAPER, r.damage >= 20)
		_sounds.Hit.play()
		camera.shake(1.0)
		if r.who.health <= 0:
			a.fall()
		else:
			a.play("hurt")

func _face(a: Node3D, b: Node3D) -> void:
	var d := b.position - a.position
	a.rotation.y = atan2(-d.x, -d.z)

# --- Enemy turns: dodge and parry ---------------------------------------------

func _enemy_turn(e: Dictionary, run: int) -> void:
	var a: NTBattleActor = actors[e.id]
	var attack: Dictionary = rules.data.attacks[rules.next_attack(e)]
	var everyone: bool = attack.get("all", false)
	var up: Array[Dictionary] = rules.living(rules.heroes)
	var targets: Array[Dictionary] = up
	if not everyone:
		targets = [up[(_round + rules.enemies.find(e)) % up.size()]]
	var first: NTBattleActor = actors[targets[0].id]
	var aim: Node3D = _party_mark if everyone else first
	var stop := 1.35 + a.width * 0.5 + (0.9 if everyone else 0.0)
	var to := aim.position + (a.position - aim.position).normalized() * stop
	camera.show_shot("defend_all" if everyone else "defend", aim, a, a, to_global(to))
	hud.defending = true
	await _wait(0.65)
	if run != _run: return
	_face(a, aim)
	a.play("run")
	a.go(to, 0.4)
	await _wait(0.4)
	if run != _run: return
	var parried := 0
	for i: int in attack.damage.size():
		var result := await _one_hit(a, targets, float(attack.windups[i]), run)
		if run != _run: return
		for t in targets:
			if t.health <= 0:
				continue
			var hero: NTBattleActor = actors[t.id]
			_show_reply(hero, result)
			var r := rules.take_hit(t, int(attack.damage[i]), result)
			if r.damage > 0:
				_show_result(r)
		if result == NTBattleRules.Result.PARRIED:
			parried += 1
		a.play("strike")
		if rules.is_lost():
			break
	for t in targets:
		rules.end_attack(t)
	hud.defending = false
	await _wait(0.45)
	if run != _run: return
	if parried == attack.damage.size() and not rules.is_lost():
		await _counter(targets, e, a, run)
		if run != _run: return
	if e.health > 0:
		a.play("run")
		a.go(a.home.origin, 0.45)
		await _wait(0.45)
		if run != _run: return
		a.rotation.y = PI
		a.play("idle")

## Runs one windup and hit. The hit lands after the late limit, so a key pressed just after contact still counts.
func _one_hit(a: NTBattleActor, targets: Array[Dictionary], windup: float, run: int) -> NTBattleRules.Result:
	_reply = NTBattleRules.Reply.NONE
	_locked = 0.0
	_hit_in = windup
	hud.ring_on = targets
	a.play("windup", windup)
	hit_coming.emit(windup)
	var cued := false
	while run == _run and _hit_in > -rules.data.timing.late_seconds:
		await get_tree().process_frame
		if not cued and _hit_in <= 0.22:
			cued = true
			_sounds.Cue.play()
		hud.ring_left = maxf(_hit_in, -1.0)
	hud.ring_left = -1.0
	_hit_in = INF
	return rules.judge(_reply, _reply_at)

func _show_reply(hero: NTBattleActor, result: NTBattleRules.Result) -> void:
	var at := hero.global_position + Vector3.UP * hero.height * 1.05
	match result:
		NTBattleRules.Result.PARRIED:
			hud.popup(tr("Battle.Hud.Parried"), at, hud.BRASS, true)
			hero.play("parry")
			_sounds.Parry.play()
			camera.shake(0.7)
		NTBattleRules.Result.PERFECT:
			hud.popup(tr("Battle.Hud.Perfect"), at, hud.TEAL, true)
			_sounds.Dodge.play()
		NTBattleRules.Result.DODGED:
			hud.popup(tr("Battle.Hud.Evaded"), at, hud.TEAL)
			_sounds.Dodge.play()

func _counter(targets: Array[Dictionary], e: Dictionary, a: NTBattleActor, run: int) -> void:
	for t in targets:
		if t.health <= 0 or e.health <= 0:
			continue
		var hero: NTBattleActor = actors[t.id]
		var to := a.position + (hero.position - a.position).normalized() * (1.2 + a.width * 0.5)
		camera.show_shot("strike", hero, a, hero, to_global(to))
		hud.popup(tr("Battle.Hud.Counter"), hero.head(), hud.BRASS)
		_face(hero, a)
		hero.play("windup", 0.3)
		hero.go(to, 0.3)
		await _wait(0.3)
		if run != _run: return
		hero.play("strike")
		_show_result(rules.counter(t, e))
		await _wait(0.6)
		if run != _run: return
		hero.go(hero.home.origin, 0.35)
		hero.rotation.y = 0.0
		await _wait(0.35)
		if run != _run: return

func _finish(run: int) -> void:
	var won := rules.is_won()
	await _wait(0.6)
	if run != _run: return
	for h in rules.living(rules.heroes):
		actors[h.id].play("cheer")
	if won:
		# Beaten enemies may have fallen where the camera goes next.
		for f in _foes:
			f.hide()
	camera.show_shot("victory" if won else "defeat", _party_mark, _foe_mark)
	hud.banner = tr("Battle.Hud.Victory") if won else tr("Battle.Hud.Defeat")
	finished.emit(won)
	await _wait(0.8)
	if run != _run: return
	hud.banner_hint = tr("Battle.Hud.Continue" if in_trip else "Battle.Hud.Again")
	while run == _run:
		var key := await _next_key()
		if key == "ok" and run == _run:
			if in_trip:
				_run += 1
				left.emit(won)
			else:
				fight()

# --- Input ---------------------------------------------------------------------

func _process(delta: float) -> void:
	if _hit_in < INF:
		_hit_in -= delta
		_locked = maxf(0.0, _locked - delta)

func _wait(seconds: float) -> Signal:
	return get_tree().create_timer(seconds, false).timeout

func _next_key() -> String:
	_keys.clear()
	var run := _run
	while _keys.is_empty() and run == _run:
		await get_tree().process_frame
	return "" if _keys.is_empty() else _keys.pop_front()

func _on_clicked(index: int) -> void:
	if index >= 0:
		hud.picked = index
	if index >= 0 or hud.menu.is_empty():
		_keys.append("ok")

func _unhandled_input(event: InputEvent) -> void:
	if not event.is_pressed() or event.is_echo():
		return
	if event is InputEventKey:
		hud.pad = false
		match event.physical_keycode:
			KEY_W, KEY_UP: _keys.append("up")
			KEY_S, KEY_DOWN: _keys.append("down")
			KEY_A, KEY_LEFT: _keys.append("left")
			KEY_D, KEY_RIGHT: _keys.append("right")
			KEY_F, KEY_ENTER, KEY_SPACE: _keys.append("ok")
			KEY_ESCAPE, KEY_BACKSPACE: _keys.append("back")
			KEY_E: _answer(NTBattleRules.Reply.PARRY)
			KEY_Q: _answer(NTBattleRules.Reply.DODGE)
			KEY_TAB when not in_trip:
				hud.panel = _panel_rows() if hud.panel.is_empty() else []
			KEY_P when not in_trip: _set_option("party", party.size() % 4 + 1)
			KEY_V when not in_trip: _set_option("figures", _figure_set + 1)
			KEY_N when not in_trip: _set_option("encounter", (encounter + 1) % rules.data.encounters.size())
			KEY_B when not in_trip: _next_arena()
			KEY_K when not in_trip: _set_option("moves", not camera.moves)
			KEY_J when not in_trip: _set_option("shakes", not camera.shakes)
			KEY_H when not in_trip: _set_option("ring", not hud.ring_visible)
			KEY_L when not in_trip: _set_option("language", "en" if TranslationServer.get_locale().begins_with("zh") else "zh")
	elif event is InputEventJoypadButton:
		hud.pad = true
		match event.button_index:
			JOY_BUTTON_DPAD_UP: _keys.append("up")
			JOY_BUTTON_DPAD_DOWN: _keys.append("down")
			JOY_BUTTON_DPAD_LEFT: _keys.append("left")
			JOY_BUTTON_DPAD_RIGHT: _keys.append("right")
			JOY_BUTTON_A: _keys.append("ok")
			JOY_BUTTON_B:
				_keys.append("back")
				_answer(NTBattleRules.Reply.DODGE)
			JOY_BUTTON_RIGHT_SHOULDER: _answer(NTBattleRules.Reply.PARRY)

## Records a dodge or parry. A miss locks both keys for a moment, so mashing doesn't work.
func _answer(reply: NTBattleRules.Reply) -> void:
	if _hit_in == INF or _locked > 0.0 or _reply != NTBattleRules.Reply.NONE:
		return
	for t: Dictionary in hud.ring_on:
		if t.health > 0:
			actors[t.id].play("parry" if reply == NTBattleRules.Reply.PARRY else "dodge")
	if rules.judge(reply, _hit_in) == NTBattleRules.Result.HIT:
		_locked = rules.data.timing.retry_seconds
		var first: NTBattleActor = actors[hud.ring_on[0].id]
		hud.popup(tr("Battle.Hud.TooEarly"), first.head(), hud.PAPER)
		return
	_reply = reply
	_reply_at = _hit_in

# --- Test options ----------------------------------------------------------------

func _set_option(key: String, value: Variant) -> void:
	_kept[key] = value
	match key:
		"party":
			var all: Array = rules.data.party + rules.data.heroes.keys().filter(func(k: String) -> bool: return not rules.data.party.has(k))
			party.assign(all.slice(0, value))
			if _run > 0: fight()
		"encounter":
			encounter = value
			if _run > 0: fight()
		"figures":
			_figure_set = value
			if _run > 0: fight()
		"moves": camera.moves = value
		"shakes": camera.shakes = value
		"ring": hud.ring_visible = value
		"language": TranslationServer.set_locale(value)
	if not hud.panel.is_empty():
		hud.panel = _panel_rows()

func _next_arena() -> void:
	var here := get_tree().current_scene.scene_file_path.get_file().get_basename()
	var i := ARENAS.find(here.trim_prefix("battle_"))
	_run += 1
	get_tree().change_scene_to_file(HERE + "scenes/battle_%s.tscn" % ARENAS[(i + 1) % ARENAS.size()])

func _panel_rows() -> Array:
	var on := func(v: bool) -> String: return tr("Battle.Test.On") if v else tr("Battle.Test.Off")
	return [
		["P", "%s: %d" % [tr("Battle.Test.Party"), party.size()]],
		["N", tr("Battle.Test.Encounter")],
		["V", tr("Battle.Test.Figures")],
		["B", tr("Battle.Test.Arena")],
		["K", "%s: %s" % [tr("Battle.Test.Camera"), on.call(camera.moves)]],
		["J", "%s: %s" % [tr("Battle.Test.Shake"), on.call(camera.shakes)]],
		["H", "%s: %s" % [tr("Battle.Test.Ring"), on.call(hud.ring_visible)]],
		["L", tr("Battle.Test.Language")],
	]
