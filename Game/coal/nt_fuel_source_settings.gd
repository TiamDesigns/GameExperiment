class_name NTFuelSourceSettings
extends Resource
## One kind of place where fuel is found.

enum Fuel { COAL, OIL }
enum Shape { BOX, MINING_CART, OIL_PLANT }

## What is found here.
@export var fuel := Fuel.COAL
## Which placeholder shape it has.
@export var shape := Shape.BOX
## Pieces of fuel in a full source. A higher value means fewer places to visit.
@export_range(1, 40) var pieces := 4
## Seconds until an empty source is full again. A higher value sends players to other places. 0 means it stays empty.
@export_range(0.0, 1000.0, 5.0) var refill_seconds := 90.0
