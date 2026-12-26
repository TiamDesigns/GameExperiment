class_name NTTrackLayingSettings
extends Resource
## The numbers behind track laying, in meters and seconds.

## Top speed of the train. A higher value leaves less time to think.
@export_range(1.0, 20.0, 0.1) var train_speed := 6.0
## Share of the top speed left on dunes. A lower value makes dunes a bigger detour.
@export_range(0.1, 1.0, 0.05) var dune_speed_share := 0.65
## Share of the top speed left on hills. It stands in for the coal and momentum a climb will need.
@export_range(0.1, 1.0, 0.05) var hill_speed_share := 0.5
## Speed of the black fog. Closer to the train's speed makes every stop and detour matter more.
@export_range(0.0, 10.0, 0.1) var fog_speed := 3.0
## How far behind the start of the map the fog begins.
@export_range(0.0, 1000.0, 10.0) var fog_head_start := 220.0
## How much closer the fog comes while you fight.
@export_range(0.0, 500.0, 10.0) var fog_gain_per_battle := 70.0
## Rail the train carries. The crew picks rail up again behind the train, so this limits how far ahead you can lay.
@export_range(300.0, 3000.0, 50.0) var rail_stock := 1600.0
## Rail needed for one meter of bridge.
@export_range(1.0, 5.0, 0.1) var bridge_cost := 2.5
## Rail needed for one meter through rock.
@export_range(1.0, 5.0, 0.1) var rock_cost := 3.0
## How far you can see from the train.
@export_range(20.0, 500.0, 10.0) var sight := 130.0
## Signal flares at the start of a run. Each one uncovers a part of the map.
@export_range(0, 10) var flares := 2
@export_range(20.0, 500.0, 10.0) var flare_sight := 150.0
## How fast time runs while the map is open. 1 is normal, 0 stops the game.
@export_range(0.0, 1.0, 0.05) var map_time_scale := 0.3
## Places with something hidden on them.
@export_range(0, 80) var site_count := 40
## The train meets a place when it passes this close.
@export_range(10.0, 200.0, 5.0) var site_reach := 55.0
