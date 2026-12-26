class_name NTEngineSpot
extends NTUsable
## A place on the engine's platform where a hero feeds the fire, adds oil or pulls the brake.

enum Job { FEED_COAL, ADD_OIL, BRAKE }

var job := Job.FEED_COAL
var train: NTTrain
var drive: NTCoalDrive
## Half the length (X) and width (Y) of the thing, in meters. Reach is measured from its edge, so heroes can work from every side.
var half_size := Vector2.ZERO


func can_use(hero: NTHero) -> bool:
	if hero.train != train or hero.get_car_stood_on() != 0:
		return false
	var way := global_transform.affine_inverse() * hero.global_position
	var beside := Vector2(maxf(0.0, absf(way.x) - half_size.x), maxf(0.0, absf(way.z) - half_size.y))
	if beside.length() > hero.settings.reach:
		return false
	match job:
		Job.FEED_COAL:
			return hero.carried_coal > 0
		Job.ADD_OIL:
			return NTOilPouch.get_count(hero) > 0
	return true


func get_use_text() -> String:
	match job:
		Job.FEED_COAL:
			return "Coal.Use.Feed" if drive.has_room() else "Coal.Use.Full"
		Job.ADD_OIL:
			if drive.can_add_oil():
				return "Coal.Use.AddOil"
			return "Coal.Use.OilBurning" if drive.coal > 0.0 else "Coal.Use.OilNeedsCoal"
	return "Coal.Use.ReleaseBrake" if drive.brake_on else "Coal.Use.PullBrake"


func _work(hero: NTHero) -> void:
	match job:
		Job.FEED_COAL:
			if drive.has_room() and hero.drop_coal():
				drive.add_coal()
		Job.ADD_OIL:
			if drive.can_add_oil() and NTOilPouch.drop_from(hero):
				drive.add_oil()
		Job.BRAKE:
			drive.brake_on = not drive.brake_on
