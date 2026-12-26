class_name NTCoalSettings
extends Resource
## How coal burns, how heavy the train feels, and how much oil helps. The top speed is in the train's own settings.

@export_group("Coal")
## Most coal the engine can hold. A higher value lets players prepare for a longer time away.
@export_range(1, 30) var max_coal := 10
## How long one coal burns with a normal fire. A higher value means less shoveling.
@export_range(0.5, 120.0, 0.5) var seconds_per_coal := 10.0
## How many times longer coal lasts while the train stands still. A higher value makes stopping cheaper.
@export_range(1.0, 50.0, 0.5) var stopped_burn_times := 8.0

@export_group("Momentum")
## Seconds from standing still to top speed. A higher value makes the train feel heavier.
@export_range(0.1, 120.0, 0.5) var speed_up_seconds := 15.0
## Seconds from top speed to standing still after the coal runs out. A higher value forgives an empty fire for longer.
@export_range(0.1, 120.0, 0.5) var coast_seconds := 25.0
## Seconds from top speed to standing still with the brake on. A higher value means braking earlier. Keep it below coast_seconds.
@export_range(0.1, 60.0, 0.5) var brake_seconds := 6.0

@export_group("Peak burn")
## Least coal that can reach peak burn. A higher value makes the blue zone smaller and peak burn harder.
@export_range(0.0, 30.0, 0.5) var peak_min_coal := 5.0
## Most coal that can reach peak burn. More than this smothers the fire. A higher value makes peak burn easier.
@export_range(0.0, 30.0, 0.5) var peak_max_coal := 8.0
## How long the coal must stay in the blue zone before peak burn starts. A higher value makes peak burn harder.
@export_range(0.0, 60.0, 0.5) var peak_build_seconds := 5.0
## How long one coal burns during peak burn. A higher value makes the coal last longer.
@export_range(0.5, 240.0, 0.5) var peak_seconds_per_coal := 25.0
## How many times longer the train coasts while it has extra momentum. A higher value gives more time away from the fire.
@export_range(1.0, 20.0, 0.5) var extra_momentum_times := 4.0
## Seconds of extra momentum saved by each second of peak burn. A higher value rewards short peak burns more.
@export_range(0.0, 10.0, 0.1) var extra_momentum_per_second := 1.0
## Most seconds of extra momentum that can be saved. A higher value rewards long peak burns more.
@export_range(0.0, 240.0, 1.0) var max_extra_momentum_seconds := 40.0

@export_group("Oil")
## Seconds of peak burn from one oil pod, with any amount of coal. A higher value makes oil worth a longer trip.
@export_range(0.0, 120.0, 1.0) var oil_boost_seconds := 20.0
## Most oil pods one hero can carry. They hang on the belt, so they take no room from the coal. A higher value needs fewer trips.
@export_range(1, 10) var max_carried_oil := 2

@export_group("Hills")
## How hard a slope pulls the train down, in meters per second for every second on a slope of 100%. A higher value makes hills harder and rolling back faster. Real gravity is 9.8.
@export_range(0.0, 20.0, 0.1) var hill_pull := 5.0
## How much steeper a slope each coal in the fire can climb, in meters up for every meter forward. A higher value makes a small fire stronger.
@export_range(0.0, 0.1, 0.001) var climb_per_coal := 0.012
## How many times more each coal climbs during peak burn. A higher value makes the blue fire better on hills.
@export_range(1.0, 10.0, 0.1) var peak_climb_times := 2.0
## Part of the brake that is left against a steep slope. A higher value makes the train slide less far. The brake always wins in the end.
@export_range(0.05, 1.0, 0.05) var slide_brake_share := 0.5
## Highest speed downhill or rolling back, as a share of the top speed. A higher value makes hills more dangerous.
@export_range(1.0, 5.0, 0.1) var max_roll_share := 1.5

@export_group("Work")
## Seconds to take or feed each piece while the use button is held. A higher value makes the work slower.
@export_range(0.05, 5.0, 0.05) var seconds_per_piece := 0.35
