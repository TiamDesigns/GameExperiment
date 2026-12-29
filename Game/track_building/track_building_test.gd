extends Node3D
## A level to watch the track build itself at different speeds, from the game's camera or from close by.

const SPEEDS: Array[float] = [0.0, 3.0, 6.0, 12.0, 20.0]
const SPEEDING_UP := 4.0

@export var first_speed := 6.0

var wanted_speed := 0.0

var _view := 0

@onready var _train: NTTrain = $Train
@onready var _track: NTTrack = $Track
@onready var _builder: NTTrackBuilder = $TrackBuilder
@onready var _hero: NTHero = $Hero
@onready var _close_camera: Camera3D = $CloseCamera
@onready var _label: Label = $Panel/Margin/Label


func _ready() -> void:
	for locale: String in ["en", "zh"]:
		TranslationServer.add_translation(load("res://track_building/text/build_text.%s.translation" % locale) as Translation)
	wanted_speed = first_speed
	_train.drive.speed = first_speed
	# On the engine's deck, in front of the fence around the fire.
	_hero.global_position = _train.get_platform_transform(0) * Vector3(6.0, 0.05, 2.5)
	_hero.reset_physics_interpolation()
	($HeroCamera as NTHeroCamera).jump_to_targets()


func _physics_process(delta: float) -> void:
	_train.drive.speed = move_toward(_train.drive.speed, wanted_speed, SPEEDING_UP * delta)


func _process(_delta: float) -> void:
	_place_close_camera()
	_label.text = "\n".join([tr("Test.Build.Title"),
		tr("Test.Build.Speed").format({"speed": "%.1f" % _train.get_speed()}),
		tr("Test.Build.Numbers").format({"finished": "%.1f" % _builder.get_finished_ahead(), "work": "%.1f" % _builder.get_work_ahead()}),
		tr("Test.Build.Camera"), tr("Test.Heroes.Controls")])


## View 0 is the game's camera, 1 looks at the work from the side, 2 looks ahead over the front of the train, and 3 is close to the spikes.
func use_view(view: int) -> void:
	_view = view
	($HeroCamera as Camera3D).current = view == 0
	_close_camera.current = view != 0
	_place_close_camera()


func _place_close_camera() -> void:
	if _view == 0:
		return
	var ahead: float = [0.0, 17.0, 14.0, 6.0][_view]
	var middle := _track.get_point_at(_train.front_distance + ahead)
	var along := NTTrack.basis_along(_track.get_point_at(_train.front_distance + ahead + 1.0) - _track.get_point_at(_train.front_distance + ahead - 1.0))
	var place: Vector3 = [Vector3.ZERO, Vector3(4.0, 8.0, 19.0), Vector3(-19.0, 10.0, 0.0), Vector3(-1.5, 2.4, 9.5)][_view]
	_close_camera.look_at_from_position(middle + along * place, middle + along * Vector3(2.0, 0.3, 3.0 if _view == 3 else 0.0))


func _unhandled_key_input(event: InputEvent) -> void:
	if not event.is_pressed() or event.is_echo():
		return
	var key := (event as InputEventKey).physical_keycode
	if key >= KEY_1 and key < KEY_1 + SPEEDS.size():
		wanted_speed = SPEEDS[key - KEY_1]
	elif key == KEY_V:
		use_view((_view + 1) % 4)
	elif key == KEY_L:
		TranslationServer.set_locale("en" if TranslationServer.get_locale().begins_with("zh") else "zh")
