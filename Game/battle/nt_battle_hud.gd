class_name NTBattleHud
extends Control
## Draws the battle's menus over the picture. It only shows things and reports clicks. battle.gd decides what happens.

signal clicked(index: int)

const INK := Color("17121c")
const PAPER := Color("efe2c4")
const BRASS := Color("d8a24a")
const RED := Color("d2503a")
const TEAL := Color("5fc3b2")
const POWER := {"Grit": Color("e0813a"), "Energy": Color("e8cf55"), "Mana": Color("6f9bf0")}
const TICKET := Vector2(330, 62)

var rules: NTBattleRules
var camera: Camera3D
## Fighter data from the rules, matched to its figure on the stage.
var actors := {}

## Menu rows: [{action, usable}]. Empty hides the menu.
var menu: Array = []
var picked := 0
var menu_owner: Dictionary = {}
## Fighters pointed at while choosing a target.
var marked: Array = []
## The turn order, soonest first.
var order: Array = []
## Seconds until the hit lands, and the fighters it will land on. Below zero hides the ring.
var ring_left := -1.0
var ring_on: Array = []
var ring_visible := true
var defending := false
var pad := false
var banner := ""
var banner_hint := ""
var panel: Array = []
var _popups: Array = []
var _font: Font
var _bold: Font
var _rows: Array[Rect2] = []
var _shown := {}

func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_PASS
	_font = _make_font(500)
	_bold = _make_font(700)

func _make_font(weight: int) -> Font:
	# These fonts come with the computer. The later names hold the Chinese characters.
	var f := SystemFont.new()
	f.font_names = PackedStringArray(["Palatino Linotype", "Georgia", "Noto Serif", "DejaVu Serif"])
	var han := SystemFont.new()
	han.font_names = PackedStringArray(["Microsoft YaHei", "PingFang SC", "Noto Sans CJK SC", "Noto Serif CJK SC"])
	f.font_weight = weight
	han.font_weight = weight
	f.fallbacks = [han]
	return f

func popup(text: String, at: Vector3, color: Color, big := false) -> void:
	_popups.append({"text": text, "at": at, "color": color, "big": big, "age": 0.0})

func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion:
		for i in _rows.size():
			if _rows[i].has_point(event.position):
				picked = i
	elif event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		for i in _rows.size():
			if _rows[i].has_point(event.position):
				clicked.emit(i)
				accept_event()
				return
		clicked.emit(-1)

func _process(delta: float) -> void:
	for p in _popups:
		p.age += delta
	_popups = _popups.filter(func(p: Dictionary) -> bool: return p.age < 1.1)
	if rules:
		for f: Dictionary in rules.heroes + rules.enemies:
			var id: int = f.get("id", 0)
			_shown[id] = lerpf(_shown.get(id, float(f.health)), float(f.health), 1.0 - exp(-8.0 * delta))
	queue_redraw()

func _draw() -> void:
	if rules == null or camera == null:
		return
	if banner == "":
		_draw_foes()
		_draw_order()
		_draw_party()
	_rows.clear()
	if not menu.is_empty():
		_draw_menu()
	_draw_ring()
	_draw_popups()
	_draw_keys()
	if banner != "":
		_draw_banner()
	if not panel.is_empty():
		_draw_panel()

func _text(at: Vector2, text: String, px: int, color: Color, bold := false, align := HORIZONTAL_ALIGNMENT_LEFT, wide := -1.0, edge := 0) -> void:
	var f := _bold if bold else _font
	if edge > 0:
		draw_string_outline(f, at, text, align, wide, px, edge, INK)
	draw_string(f, at, text, align, wide, px, color)

func _width(text: String, px: int, bold := false) -> float:
	return (_bold if bold else _font).get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x

## A train ticket: cut corners and a punched notch at each end.
func _ticket(r: Rect2, fill: Color, line: Color, thick := 2.0) -> void:
	var c := 9.0
	var n := 7.0
	var p := PackedVector2Array([
		r.position + Vector2(c, 0), Vector2(r.end.x - c, r.position.y), Vector2(r.end.x, r.position.y + c),
		Vector2(r.end.x, r.get_center().y - n), Vector2(r.end.x - n, r.get_center().y), Vector2(r.end.x, r.get_center().y + n),
		Vector2(r.end.x, r.end.y - c), Vector2(r.end.x - c, r.end.y), Vector2(r.position.x + c, r.end.y), Vector2(r.position.x, r.end.y - c),
		Vector2(r.position.x, r.get_center().y + n), Vector2(r.position.x + n, r.get_center().y), Vector2(r.position.x, r.get_center().y - n),
		Vector2(r.position.x, r.position.y + c)])
	draw_colored_polygon(p, fill)
	p.append(p[0])
	draw_polyline(p, line, thick, true)

