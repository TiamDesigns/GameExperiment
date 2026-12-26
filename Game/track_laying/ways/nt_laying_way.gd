class_name NTLayingWay
extends RefCounted
## One way to lay track. The map screen passes on what the player does and draws what this shows.
## Every way ends in the same place: a proposal that the trip checks and lays. So the ways can be swapped during a trip.

var run: NTTrackRun
## The place on the map the player points at, in meters.
var pointer := Vector2.ZERO


func _init(new_run: NTTrackRun) -> void:
	run = new_run


## Returns the start of this way's text keys.
func get_text_key() -> String:
	return ""


## Called when the way is chosen, and whenever the end of the track or the known map changed.
func refresh() -> void:
	pass


## The player points at a place on the map.
func point_at(at: Vector2) -> void:
	pointer = at


## The player presses the main button on the map. Returns true if track was laid.
func press() -> bool:
	return false


## The player lets go of the main button. Returns true if track was laid.
func release() -> bool:
	return false


## Steps to the next option, or the one before for -1.
func change_option(_step: int) -> void:
	pass


## The second button: turns a piece over, or changes the crew's orders.
func flip() -> void:
	pass


## Returns everything to draw. The chosen one is the best guess of what pressing the button would lay.
func get_proposals() -> Array[NTTrackProposal]:
	return []


func get_chosen() -> NTTrackProposal:
	return null


## Returns a line to draw as a sketch, or an empty one.
func get_sketch() -> PackedVector2Array:
	return PackedVector2Array()
