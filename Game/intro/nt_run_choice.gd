class_name NTRunChoice
extends RefCounted
## What the players chose in the intro: difficulty, number of players and heroes. Later scenes read NTRunChoice.current.

## The choice for the run that is starting. A scene started without the intro gets the normal difficulty and one player.
static var current := NTRunChoice.new()

var difficulty := NTIntroSettings.get_values()["first_difficulty"] as String
var player_count := 1
## The hero of each player, in order, such as "warrior". Empty until somebody has chosen.
var heroes: Array[String] = []


## Returns what the game's normal fog speed is multiplied by. Higher is harder.
func get_fog_speed() -> float:
	return float(NTIntroSettings.get_difficulty(difficulty)["fog_speed"])


## Returns what the normal health and damage of enemies are multiplied by. Higher is harder.
func get_enemy_strength() -> float:
	return float(NTIntroSettings.get_difficulty(difficulty)["enemy_strength"])


## Returns what the normal amount of fuel is multiplied by. Higher is easier.
func get_fuel() -> float:
	return float(NTIntroSettings.get_difficulty(difficulty)["fuel"])
