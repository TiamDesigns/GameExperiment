class_name NTHeroSettings
extends Resource
## How a hero moves and works around the train, in meters and seconds.

## How fast a hero runs. A higher value makes it easier to catch the train. Keep it above the train's speed.
@export_range(0.0, 15.0, 0.1) var run_speed := 6.0
## How quickly a hero reaches full speed and stops. A higher value feels more direct.
@export_range(5.0, 100.0, 1.0) var acceleration := 40.0
## How much a hero can steer in the air, as a share of steering on the ground.
@export_range(0.0, 1.0, 0.05) var air_control := 0.25
## How fast a hero climbs. A higher value gets them on and off sooner.
@export_range(0.5, 10.0, 0.1) var climb_speed := 3.0
## How fast a jump starts. A higher value jumps higher.
@export_range(0.0, 12.0, 0.1) var jump_speed := 4.2
## How strongly a hero falls. A higher value makes jumps shorter and heavier.
@export_range(1.0, 40.0, 0.1) var gravity := 13.7
## How fast a hero turns to where they run, in degrees per second.
@export_range(90.0, 2000.0, 10.0) var turn_speed := 900.0
## How far a hero can reach a ladder or something to use. A higher value is more forgiving.
@export_range(0.2, 4.0, 0.1) var reach := 1.4
## Most coal a hero can carry. A higher value needs fewer trips outside.
@export_range(1, 20) var max_carried_coal := 8
