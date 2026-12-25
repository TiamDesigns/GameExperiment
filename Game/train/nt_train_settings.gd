@tool
class_name NTTrainSettings
extends Resource
## How fast the train is and what is on it.

## Top speed in meters per second. A higher value makes the train harder to catch on foot.
@export_range(0.0, 20.0, 0.1) var speed := 4.0
## Number of cars behind the engine. A higher value gives more room and needs more track.
@export_range(0, 12) var carriage_count := 3
## The upgrade station on each carriage, from the front. Leave one empty for an open deck.
@export var stations: Array[PackedScene] = []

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
