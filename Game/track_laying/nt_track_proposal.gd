class_name NTTrackProposal
extends RefCounted
## A piece of track that isn't laid yet, with everything the player should know before laying it.

enum Problem { NONE, TOO_SHORT, OFF_THE_MAP, NO_WAY_ON, CROSSES_TRACK, NOT_ENOUGH_RAIL }

const PROBLEM_KEYS: Array[String] = ["", "Track.Problem.TooShort", "Track.Problem.OffTheMap", "Track.Problem.NoWayOn", "Track.Problem.CrossesTrack", "Track.Problem.NotEnoughRail"]

## Points 5 meters apart, without the end of the track they join.
var line := PackedVector2Array()
var problem := Problem.NONE
## A text key that names it, or an empty string.
var name_key := ""

var length := 0.0
## Rail it needs, as far as the player can know.
var rail := 0.0
## Time the train needs to cross it, in seconds.
var seconds := 0.0
## Meters over bridges, through rock, over dunes and over hills, as far as the player can know.
var bridge := 0.0
var rock := 0.0
var dunes := 0.0
var hills := 0.0
## Share of the line over ground nobody has looked at, from 0 to 1.
var unknown_share := 0.0
## Question marks and known places the train will pass.
var hints := 0


func is_legal() -> bool:
	return problem == Problem.NONE


func get_end() -> Vector2:
	return line[line.size() - 1]
