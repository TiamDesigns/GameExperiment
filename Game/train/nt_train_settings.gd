@tool
class_name NTTrainSettings
extends Resource
## How fast the train is and what is on it.

## Top speed in meters per second. A higher value makes the train harder to catch on foot.
@export_range(0.0, 20.0, 0.1) var speed := 4.0
## Number of cars behind the engine. A higher value gives more room and needs more track.
@export_range(0, 12) var carriage_count := 4
## What stands on each carriage, from the front: the boiler or an upgrade station. Leave one empty for an open deck.
@export var stations: Array[PackedScene] = []
## The carriage with a stack of crates on its deck. 0 leaves them out.
@export_range(0, 12) var crates_on_carriage := 2
## Smoke, steam and dust. Turn it off to see the bare model.
@export var has_effects := true
## Paints the train and its smoke for a night scene instead of a day scene.
@export var is_night := false
## The blue spirit light under the train, which only shows during a perfect burn. A higher value is brighter, and 0 turns it off for good.
@export_range(0.0, 4.0, 0.05) var aura_strength := 1.0

# The sizes below are those of the model (Art/Train/README.md), in meters. They aren't sliders, because changing one
# doesn't change the model.

## Width of the decks.
var width := 10.0
## Length of one carriage.
var carriage_length := 16.0
## Length of the engine with its prow.
var engine_length := 24.6
## Part of the engine in front of its deck.
var engine_nose := 8.6
## Space between two cars.
var gap := 0.8
## Height of the decks above the rails.
var platform_height := 4.4


func has_crates_beside(carriage: int) -> bool:
	return carriage == crates_on_carriage
