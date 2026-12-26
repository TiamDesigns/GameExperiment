class_name NTTrainEffects
extends Node3D
## The smoke, steam, dust and spirit light of one car. The effects are TiamDesigns's, from Art/GodotLook.
##
## They are made for a train that faces -Z, so this node is turned to match. Smoke gets thin where it would hide a hero.

const FOLDER := "res://train_look/effects/"
const CLEAR_VIEW: Script = preload("res://train_look/clear_view.gd")
const HERO_GROUP := &"hero"
## The steam beside the engine's chimney leans back, so it shows.
const ENGINE_STEAM_LEAN := 0.9

var _time := "Day"
var _has_spirit_light := false
var _smoke := Node3D.new()
var _dust: Node3D


func _init(is_night := false, has_spirit_light := false) -> void:
	_time = "Night" if is_night else "Day"
	_has_spirit_light = has_spirit_light
	basis = NTModel.GLB_TO_GAME
	_smoke.set_script(CLEAR_VIEW)
	_smoke.set("hero_group", HERO_GROUP)


func _ready() -> void:
	# The script on this node looks for its emitters when it enters the tree, so it comes last.
	add_child(_smoke)


## Adds the chimney and valve of the engine. The places are in the car's space.
func add_engine(chimney: Transform3D, valve: Transform3D) -> void:
	_add(_smoke, "FX_Smoke" + _time, chimney.origin, 1.0)
	_add(_smoke, "FX_Steam" + _time, valve.origin, 1.35, ENGINE_STEAM_LEAN)
	_add_ground_effects("FX_SpiritEngine")


## Adds the chimney and valves of the boiler on a carriage. The places are in the car's space.
func add_boiler(chimney: Transform3D, valves: Array[Transform3D]) -> void:
	_add(_smoke, "FX_Smoke" + _time, chimney.origin, 0.75)
	for valve in valves:
		_add(_smoke, "FX_Steam" + _time, valve.origin, 1.2)


## Adds what every carriage has.
func add_carriage() -> void:
	_add_ground_effects("FX_SpiritCarriage")


## Raises dust only while the train moves.
func set_moving(is_moving: bool) -> void:
	if _dust == null or not is_inside_tree() or _dust.get("autoplay") == is_moving:
		return
	_dust.set("autoplay", is_moving)
	_dust.call("play" if is_moving else "stop_root")


func _add_ground_effects(spirit_light: String) -> void:
	if _has_spirit_light:
		_add(self, spirit_light, Vector3.ZERO, 1.0)
	else:
		_dust = _add(self, "FX_Dust", Vector3.ZERO, 1.0)
		_dust.set("autoplay", false)


func _add(parent: Node3D, effect: String, place: Vector3, size: float, lean := 0.0) -> Node3D:
	var emitter := ClassDB.instantiate("EffekseerEmitter3D") as Node3D
	emitter.name = effect
	emitter.set("effect", load(FOLDER + effect + ".efkefc"))
	emitter.set("autoplay", true)
	emitter.position = NTModel.GLB_TO_GAME.inverse() * place
	emitter.rotation.x = lean
	emitter.scale = Vector3.ONE * size
	parent.add_child(emitter)
	return emitter
