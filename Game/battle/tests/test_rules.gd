extends SceneTree
## Tests the battle's rules without pictures:
## godot --headless -s battle/tests/test_rules.gd

const Reply := NTBattleRules.Reply
const Result := NTBattleRules.Result
var _bad := 0
var _count := 0

func _init() -> void:
	var data: Dictionary = (load("res://battle/data/BattleRules.json") as JSON).data
	_actions(data)
	_warrior(data)
	_replies(data)
	_guards(data)
	_rounds(data)
	_files(data)
	print("%d checks, %d failed" % [_count, _bad])
	quit(1 if _bad > 0 else 0)

func _is(what: String, got: Variant, want: Variant) -> void:
	_count += 1
	if got != want:
		_bad += 1
		print("FAIL ", what, ": got ", got, ", want ", want)

func _new(data: Dictionary, party: Array, foes: Array) -> NTBattleRules:
	var r := NTBattleRules.new(data)
	r.start(party, foes)
	return r

func _actions(data: Dictionary) -> void:
	var r := _new(data, ["Mage"], ["Pack", "Pack", "Pack"])
	var h := r.heroes[0]
	_is("Cinder Wave hits all three", r.use(h, "CinderWave", r.enemies[0]).size(), 3)
	_is("Cinder Wave costs 45", h.power, 55)
	_is("Cinder Wave deals 12", r.enemies[2].health, 20)
	r.use(h, "Firebox", r.enemies[0])
	_is("Health stops at 0", r.enemies[0].health, 0)
	_is("Can't pay, so nothing happens", r.use(h, "CinderWave", r.enemies[1]).size(), 0)
	_is("Mana is not spent when it can't pay", h.power, 15)
	var p := _new(data, ["Priest", "Warrior"], ["Bruiser"])
	p.heroes[1].health = 90
	p.use(p.heroes[0], "Mend", p.heroes[1])
	_is("Mend stops at full health", p.heroes[1].health, 100)
	p.heroes[0].power = 5
	_is("A hero with no mana can wait", p.actions_for(p.heroes[0]).has("Wait"), true)

func _warrior(data: Dictionary) -> void:
	var r := _new(data, ["Warrior"], ["Pack", "Pack"])
	var h := r.heroes[0]
	r.take_hit(h, 5, Result.HIT)
	r.take_hit(h, 5, Result.PARRIED)
	_is("Grit is paid once a round", h.power, 10)
	r.start_round()
	r.take_hit(h, 5, Result.PARRIED)
	_is("Grit is paid again next round", h.power, 20)
	_is("Only the first hit did damage", h.health, 95)

func _replies(data: Dictionary) -> void:
	var r := _new(data, ["Rogue"], ["Bruiser"])
	_is("No key", r.judge(Reply.NONE, 0.1), Result.HIT)
	_is("Parry in time", r.judge(Reply.PARRY, 0.2), Result.PARRIED)
	_is("Parry just after contact", r.judge(Reply.PARRY, -0.04), Result.PARRIED)
	_is("Parry too early", r.judge(Reply.PARRY, 0.3), Result.HIT)
	_is("Parry too late", r.judge(Reply.PARRY, -0.1), Result.HIT)
	_is("Dodge is easier than a parry", r.judge(Reply.DODGE, 0.3), Result.DODGED)
	_is("Dodge at the last moment", r.judge(Reply.DODGE, 0.1), Result.PERFECT)
	_is("Dodge too early", r.judge(Reply.DODGE, 0.6), Result.HIT)
	r.heroes[0].power = 0
	r.take_hit(r.heroes[0], 12, Result.PARRIED)
	_is("A parry takes no damage", r.heroes[0].health, 100)
	_is("A clean parry gives 10 Energy", r.heroes[0].power, 10)
	r.take_hit(r.heroes[0], 12, Result.DODGED)
	_is("A dodge that isn't clean gives nothing", r.heroes[0].power, 10)
	r.counter(r.heroes[0], r.enemies[0])
	_is("The counter deals a Quick Cut", r.enemies[0].health, 80)

func _guards(data: Dictionary) -> void:
	var r := _new(data, ["Mage", "Rogue"], ["Bruiser"])
	r.use(r.heroes[0], "TakeOnWater", r.heroes[0])
	r.take_hit(r.heroes[0], 12, Result.HIT)
	_is("Half damage while guarded", r.heroes[0].health, 94)
	r.end_attack(r.heroes[0])
	r.take_hit(r.heroes[0], 12, Result.HIT)
	_is("The guard lasts one attack", r.heroes[0].health, 82)
	r.use(r.heroes[1], "SmokeSlip", r.heroes[1])
	r.take_hit(r.heroes[1], 12, Result.HIT)
	_is("Smoke Slip avoids the attack", r.heroes[1].health, 100)

func _rounds(data: Dictionary) -> void:
	var r := _new(data, ["Rogue"], ["Bruiser"])
	r.heroes[0].power = 0
	r.start_round()
	_is("Energy comes back every round", r.heroes[0].power, 25)
	_is("The Bruiser walks through its attacks", [r.next_attack(r.enemies[0]), r.next_attack(r.enemies[0]), r.next_attack(r.enemies[0]), r.next_attack(r.enemies[0])], ["Double", "Slam", "Sweep", "Double"])
	r.enemies[0].health = 0
	_is("Won", r.is_won(), true)
	_is("Not lost", r.is_lost(), false)

## Every name used in the data must exist, and every name shown must be in both languages.
func _files(data: Dictionary) -> void:
	var text := {}
	for l: String in ["en", "zh"]:
		text[l] = load("res://battle/text/BattleText.%s.translation" % l)
	var shown: Array[String] = []
	for h: String in data.heroes:
		shown.append("Battle.Hero." + h)
		shown.append("Battle.Resource." + data.heroes[h].resource)
		for a: String in data.heroes[h].actions + [data.heroes[h].counter]:
			_is("Action " + a, data.actions.has(a), true)
	for a: String in data.actions:
		shown.append("Battle.Action." + a)
	for e: String in data.enemies:
		shown.append("Battle.Enemy." + e)
		for a: String in data.enemies[e].pattern:
			_is("Attack " + a, data.attacks.has(a), true)
			_is("Hits and windups match for " + a, data.attacks[a].damage.size(), data.attacks[a].windups.size())
	var code := FileAccess.get_file_as_string("res://battle/nt_battle.gd") + FileAccess.get_file_as_string("res://battle/nt_battle_hud.gd")
	var find := RegEx.create_from_string("tr\\(\"(Battle\\.[A-Za-z.]+[A-Za-z])\"\\)")
	for m in find.search_all(code):
		shown.append(m.get_string(1))
	for k in shown:
		for l: String in text:
			_is("Text %s in %s" % [k, l], String(text[l].get_message(k)) != "", true)
