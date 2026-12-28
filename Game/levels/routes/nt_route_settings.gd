class_name NTRouteSettings
extends NTTrackLayingSettings
## The numbers behind a trip on preset paths.

@export_group("Supplies")
## Coal in the bunker at the start, on top of what is in the fire. A higher value forgives a long detour.
@export_range(0, 60) var first_coal := 10
## Meals at the start. A higher value lets the train pass by food for longer.
@export_range(0, 60) var first_food := 8
## Spare parts at the start. Each one takes the place of one bit of damage.
@export_range(0, 30) var first_parts := 3
## Gold at the start.
@export_range(0, 30) var first_gold := 2
## Riding seconds that one meal lasts. A higher value makes food matter less.
@export_range(1.0, 120.0, 1.0) var seconds_per_meal := 22.0
## Share of the top speed left when the crew is hungry. A lower value punishes empty shelves more.
@export_range(0.1, 1.0, 0.05) var hungry_speed_share := 0.7
## Share of the top speed left when the train is damaged and there are no parts.
@export_range(0.1, 1.0, 0.05) var damaged_speed_share := 0.7

@export_group("Finds")
## What one bag of places holds, in the order monsters, mystery, coal, food, parts, treasure, lookout.
@export var finds_in_bag: Array[int] = [5, 5, 3, 2, 2, 2, 1]
## How often a second place waits beside a path. A higher value makes trips busier.
@export_range(0.0, 1.0, 0.05) var second_place_chance := 0.4
@export_range(0, 30) var coal_per_seam := 7
@export_range(0, 30) var food_per_camp := 5
@export_range(0, 30) var parts_per_wreck := 2
@export_range(0, 30) var gold_per_treasure := 4
## Gold, parts and coal for a won battle.
@export var battle_loot: Dictionary[String, int] = {"gold": 2, "parts": 1, "coal": 2}
## Damage the train takes when a battle is lost.
@export_range(0, 10) var damage_per_lost_battle := 2
## Groups of monsters in the battle's rules that have models.
@export_range(1, 20) var encounter_count := 6

@export_group("Mist")
## Clear patches in the mist at the start. A higher value shows more of what waits.
@export_range(0, 60) var clear_patches := 15
## Smallest and biggest radius of a clear patch, in meters.
@export var patch_radius := Vector2(60.0, 120.0)
