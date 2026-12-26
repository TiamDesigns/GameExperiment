class_name NTMapIcons
## Small pen drawings for the map. Each kind has its own shape, so nobody has to tell colors apart.


## Draws a place. The radius is in pixels.
static func draw_site(on: CanvasItem, kind: NTRegionSite.Kind, at: Vector2, radius: float, style: NTMapStyle) -> void:
	var battle := kind == NTRegionSite.Kind.NEST or kind == NTRegionSite.Kind.AMBUSH
	var color := style.danger if battle else style.find
	on.draw_circle(at, radius * 1.25, style.paper, true, -1.0, true)
	on.draw_circle(at, radius * 1.25, color, false, 2.0, true)
	var r := radius
	match kind:
		NTRegionSite.Kind.NEST:
			# A horned head.
			_shape(on, at, r, [Vector2(-0.75, -0.8), Vector2(-0.35, -0.3), Vector2(0.35, -0.3), Vector2(0.75, -0.8), Vector2(0.7, 0.15), Vector2(0.0, 0.8), Vector2(-0.7, 0.15)], color)
			for side: float in [-1.0, 1.0]:
				on.draw_circle(at + Vector2(side * 0.28, 0.08) * r, r * 0.13, style.paper, true, -1.0, true)
		NTRegionSite.Kind.AMBUSH:
			for side: float in [-1.0, 1.0]:
				on.draw_line(at + Vector2(-0.65 * side, -0.65) * r, at + Vector2(0.65 * side, 0.65) * r, color, r * 0.26, true)
				on.draw_line(at + Vector2(0.15 * side, 0.55) * r, at + Vector2(0.6 * side, 0.12) * r, color, r * 0.2, true)
		NTRegionSite.Kind.SURVIVORS:
			for offset: float in [-0.4, 0.4]:
				on.draw_circle(at + Vector2(offset, -0.35) * r, r * 0.25, color, true, -1.0, true)
				_shape(on, at + Vector2(offset * r, 0.0), r, [Vector2(-0.32, 0.65), Vector2(-0.25, 0.0), Vector2(0.25, 0.0), Vector2(0.32, 0.65)], color)
		NTRegionSite.Kind.COAL:
			_shape(on, at, r, [Vector2(-0.8, 0.55), Vector2(-0.5, -0.1), Vector2(-0.1, -0.15), Vector2(0.05, -0.6), Vector2(0.5, -0.45), Vector2(0.8, 0.55)], color)
		NTRegionSite.Kind.RAILS:
			for side: float in [-0.35, 0.35]:
				on.draw_line(at + Vector2(side, -0.75) * r, at + Vector2(side, 0.75) * r, color, r * 0.16, true)
			for step in 4:
				on.draw_line(at + Vector2(-0.65, -0.55 + step * 0.37) * r, at + Vector2(0.65, -0.55 + step * 0.37) * r, color, r * 0.14, true)
		NTRegionSite.Kind.LOOKOUT:
			_shape(on, at, r, [Vector2(-0.45, 0.75), Vector2(-0.25, -0.2), Vector2(0.25, -0.2), Vector2(0.45, 0.75)], color)
			_shape(on, at, r, [Vector2(-0.6, -0.25), Vector2(-0.45, -0.7), Vector2(0.45, -0.7), Vector2(0.6, -0.25)], color)
		NTRegionSite.Kind.RUIN:
			for side: float in [-0.5, 0.0, 0.5]:
				var top := -0.55 if side < 0.4 else -0.05
				on.draw_line(at + Vector2(side, top) * r, at + Vector2(side, 0.6) * r, color, r * 0.24, true)
			on.draw_line(at + Vector2(-0.75, 0.65) * r, at + Vector2(0.75, 0.65) * r, color, r * 0.18, true)


static func draw_town(on: CanvasItem, at: Vector2, radius: float, style: NTMapStyle) -> void:
	on.draw_circle(at, radius * 1.5, Color(style.highlight, 0.35), true, -1.0, true)
	on.draw_circle(at, radius * 1.15, style.panel, true, -1.0, true)
	_shape(on, at, radius, [Vector2(-0.7, 0.6), Vector2(-0.7, -0.05), Vector2(-0.2, -0.45), Vector2(-0.2, -0.85), Vector2(0.2, -0.85), Vector2(0.2, -0.45), Vector2(0.7, -0.05), Vector2(0.7, 0.6)], style.highlight)
	on.draw_circle(at + Vector2(0.0, 0.1) * radius, radius * 0.18, style.panel, true, -1.0, true)


static func draw_train(on: CanvasItem, line: PackedVector2Array, style: NTMapStyle) -> void:
	if line.size() < 2:
		return
	on.draw_polyline(line, style.paper, 15.0, true)
	on.draw_polyline(line, style.danger, 10.0, true)
	var front := line[line.size() - 1]
	var ahead := (front - line[line.size() - 2]).normalized()
	var side := ahead.orthogonal()
	on.draw_colored_polygon(PackedVector2Array([front + ahead * 13.0, front + side * 8.0, front - side * 8.0]), style.danger)


static func draw_flag(on: CanvasItem, at: Vector2, color: Color) -> void:
	on.draw_line(at, at + Vector2(0.0, -30.0), color, 3.0, true)
	on.draw_colored_polygon(PackedVector2Array([at + Vector2(0.0, -30.0), at + Vector2(22.0, -23.0), at + Vector2(0.0, -15.0)]), color)
	on.draw_circle(at, 4.0, color, true, -1.0, true)


static func _shape(on: CanvasItem, at: Vector2, radius: float, points: Array[Vector2], color: Color) -> void:
	var shape := PackedVector2Array()
	for point in points:
		shape.append(at + point * radius)
	on.draw_colored_polygon(shape, color)
