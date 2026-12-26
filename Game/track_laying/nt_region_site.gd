class_name NTRegionSite
extends RefCounted
## A place on the map where something waits for the train.

enum Kind { NEST, AMBUSH, SURVIVORS, COAL, RAILS, LOOKOUT, RUIN }

const NAMES: Array[String] = ["Nest", "Ambush", "Survivors", "Coal", "Rails", "Lookout", "Ruin"]

var kind: Kind
var at: Vector2
## True when the old map shows a question mark here. Other places are a complete surprise.
var hinted := false
var visited := false


func _init(new_kind: Kind, place: Vector2, is_hinted: bool) -> void:
	kind = new_kind
	at = place
	hinted = is_hinted


func is_battle() -> bool:
	return kind == Kind.NEST or kind == Kind.AMBUSH


func get_text_key(part: String) -> String:
	return "Track.Site.%s.%s" % [NAMES[kind], part]
