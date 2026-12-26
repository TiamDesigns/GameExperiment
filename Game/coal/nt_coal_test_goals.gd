class_name NTCoalTestGoals
extends RefCounted
## Watches a hero and a coal train, and ticks off the steps of the fuel and brake test. It never changes the game.

## The text key of each step on level track, in the order players usually do them.
const COAL_STEPS: Array[String] = [
	"Test.Coal.TakeCoal", "Test.Coal.PickOil", "Test.Coal.FeedFire", "Test.Coal.StopTrain",
	"Test.Coal.FeedStopped", "Test.Coal.DriveOn", "Test.Coal.UseOil"]
## The steps on a hill.
const HILL_STEPS: Array[String] = [
	"Test.Hill.FeedFire", "Test.Hill.StartUp", "Test.Hill.RollBack", "Test.Hill.Brake", "Test.Hill.Crest"]
## A slope counts as a hill from here, in meters up for every meter forward.
const HILL_SLOPE := 0.05

var steps := COAL_STEPS

var done: Dictionary[String, bool] = {}

var _has_moved := false
var _last_coal := 0.0


## Call this on every physics step.
func update(hero: NTHero, drive: NTCoalDrive) -> void:
	var moving := drive.get_speed() > 0.0
	# Coal only ever goes up when someone adds a piece.
	var fed := drive.coal > _last_coal
	_last_coal = drive.coal
	_has_moved = _has_moved or moving

	_tick("Test.Coal.TakeCoal", hero.carried_coal > 0)
	_tick("Test.Coal.PickOil", NTOilPouch.get_count(hero) > 0)
	_tick("Test.Coal.FeedFire", fed)
	# Only a train that was moving can be stopped.
	var stopped := _has_moved and drive.brake_on and not moving
	_tick("Test.Coal.StopTrain", stopped)
	_tick("Test.Coal.FeedStopped", stopped and fed)
	_tick("Test.Coal.DriveOn", done.has("Test.Coal.StopTrain") and moving and not drive.brake_on)
	_tick("Test.Coal.UseOil", drive.oil_seconds > 0.0 and drive.fire == NTCoalDrive.Fire.PEAK)

	_tick("Test.Hill.FeedFire", fed)
	_tick("Test.Hill.StartUp", moving and drive.slope > HILL_SLOPE)
	_tick("Test.Hill.RollBack", drive.is_rolling_back())
	_tick("Test.Hill.Brake", done.has("Test.Hill.RollBack") and drive.brake_on and drive.get_speed() == 0.0)
	# Going down the other side means the whole train made it over.
	_tick("Test.Hill.Crest", done.has("Test.Hill.Brake") and moving and drive.slope < -HILL_SLOPE * 0.5)


func is_done() -> bool:
	return done.size() == steps.size()


func _tick(step: String, passed: bool) -> void:
	if passed and step in steps:
		done[step] = true
