class_name NTTrainMomentum
extends RefCounted
## The train's speed along the track, and what it loses when it smashes through something.
## Momentum is mass times speed. When the train hits an object that stands still, the same momentum is shared
## between the train and the object, so a heavier object or a lighter train means a bigger loss.

## All cars together, in kilograms. Five armored cars, 10 m wide, at about 300 tonnes each. Higher makes obstacles slow the train less.
var mass_kg := 1_500_000.0
## The speed the driver asks for, in metres a second.
var cruise_mps := 16.0
## How quickly the engine wins speed back, in metres a second, every second.
var pull_mps2 := 0.18
var speed_mps := 16.0


## The train hits an object standing on the track. Returns the speed lost, in metres a second.
## Both move on at the same speed afterwards, which is the most the object can take from the train.
func smash(object_mass_kg: float) -> float:
	var before := speed_mps
	speed_mps *= mass_kg / (mass_kg + maxf(object_mass_kg, 0.0))
	return before - speed_mps


## Lets the engine pull for delta seconds. Returns the metres travelled.
func roll(delta: float) -> float:
	var before := speed_mps
	speed_mps = move_toward(speed_mps, cruise_mps, pull_mps2 * delta)
	return (before + speed_mps) * 0.5 * delta
