class_name NTBattleRules
extends RefCounted
## The battle's rules, with no pictures or input, so they can be tested alone. All numbers come from data/BattleRules.json.

enum Reply { NONE, DODGE, PARRY }
enum Result { HIT, DODGED, PERFECT, PARRIED }

var data: Dictionary
var heroes: Array[Dictionary] = []
var enemies: Array[Dictionary] = []

func _init(rules: Dictionary) -> void:
	data = rules

## Starts a fight. Both lists hold names from the data file. The same name may appear more than once.
func start(party: Array, foes: Array) -> void:
	heroes.clear()
	enemies.clear()
	for k: String in party:
		var d: Dictionary = data.heroes[k]
		heroes.append({"key": k, "health": int(d.health), "max": int(d.health), "power": int(d.start), "guard": "", "paid": false})
	for k: String in foes:
		var d: Dictionary = data.enemies[k]
		enemies.append({"key": k, "health": int(d.health), "max": int(d.health), "turn": 0})

func living(side: Array[Dictionary]) -> Array[Dictionary]:
	return side.filter(func(f: Dictionary) -> bool: return f.health > 0)

func is_won() -> bool:
	return living(enemies).is_empty()

func is_lost() -> bool:
	return living(heroes).is_empty()

## Gives each living hero what comes back every round. Call it before every round except the first.
func start_round() -> void:
	for h in heroes:
		h.paid = false
		if h.health > 0:
			_add_power(h, int(data.heroes[h.key].each_round))

func can_use(hero: Dictionary, action: String) -> bool:
	return hero.power >= int(data.actions[action].get("cost", 0))

## The hero's actions. "Wait" is added only when the hero can't pay for anything, so no one gets stuck.
func actions_for(hero: Dictionary) -> Array:
	var list: Array = data.heroes[hero.key].actions.duplicate()
	if not list.any(func(a: String) -> bool: return can_use(hero, a)):
		list.append("Wait")
	return list

## Uses an action and returns what happened as [{who, damage or heal}]. Returns an empty list if the hero can't pay.
func use(hero: Dictionary, action: String, target: Dictionary) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	if not can_use(hero, action):
		return out
	var a: Dictionary = data.actions[action]
	hero.power -= int(a.get("cost", 0))
	_add_power(hero, int(a.get("gain", 0)))
	if a.has("damage"):
		var hit := living(enemies)
		if not a.get("all", false):
			hit = [target]
		for e in hit:
			out.append(_hurt(e, int(a.damage)))
	if a.has("heal"):
		var who: Dictionary = target if a.kind == "ally" else hero
		var before: int = who.health
		who.health = mini(who.max, who.health + int(a.heal))
		out.append({"who": who, "heal": who.health - before})
	if a.has("guard"):
		hero.guard = a.guard
	return out

## The attack an enemy makes on its next turn. It walks through its pattern and starts again at the end.
func next_attack(enemy: Dictionary) -> String:
	var pattern: Array = data.enemies[enemy.key].pattern
	var key: String = pattern[enemy.turn % pattern.size()]
	enemy.turn += 1
	return key

## Judges a dodge or parry. early_seconds is how long before the hit the key was pressed. Below zero is after it.
func judge(reply: Reply, early_seconds: float) -> Result:
	var t: Dictionary = data.timing
	if reply == Reply.NONE or early_seconds < -t.late_seconds:
		return Result.HIT
	if early_seconds <= t.parry_seconds:
		return Result.PARRIED if reply == Reply.PARRY else Result.PERFECT
	if reply == Reply.DODGE and early_seconds <= t.dodge_seconds:
		return Result.DODGED
	return Result.HIT

## Applies one hit of an attack to a hero and returns what happened.
func take_hit(hero: Dictionary, damage: int, result: Result) -> Dictionary:
	var d: Dictionary = data.heroes[hero.key]
	# The Warrior is paid once a round however many enemies attack, and a parry doesn't pay twice.
	if d.when_attacked > 0 and not hero.paid:
		hero.paid = true
		_add_power(hero, int(d.when_attacked))
	if result == Result.PARRIED or result == Result.PERFECT:
		_add_power(hero, int(d.clean))
	if result != Result.HIT or hero.guard == "avoid":
		return {"who": hero, "damage": 0}
	return _hurt(hero, int(damage * 0.5) if hero.guard == "half" else damage)

## Call when an enemy's attack is over. Guards last for one attack.
func end_attack(hero: Dictionary) -> void:
	hero.guard = ""

## The free strike a hero makes after parrying every hit of an attack.
func counter(hero: Dictionary, enemy: Dictionary) -> Dictionary:
	return _hurt(enemy, int(data.actions[data.heroes[hero.key].counter].damage))

func _hurt(who: Dictionary, damage: int) -> Dictionary:
	who.health = maxi(0, who.health - damage)
	return {"who": who, "damage": damage}

func _add_power(hero: Dictionary, amount: int) -> void:
	hero.power = clampi(hero.power + amount, 0, 100)
