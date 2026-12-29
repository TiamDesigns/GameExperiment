class_name NTTrackBuildingSettings
extends Resource
## How the track builds itself in front of the train. Changes show at once while the game runs.
##
## The work happens in a stretch that moves along with the train, so it always goes as fast as the train does.

@export_group("Distance")
## Finished track in front of the tip of the train, in meters. A higher value looks safer and less exciting.
@export_range(0.0, 40.0, 0.5) var finished_ahead := 1.5
## Extra finished track for every meter per second of speed. A higher value keeps the work further away from a fast train.
@export_range(0.0, 2.0, 0.05) var finished_ahead_per_speed := 0.15
## Length of the stretch that is being built, in meters. A higher value shows more pieces at once, and each takes longer.
## It can't be shorter, because a bar of rail is 8.4 m and has to lie before its first spikes are hit.
@export_range(22.0, 60.0, 0.5) var work_length := 22.0
## Extra length of that stretch for every meter per second of speed. A higher value keeps the pieces readable at high speed.
@export_range(0.0, 2.0, 0.05) var work_length_per_speed := 0.3

@export_group("Time")
## The longest one row takes in front of a slow train, in seconds. A higher value lets the work slow down further.
@export_range(1.0, 30.0, 0.1) var slowest_seconds := 11.0
## The longest one row takes after the train has stopped, in seconds. A higher value leaves pieces in the air for longer.
@export_range(1.0, 20.0, 0.1) var standing_seconds := 5.0
## The shortest one row takes, in seconds. It only matters when track is laid right in front of the train.
@export_range(0.1, 3.0, 0.05) var fastest_seconds := 0.6

@export_group("Look")
## The light that the pieces come out of.
@export var light := Color(1.0, 0.72, 0.28)
## How bright that light is. 0 turns it off.
@export_range(0.0, 8.0, 0.1) var light_strength := 2.4
## How high the pieces appear above the ground, in meters. A higher value makes them fall further.
@export_range(0.5, 6.0, 0.1) var drop_height := 2.4
## How much larger the spikes are before they are hit. At 1 they can hardly be seen from the game's camera.
@export_range(1.0, 5.0, 0.1) var spike_size := 2.6