func _bar(r: Rect2, share: float, trail: float, color: Color) -> void:
	draw_rect(r.grow(2), INK)
	draw_rect(r, Color(INK.lightened(0.18), 0.9))
	draw_rect(Rect2(r.position, Vector2(r.size.x * clampf(trail, 0, 1), r.size.y)), PAPER)
	draw_rect(Rect2(r.position, Vector2(r.size.x * clampf(share, 0, 1), r.size.y)), color)

func _on_screen(at: Vector3) -> Vector2:
	return camera.unproject_position(at)

func _behind(at: Vector3) -> bool:
	return camera.is_position_behind(at)

func effect_text(action: String) -> String:
	var a: Dictionary = rules.data.actions[action]
	var parts: Array[String] = []
	if a.has("damage"):
		parts.append(tr("Battle.Effect.Damage") % int(a.damage) + (" " + tr("Battle.Effect.All") if a.get("all", false) else ""))
	if a.has("heal"):
		parts.append(tr("Battle.Effect.Heal") % int(a.heal))
	if a.has("guard"):
		parts.append(tr("Battle.Effect.Half") if a.guard == "half" else tr("Battle.Effect.Avoid"))
	return ", ".join(parts)

## Where the menu's top left corner goes: beside the hero, on the side where it covers fewer enemies. Ties go to the left.
func _menu_place() -> Vector2:
	var who: NTBattleActor = actors[menu_owner.id]
	var chest := who.global_position + Vector3.UP * who.height * 0.75
	var edge := who.width * 0.6 * camera.global_basis.x
	var tall := menu.size() * (TICKET.y + 10)
	var best := Vector2.ZERO
	var least := INF
	for x: float in [_on_screen(chest - edge).x - TICKET.x - 40, _on_screen(chest + edge).x + 26]:
		var at := Vector2(clampf(x, 48, size.x - TICKET.x - 60), clampf(_on_screen(chest).y - 60, 190, size.y - 170 - tall))
		var covered := absf(at.x - x) * 0.01
		for e in rules.living(rules.enemies):
			var foe: NTBattleActor = actors[e.id]
			for up: float in [0.2, 0.5, 0.8]:
				if Rect2(at, Vector2(TICKET.x + 30, tall)).grow(20).has_point(_on_screen(foe.global_position + Vector3.UP * foe.height * up)):
					covered += 1.0
		if covered < least:
			least = covered
			best = at
	return best

func _menu_row(i: int, at: Vector2) -> Rect2:
	return Rect2(at + Vector2((18.0 if i == picked else 0.0) + i * 5.0, i * (TICKET.y + 10)), TICKET)

## The menu's rows on the screen.
func menu_rows() -> Array[Rect2]:
	var rows: Array[Rect2] = []
	if not menu.is_empty():
		var at := _menu_place()
		for i in menu.size():
			rows.append(_menu_row(i, at))
	return rows

func _draw_menu() -> void:
	_rows = menu_rows()
	var kind: String = rules.data.heroes[menu_owner.key].resource
	for i in menu.size():
		var row: Dictionary = menu[i]
		var on := i == picked
		var r := _rows[i]
		var fill := PAPER if on else Color(INK, 0.86)
		var ink := INK if on else PAPER
		if not row.usable:
			ink = Color(ink, 0.45)
		_ticket(r, fill, BRASS if row.usable else Color(BRASS, 0.35), 3.0 if on else 1.5)
		_text(r.position + Vector2(20, 27), tr("Battle.Action." + row.action), 22, ink, true)
		_text(r.position + Vector2(20, 50), effect_text(row.action), 18, Color(ink, ink.a * 0.85))
		var a: Dictionary = rules.data.actions[row.action]
		var cost := int(a.get("gain", 0)) - int(a.get("cost", 0))
		if cost != 0:
			var c: Color = POWER[kind]
			var spot := Vector2(r.end.x - 42, r.get_center().y)
			draw_circle(spot, 20, INK)
			draw_circle(spot, 17.5, c if row.usable else Color(c, 0.35))
			_text(spot + Vector2(-30, 6), "%+d" % cost if cost > 0 else str(-cost), 15 if cost > 0 else 18, INK, true, HORIZONTAL_ALIGNMENT_CENTER, 60)

