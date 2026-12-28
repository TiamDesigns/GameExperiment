class_name NTRouteIcons
## Pen drawings for what waits beside a path, and for the supplies. Every kind has its own shape as well as its color.


## Draws a place. An unknown one is a question mark in mist, and a mystery that is certain has a second ring.
static func draw_site(on: CanvasItem, site: NTRouteSite, known: bool, at: Vector2, radius: float, style: NTMapStyle) -> void:
	if not known:
		on.draw_circle(at, radius * 1.25, style.panel, true, -1.0, true)
		on.draw_circle(at, radius * 1.25, style.ink, false, 2.0, true)
		_write_middle(on, "?", at, roundi(radius * 1.7), style.ink)
		return
	match site.find:
		NTRouteSite.Find.MONSTERS:
			NTMapIcons.draw_site(on, NTRegionSite.Kind.NEST, at, radius, style)
		NTRouteSite.Find.COAL:
			NTMapIcons.draw_site(on, NTRegionSite.Kind.COAL, at, radius, style)
		NTRouteSite.Find.LOOKOUT:
			NTMapIcons.draw_site(on, NTRegionSite.Kind.LOOKOUT, at, radius, style)
		NTRouteSite.Find.FOOD:
			_draw_ring(on, at, radius, style.find, style)
			draw_supply(on, "food", at, radius, style.find, style.paper)
		NTRouteSite.Find.PARTS:
			_draw_ring(on, at, radius, style.find, style)
			draw_supply(on, "parts", at, radius, style.find, style.paper)
		NTRouteSite.Find.TREASURE:
			_draw_ring(on, at, radius, style.highlight, style)
			_draw_chest(on, at, radius, style.highlight, style.paper)


static func draw_supply(on: CanvasItem, supply: String, at: Vector2, r: float, color: Color, back: Color) -> void:
	match supply:
		"coal":
			_shape(on, at, r, [Vector2(-0.8, 0.55), Vector2(-0.5, -0.1), Vector2(-0.1, -0.15), Vector2(0.05, -0.6), Vector2(0.5, -0.45), Vector2(0.8, 0.55)], color)
		"food":
			# A loaf with two cuts.
			_shape(on, at, r, [Vector2(-0.8, 0.45), Vector2(-0.85, 0.0), Vector2(-0.5, -0.45), Vector2(0.5, -0.45), Vector2(0.85, 0.0), Vector2(0.8, 0.45)], color)
			for x: float in [-0.25, 0.25]:
				on.draw_line(at + Vector2(x - 0.12, 0.05) * r, at + Vector2(x + 0.12, -0.4) * r, back, r * 0.14, true)
		"parts":
			for index in 8:
				var way := Vector2.from_angle(index * TAU / 8.0)
				on.draw_line(at + way * r * 0.4, at + way * r * 0.85, color, r * 0.28, true)
			on.draw_circle(at, r * 0.58, color, true, -1.0, true)
			on.draw_circle(at, r * 0.24, back, true, -1.0, true)
		"gold":
			on.draw_circle(at, r * 0.75, color, true, -1.0, true)
			on.draw_circle(at, r * 0.52, back, false, r * 0.12, true)


static func _draw_ring(on: CanvasItem, at: Vector2, radius: float, color: Color, style: NTMapStyle) -> void:
	on.draw_circle(at, radius * 1.25, style.paper, true, -1.0, true)
	on.draw_circle(at, radius * 1.25, color, false, 2.0, true)


static func _draw_chest(on: CanvasItem, at: Vector2, r: float, color: Color, back: Color) -> void:
	_shape(on, at, r, [Vector2(-0.75, 0.6), Vector2(-0.75, -0.25), Vector2(-0.5, -0.6), Vector2(0.5, -0.6), Vector2(0.75, -0.25), Vector2(0.75, 0.6)], color)
	on.draw_line(at + Vector2(-0.75, -0.1) * r, at + Vector2(0.75, -0.1) * r, back, r * 0.14, true)
	on.draw_circle(at + Vector2(0.0, 0.05) * r, r * 0.2, back, true, -1.0, true)


static func _shape(on: CanvasItem, at: Vector2, radius: float, points: Array[Vector2], color: Color) -> void:
	var shape := PackedVector2Array()
	for point in points:
		shape.append(at + point * radius)
	on.draw_colored_polygon(shape, color)


static func _write_middle(on: CanvasItem, words: String, middle: Vector2, font_size: int, color: Color) -> void:
	var width := NTTrackText.BOLD.get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x
	on.draw_string(NTTrackText.BOLD, middle + Vector2(-width * 0.5, font_size * 0.36), words, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, color)
