class_name NTRouteSite
extends NTRegionSite
## Something that waits beside a preset path. The map shows it, or only a question mark when mist lies over it.

enum Find { MONSTERS, MYSTERY, COAL, FOOD, PARTS, TREASURE, LOOKOUT }

const FIND_NAMES: Array[String] = ["Monsters", "Mystery", "Coal", "Food", "Parts", "Treasure", "Lookout"]
## The place in 3D that stands for each find, because these models are already in the game.
const PLACES: Array[NTRegionSite.Kind] = [NTRegionSite.Kind.NEST, NTRegionSite.Kind.RUIN, NTRegionSite.Kind.COAL,
	NTRegionSite.Kind.SURVIVORS, NTRegionSite.Kind.RAILS, NTRegionSite.Kind.RUIN, NTRegionSite.Kind.LOOKOUT]

var find: Find
## How far along its path it waits, from 0 to 1.
var share := 0.5
## Which group of monsters is here, as a number in the battle's rules. A mystery only has one if it can turn into a fight.
var encounter := 0
## The key of a mystery event in RouteEvents.json, or an empty string.
var event := ""
## True once a mystery turned into a fight.
var is_ambush := false


func _init(new_find: Find, place: Vector2, along: float) -> void:
	super(PLACES[new_find], place, false)
	find = new_find
	share = along


func is_battle() -> bool:
	return find == Find.MONSTERS or is_ambush


## Whether the train has to stop here. Supplies are thrown aboard on the way past.
func needs_stop() -> bool:
	return find == Find.MONSTERS or find == Find.MYSTERY


func get_find_name() -> String:
	return FIND_NAMES[find]
