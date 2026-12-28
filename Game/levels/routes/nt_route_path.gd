class_name NTRoutePath
extends RefCounted
## One preset path between two junctions. The land is made with it, so the player can pick it but never change it.

## Junctions as Vector2i(column, number in the column).
var from := Vector2i.ZERO
var to := Vector2i.ZERO
## Points about NTTrackShapes.STEP apart. The first point after the junction comes first.
var line := PackedVector2Array()
var sites: Array[NTRouteSite] = []