func _draw_foes() -> void:
	for e in rules.enemies:
		if e.health <= 0 or not actors.has(e.id):
			continue
		var top: Vector3 = actors[e.id].head() + Vector3.UP * 0.28
		if _behind(top):
			continue
		var at := _on_screen(top)
		var wide := 150.0 if e.max > 50 else 104.0
		if at.x < 0 or at.x > size.x:
			continue
		at = at.clamp(Vector2(wide * 0.5 + 20, 60), size - Vector2(wide * 0.5 + 20, 60))
		var hot := marked.has(e)
		_text(at + Vector2(-150, -14), tr("Battle.Enemy." + e.key), 20 if hot else 17, PAPER, true, HORIZONTAL_ALIGNMENT_CENTER, 300, 7)
		_bar(Rect2(at + Vector2(-wide * 0.5, -6), Vector2(wide, 9)), float(e.health) / e.max, _shown.get(e.id, 0.0) / e.max, RED)
	for m: Dictionary in marked:
		var who: NTBattleActor = actors[m.id]
		var mid := who.global_position + Vector3.UP * who.height * 0.5
		if _behind(mid):
			continue
		var c := _on_screen(mid)
		var half := absf(_on_screen(who.head()).y - _on_screen(who.global_position).y) * 0.5
		var k := half * (0.88 + 0.04 * sin(Time.get_ticks_msec() * 0.006))
		for q: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
			var corner := c + q * Vector2(minf(k, half) * 0.8, k)
			for pass_: Array in [[INK, 7.0], [BRASS, 3.5]]:
				draw_polyline(PackedVector2Array([corner - Vector2(q.x * 22, 0), corner, corner - Vector2(0, q.y * 22)]), pass_[0], pass_[1], true)

func _draw_order() -> void:
	if order.is_empty():
		return
	var x := 48.0
	_text(Vector2(x, 54), tr("Battle.Hud.Turns"), 18, PAPER, true, HORIZONTAL_ALIGNMENT_LEFT, -1, 6)
	for i in mini(order.size(), 7):
		var f: Dictionary = order[i]
		var foe := rules.enemies.has(f)
		var d: Dictionary = rules.data.enemies[f.key] if foe else rules.data.heroes[f.key]
		var r := 30.0 if i == 0 else 21.0
		var c := Vector2(x + r + 4, 102)
		draw_circle(c, r + 4, RED if foe else BRASS)
		draw_circle(c, r + 1.5, INK)
		draw_circle(c, r - 1, Color(d.color as String))
		var name_ := tr(("Battle.Enemy." if foe else "Battle.Hero.") + f.key)
		# The first letter tells fighters apart without color.
		_text(c + Vector2(-r, r * 0.33), name_.left(1), 28 if i == 0 else 20, PAPER, true, HORIZONTAL_ALIGNMENT_CENTER, r * 2, 6)
		x += r * 2 + 22
		if i == 0:
			_text(Vector2(x - 8, 110), name_, 24, PAPER, true, HORIZONTAL_ALIGNMENT_LEFT, -1, 7)
			x += _width(name_, 24, true) + 14

func _draw_party() -> void:
	var wide := 250.0
	var n := rules.heroes.size()
	for i in n:
		var h: Dictionary = rules.heroes[i]
		var kind: String = rules.data.heroes[h.key].resource
		var r := Rect2(Vector2(size.x - 40 - (n - i) * (wide + 14), size.y - 128), Vector2(wide, 90))
		var acting: bool = not order.is_empty() and order[0] == h
		_ticket(r, Color(INK, 0.86), BRASS if acting else Color(BRASS, 0.4), 3.0 if acting else 1.5)
		var faint := 1.0 if h.health > 0 else 0.4
		_text(r.position + Vector2(20, 27), tr("Battle.Hero." + h.key), 20, Color(PAPER, faint), true)
		_text(r.position + Vector2(0, 27), "%d / %d" % [h.health, h.max], 18, Color(PAPER, faint), false, HORIZONTAL_ALIGNMENT_RIGHT, wide - 20)
		_bar(Rect2(r.position + Vector2(20, 37), Vector2(wide - 40, 11)), float(h.health) / h.max, _shown.get(h.id, 0.0) / h.max, TEAL)
		_bar(Rect2(r.position + Vector2(20, 58), Vector2(wide - 40, 5)), h.power / 100.0, 0, POWER[kind])
		_text(r.position + Vector2(20, 82), "%s %d" % [tr("Battle.Resource." + kind), h.power], 17, Color(POWER[kind], faint))
		if h.guard != "" and h.health > 0:
			_text(r.position + Vector2(0, 82), tr("Battle.Effect.Half") if h.guard == "half" else tr("Battle.Effect.Avoid"), 14, PAPER, false, HORIZONTAL_ALIGNMENT_RIGHT, wide - 20)

