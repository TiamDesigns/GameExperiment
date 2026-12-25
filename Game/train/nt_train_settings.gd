class_name NTTrainSettings
extends Resource
## How fast the train is and how big its cars are, in meters.

## Top speed in meters per second. A higher value makes the train harder to catch on foot.
@export_range(0.0, 20.0, 0.1) var speed := 4.0
## Number of cars behind the engine. A higher value gives more room and needs more track.
@export_range(0, 12) var carriage_count := 3
## Width of the platforms. A higher value gives more room to fight and needs wider curves.
@export_range(2.0, 15.0, 0.1) var width := 5.0
## Length of one carriage. A higher value gives more room and needs wider curves.
@export_range(3.0, 20.0, 0.1) var carriage_length := 8.0
## Length of the engine with its nose. A higher value needs wider curves.
@export_range(4.0, 30.0, 0.1) var engine_length := 10.5
## Part of the engine in front of its platform. A higher value leaves less room on the engine.
@export_range(0.0, 10.0, 0.1) var engine_nose := 2.5
## Space between two cars. A higher value makes the bridges longer and lets the train take sharper curves.
@export_range(0.2, 5.0, 0.05) var gap := 1.5
## Height of the platforms above the rails. A higher value takes longer to climb.
@export_range(1.0, 8.0, 0.1) var platform_height := 3.0
