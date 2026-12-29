class_name NTCoalEngine
extends Node
## Makes a train run on coal. It gives the train its coal drive and builds the fire, brake lever and oil funnel on the engine.
## Put it after the train in a level.

const DARK := Color(0.2, 0.2, 0.24)
const METAL := Color(0.8, 0.8, 0.84)
const HANDLE := Color(0.9, 0.25, 0.2)
const COPPER := Color(0.8, 0.45, 0.25)
## Behind the fence around the fire, the lever stands on the left of the deck and the funnel on the right, off the walking lane.
const SIDE_SPOT := Vector3(-5.2, 0.0, 2.6)
## Half the length (X) and width (Y) of the hole in the deck, inside its fence.
const HOLE_HALF_SIZE := Vector2(2.4, 1.2)
## The pieces of coal lie this far above the bottom of the pit, half sunk into the bed that is part of the model.
const COAL_LIFT := 0.55
const LEVER_DEGREES := 35.0

@export var train: NTTrain
@export var settings: NTCoalSettings

var drive: NTCoalDrive
var looks: NTFireLooks
var fire_spot: NTEngineSpot
var brake_spot: NTEngineSpot
var oil_spot: NTEngineSpot

var _lever := Node3D.new()


func _ready() -> void:
	if settings == null:
		settings = NTCoalSettings.new()
	drive = NTCoalDrive.new(train.settings.speed, settings)
	train.drive = drive

	var engine := train.get_car(0)
	looks = NTFireLooks.new()
	looks.drive = drive
	looks.furnace = train.furnace
	engine.add_child(looks)
	# The hole is longer than it is wide, so the rows of coal lie along the train.
	looks.rotation.y = PI * 0.5
	looks.global_position = train.get_fire_position() + Vector3.UP * COAL_LIFT

	fire_spot = _add_spot(NTEngineSpot.Job.FEED_COAL, train.get_fuel_drop())
	fire_spot.half_size = HOLE_HALF_SIZE
	fire_spot.repeat_seconds = settings.seconds_per_piece
	brake_spot = _add_spot(NTEngineSpot.Job.BRAKE, train.get_platform_transform(0) * (SIDE_SPOT * Vector3(1.0, 1.0, -1.0)))
	oil_spot = _add_spot(NTEngineSpot.Job.ADD_OIL, train.get_platform_transform(0) * SIDE_SPOT)
	_build_lever()
	_build_funnel()


func _process(delta: float) -> void:
	# The lever tilts forward to drive and back to brake.
	var wanted := deg_to_rad(LEVER_DEGREES if drive.brake_on else -LEVER_DEGREES)
	_lever.rotation.z = lerpf(_lever.rotation.z, wanted, minf(1.0, 12.0 * delta))


func _add_spot(job: NTEngineSpot.Job, place: Vector3) -> NTEngineSpot:
	var spot := NTEngineSpot.new()
	spot.job = job
	spot.train = train
	spot.drive = drive
	train.get_car(0).add_child(spot)
	spot.global_position = place
	return spot


func _build_lever() -> void:
	NTLook.add_box(brake_spot, Vector3(0.0, 0.1, 0.0), Vector3(0.7, 0.2, 0.4), DARK)
	_lever.position.y = 0.2
	brake_spot.add_child(_lever)
	NTLook.add_box(_lever, Vector3(0.0, 0.6, 0.0), Vector3(0.12, 1.2, 0.12), METAL)
	NTLook.add_box(_lever, Vector3(0.0, 1.25, 0.0), Vector3(0.3, 0.3, 0.3), HANDLE)


func _build_funnel() -> void:
	var pipe := CylinderMesh.new()
	pipe.top_radius = 0.1
	pipe.bottom_radius = 0.1
	pipe.height = 0.6
	NTLook.add_mesh(oil_spot, pipe, Vector3(0.0, 0.3, 0.0), COPPER)
	var cone := CylinderMesh.new()
	cone.top_radius = 0.35
	cone.bottom_radius = 0.1
	cone.height = 0.35
	NTLook.add_mesh(oil_spot, cone, Vector3(0.0, 0.75, 0.0), COPPER)
	var oil := CylinderMesh.new()
	oil.top_radius = 0.28
	oil.bottom_radius = 0.28
	oil.height = 0.04
	NTLook.add_mesh(oil_spot, oil, Vector3(0.0, 0.92, 0.0), NTOilPouch.POD, 0.0)