func _draw_ring() -> void:
	if ring_left < 0.0 or not ring_visible:
		return
	var parry: float = rules.data.timing.parry_seconds
	for h: Dictionary in ring_on:
		var who: NTBattleActor = actors[h.id]
		var chest := who.global_position + Vector3.UP * who.height * 0.62
		if _behind(chest):
			continue
		var c := _on_screen(chest)
		var good := ring_left <= parry
		var r := 34.0 + 150.0 * minf(ring_left, 1.2)
		draw_arc(c, 34, 0, TAU, 48, INK, 9, true)
		draw_arc(c, 34, 0, TAU, 48, PAPER, 4, true)
		draw_arc(c, r, 0, TAU, 64, INK, 9, true)
		draw_arc(c, r, 0, TAU, 64, BRASS if good else PAPER, 5 if good else 3, true)

func _draw_popups() -> void:
	for p in _popups:
		if _behind(p.at):
			continue
		var at := _on_screen(p.at) - Vector2(0, 50.0 * (1.0 - exp(-4.0 * p.age)))
		at = at.clamp(Vector2(130, 70), size - Vector2(130, 160))
		var fade := clampf((1.1 - p.age) * 4.0, 0, 1)
		var px := int((46 if p.big else 32) * (1.0 + 0.5 * exp(-14.0 * p.age)))
		draw_string_outline(_bold, at + Vector2(-250, 0), p.text, HORIZONTAL_ALIGNMENT_CENTER, 500, px, 12, Color(INK, fade))
		draw_string(_bold, at + Vector2(-250, 0), p.text, HORIZONTAL_ALIGNMENT_CENTER, 500, px, Color(p.color, fade))

func _draw_keys() -> void:
	var keys: Array = []
	if banner != "":
		return
	if defending:
		var r := Rect2(size.x * 0.5 - 180, size.y - 208, 360, 54)
		_ticket(r, Color(INK, 0.86), BRASS)
		_key(r.position + Vector2(34, 27), "RB" if pad else "E", tr("Battle.Hud.Parry"))
		_key(r.position + Vector2(200, 27), "B" if pad else "Q", tr("Battle.Hud.Dodge"))
	elif not menu.is_empty():
		keys = [["W S", tr("Battle.Hud.Choose")], ["A" if pad else "F", tr("Battle.Hud.Confirm")]]
	elif not marked.is_empty():
		keys = [["A D", tr("Battle.Hud.Target")], ["A" if pad else "F", tr("Battle.Hud.Confirm")], ["B" if pad else "Esc", tr("Battle.Hud.Back")]]
	# With three other hints there is no room for this one beside the heroes' cards.
	if marked.is_empty():
		keys.append(["Tab", tr("Battle.Hud.TestPanel")])
	var x := 48.0
	for k: Array in keys:
		x = _key(Vector2(x, size.y - 60), k[0], k[1]) + 26

func _key(at: Vector2, key: String, text: String) -> float:
	var w := maxf(34, _width(key, 17, true) + 18)
	var r := Rect2(at - Vector2(0, 17), Vector2(w, 34))
	draw_rect(r, INK)
	draw_rect(r.grow(-2), PAPER)
	_text(Vector2(r.position.x, at.y + 6), key, 17, INK, true, HORIZONTAL_ALIGNMENT_CENTER, w)
	_text(Vector2(r.end.x + 9, at.y + 7), text, 20, PAPER, false, HORIZONTAL_ALIGNMENT_LEFT, -1, 6)
	return r.end.x + 9 + _width(text, 20)

func _draw_banner() -> void:
	_text(Vector2(0, size.y * 0.24), banner, 96, PAPER, true, HORIZONTAL_ALIGNMENT_CENTER, size.x, 18)
	if banner_hint != "":
		var w := 60 + _width(banner_hint, 20)
		_key(Vector2(size.x * 0.5 - w * 0.5, size.y - 90), "A" if pad else "F", banner_hint)

func _draw_panel() -> void:
	var r := Rect2(size.x - 420, 40, 380, 36 + panel.size() * 40)
	draw_rect(r, Color(INK, 0.92))
	draw_rect(r, BRASS, false, 2)
	for i in panel.size():
		_key(r.position + Vector2(20, 38 + i * 40), panel[i][0], panel[i][1])
