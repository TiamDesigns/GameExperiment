extends NTTest
## Tests how the track is drawn along the line.


func test_rails_meet_in_the_sharpest_bend() -> void:
	var circle := PackedVector3Array()
	for index in 72:
		circle.append(Vector3(cos(TAU * index / 72.0), 0.0, sin(TAU * index / 72.0)) * NTTrack.SMALLEST_RADIUS)
	var track := add_track()
	track.set_track_points(circle, true)
	var widest := 0.0
	# A rail piece runs from the front of the model to its back.
	var rails := _find_places(track, "Track_Rail")
	for index in rails.size():
		var end := rails[index] * Vector3(0.0, 0.0, -NTTrack.SLEEPER_SPACING * 0.5)
		var nearest := INF
		for other in rails:
			nearest = minf(nearest, end.distance_to(other * Vector3(0.0, 0.0, NTTrack.SLEEPER_SPACING * 0.5)))
		widest = maxf(widest, nearest)
	note("the ends of two rail pieces are at most %.1f cm apart" % (widest * 100.0))
	check(rails.size() > 1000, "both sets of tracks have rails")
	check(widest < 0.03, "the rails have no gaps in the sharpest bend")


func test_nothing_sticks_out_above_the_rails() -> void:
	var track := add_track()
	for part in NTTrack.SLEEPERS + NTTrack.BEDS + ["Track_Rail", "Track_Joint", "Track_Rod"]:
		var top := track._get_mesh(part).get_aabb().end.y
		check(top < 0.005, "%s stays below the wheels" % part)


func test_laid_track_stays_put_when_the_line_grows() -> void:
	var curve := Curve3D.new()
	for index in 11:
		curve.add_point(Vector3(index * 10.0, 0.0, 0.0))
	var track := add_track()
	track.use_curve(curve)
	var before := _find_places(track, "Track_Sleeper_A")
	curve.add_point(Vector3(113.0, 0.0, 0.0))
	track.refresh()
	var after := _find_places(track, "Track_Sleeper_A")
	check(after.size() > before.size(), "the new part gets sleepers")
	var moved := 0
	for place in before:
		# The last few sleepers before the old end may still move.
		if place.origin.x < 97.0 and not after.any(func(other: Transform3D) -> bool: return other.is_equal_approx(place)):
			moved += 1
	check(moved == 0, "%d sleepers that were already there moved" % moved)


func _find_places(track: NTTrack, part: String) -> Array[Transform3D]:
	var places: Array[Transform3D] = []
	for block in track._places:
		places.append_array(block[part])
	return places
