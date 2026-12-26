class_name NTHeroCameraSettings
extends Resource
## How the camera follows the heroes. Changes show at once while the game runs.

## Distance to the heroes at the start, in meters. A higher value shows more ground and makes heroes smaller.
@export_range(3.0, 100.0, 0.5) var distance := 25.0
## Closest distance for zooming in. A higher value keeps more of the train in view.
@export_range(3.0, 50.0, 0.5) var closest_distance := 15.0
## Furthest distance for zooming out. A higher value shows more of the train and makes heroes smaller.
@export_range(5.0, 150.0, 1.0) var furthest_distance := 82.0
## How steeply the camera looks down. A higher value is closer to a map view.
@export_range(20.0, 85.0, 1.0) var down_angle_degrees := 50.0
## Width of the view. A higher value shows more ground and bends the edges of the picture more.
@export_range(20.0, 100.0, 1.0) var field_of_view_degrees := 60.0
## How quickly the camera catches up. A higher value follows more tightly and feels stiffer.
@export_range(0.5, 20.0, 0.1) var follow_speed := 6.0
