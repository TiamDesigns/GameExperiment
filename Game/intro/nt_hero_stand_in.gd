class_name NTHeroStandIn
## Makes the four stand-in heroes. Each has the one big shape from docs/design/hero-classes, so the classes can't be mixed up.
## Feet are at 0 and they face +Z, like the finished models that will replace them.

const SKIN := Color(0.50, 0.33, 0.24)
const SOOT := Color(0.085, 0.08, 0.095)
const LEATHER := Color(0.23, 0.135, 0.085)
const BRASS := Color(0.62, 0.41, 0.17)
const STEEL := Color(0.30, 0.33, 0.39)


static func make(hero: String) -> ArrayMesh:
	var maker := NTShapeMaker.new()
	match hero:
		"warrior":
			_make_warrior(maker)
		"rogue":
			_make_rogue(maker)
		"mage":
			_make_mage(maker)
		_:
			_make_priest(maker)
	return maker.make_mesh()


## A wide block: a boiler carried on the back, and a coal shovel.
static func _make_warrior(maker: NTShapeMaker) -> void:
	for side: float in [-1.0, 1.0]:
		maker.paint(SOOT)
		_limb(maker, [Vector3(side * 0.17, 0.88, 0.0), Vector3(side * 0.23, 0.5, 0.05), Vector3(side * 0.25, 0.12, 0.0)], [0.17, 0.135, 0.12])
		_boot(maker, Vector3(side * 0.26, 0.0, 0.03), 1.25)
	# A leather apron over a barrel of a body.
	maker.paint(Color(0.33, 0.13, 0.075))
	maker.lathe(Transform3D.IDENTITY, [Vector2(0.36, 0.44), Vector2(0.35, 0.62), Vector2(0.33, 0.85), Vector2(0.37, 1.08), Vector2(0.42, 1.30), Vector2(0.34, 1.48), Vector2(0.14, 1.56)], 24, Vector2(1.0, 0.72))
	maker.paint(LEATHER)
	maker.lathe(Transform3D.IDENTITY, [Vector2(0.355, 0.82), Vector2(0.365, 0.86), Vector2(0.365, 0.93), Vector2(0.355, 0.96)], 24, Vector2(1.02, 0.76))
	maker.paint(BRASS)
	maker.box_at(Vector3(0.0, 0.89, 0.28), Vector3(0.15, 0.12, 0.04))
	for side: float in [-1.0, 1.0]:
		maker.paint(LEATHER)
		maker.tube(NTShapeMaker.bend([Vector3(side * 0.16, 0.92, 0.27), Vector3(side * 0.20, 1.25, 0.30), Vector3(side * 0.22, 1.50, 0.12), Vector3(side * 0.22, 1.50, -0.12)]), NTShapeMaker.spread([0.035, 0.035], 19), 8, 0.5)
		# Shoulder plates cut from boiler steel.
		maker.paint(STEEL)
		maker.ball(Vector3(side * 0.47, 1.40, 0.0), Vector3(0.36, 0.30, 0.40), Basis(Vector3.BACK, side * -0.45))
		maker.paint(BRASS)
		maker.ball(Vector3(side * 0.56, 1.44, 0.13), Vector3.ONE * 0.06)
	# The right hand holds the shovel, the left is a fist on the hip.
	maker.paint(SKIN.darkened(0.12))
	_limb(maker, [Vector3(-0.46, 1.34, 0.02), Vector3(-0.60, 1.08, 0.08), Vector3(-0.60, 1.05, 0.30)], [0.125, 0.105, 0.085])
	_limb(maker, [Vector3(0.46, 1.34, 0.02), Vector3(0.66, 1.08, -0.02), Vector3(0.43, 0.93, 0.20)], [0.125, 0.105, 0.085])
	maker.paint(LEATHER.darkened(0.2))
	maker.ball(Vector3(-0.60, 1.05, 0.33), Vector3(0.17, 0.19, 0.18))
	maker.ball(Vector3(0.41, 0.92, 0.23), Vector3(0.18, 0.17, 0.17))
	maker.paint(Color(0.34, 0.23, 0.15))
	maker.tube([Vector3(-0.62, 0.38, 0.36), Vector3(-0.59, 1.62, 0.33)], [0.03, 0.03], 8)
	maker.tube([Vector3(-0.70, 1.64, 0.33), Vector3(-0.48, 1.64, 0.33)], [0.032, 0.032], 8)
	maker.paint(STEEL.lightened(0.12))
	maker.box(Transform3D(Basis(Vector3.RIGHT, -0.10), Vector3(-0.62, 0.22, 0.37)), Vector3(0.34, 0.42, 0.045), 0.82)
	# Head: a thick neck, a sooty beard, and a stoker's cap with goggles.
	maker.paint(SKIN)
	maker.ball(Vector3(0.0, 1.70, 0.03), Vector3(0.25, 0.30, 0.27))
	maker.paint(Color(0.13, 0.075, 0.06))
	maker.ball(Vector3(0.0, 1.60, 0.09), Vector3(0.27, 0.25, 0.22))
	maker.paint(Color(0.17, 0.15, 0.17))
	maker.lathe(Transform3D(Basis(Vector3.RIGHT, -0.08), Vector3(0.0, 1.76, 0.01)), [Vector2(0.145, 0.0), Vector2(0.165, 0.05), Vector2(0.16, 0.12), Vector2(0.09, 0.17), Vector2(0.0, 0.18)], 18)
	maker.paint(LEATHER)
	maker.box(Transform3D(Basis(Vector3.RIGHT, 0.25), Vector3(0.0, 1.775, 0.17)), Vector3(0.24, 0.025, 0.12))
	for side: float in [-1.0, 1.0]:
		maker.paint(BRASS)
		maker.ball(Vector3(side * 0.058, 1.735, 0.150), Vector3(0.10, 0.10, 0.05))
		maker.paint(Color(1.0, 0.50, 0.14), 0.7)
		maker.ball(Vector3(side * 0.058, 1.735, 0.170), Vector3(0.065, 0.065, 0.03))
	# The boiler: wider than the body, with a fire door on each end and two short chimneys.
	maker.paint(Color(0.42, 0.17, 0.085))
	var lying := Transform3D(Basis(Vector3.BACK, PI * 0.5), Vector3(0.0, 1.38, -0.42))
	maker.lathe(lying, [Vector2(0.0, -0.50), Vector2(0.25, -0.48), Vector2(0.29, -0.40), Vector2(0.29, 0.40), Vector2(0.25, 0.48), Vector2(0.0, 0.50)], 22)
	maker.paint(BRASS)
	for band: float in [-0.36, 0.0, 0.36]:
		maker.lathe(lying, [Vector2(0.29, band - 0.03), Vector2(0.315, band - 0.025), Vector2(0.315, band + 0.025), Vector2(0.29, band + 0.03)], 22)
	for side: float in [-1.0, 1.0]:
		maker.paint(Color(1.0, 0.36, 0.07), 1.9)
		maker.box_at(Vector3(side * 0.18, 1.665, -0.40), Vector3(0.20, 0.03, 0.10))
		maker.box_at(Vector3(side * 0.505, 1.38, -0.42), Vector3(0.03, 0.17, 0.17))
		maker.paint(SOOT.lightened(0.08))
		maker.lathe(Transform3D(Basis(Vector3.BACK, side * -0.16), Vector3(side * 0.36, 1.60, -0.44)), [Vector2(0.075, 0.0), Vector2(0.07, 0.34), Vector2(0.10, 0.38), Vector2(0.10, 0.44), Vector2(0.06, 0.44)], 14)


## A comma: a small lean body and one very long scarf.
static func _make_rogue(maker: NTShapeMaker) -> void:
	var cloth := Color(0.105, 0.13, 0.17)
	for side: float in [-1.0, 1.0]:
		maker.paint(Color(0.15, 0.14, 0.17))
		_limb(maker, [Vector3(side * 0.09, 0.84, 0.0), Vector3(side * 0.15, 0.47, 0.09 + side * 0.04), Vector3(side * 0.17, 0.12, side * 0.09)], [0.105, 0.075, 0.055])
		maker.paint(LEATHER)
		maker.lathe(Transform3D(Basis.IDENTITY, Vector3(side * 0.17, 0.08, side * 0.09)), [Vector2(0.065, 0.0), Vector2(0.07, 0.24), Vector2(0.085, 0.30), Vector2(0.06, 0.30)], 14)
		_boot(maker, Vector3(side * 0.17, 0.0, side * 0.09 + 0.02), 0.85)
	maker.paint(cloth)
	maker.lathe(Transform3D(Basis(Vector3.RIGHT, 0.10), Vector3(0.0, 0.0, -0.06)), [Vector2(0.21, 0.66), Vector2(0.175, 0.86), Vector2(0.15, 0.98), Vector2(0.19, 1.18), Vector2(0.215, 1.30), Vector2(0.16, 1.42), Vector2(0.07, 1.47)], 20, Vector2(1.0, 0.68))
	# Short torn coat tails.
	for index in 7:
		var angle := lerpf(-1.9, 1.9, index / 6.0) + PI
		var out := Vector3(sin(angle), 0.0, cos(angle) * 0.8)
		maker.paint(cloth.lightened(0.03 * (index % 3)), 0.0, 0.25)
		maker.tube([out * 0.15 + Vector3(0.0, 0.92, 0.0), out * 0.25 + Vector3(0.0, 0.68, -0.02), out * 0.31 + Vector3(0.0, 0.44 - 0.06 * (index % 2), -0.05)], [0.09, 0.10, 0.015], 8, 0.25, Vector3(out.z, 0.0, -out.x))
	maker.paint(LEATHER)
	maker.lathe(Transform3D.IDENTITY, [Vector2(0.165, 0.93), Vector2(0.18, 0.95), Vector2(0.18, 1.0), Vector2(0.165, 1.02)], 18, Vector2(1.02, 0.78))
	maker.tube(NTShapeMaker.bend([Vector3(-0.17, 1.36, 0.10), Vector3(0.0, 1.16, 0.185), Vector3(0.16, 0.98, 0.10)]), NTShapeMaker.spread([0.03, 0.03], 13), 8, 0.4)
	maker.paint(BRASS)
	maker.box_at(Vector3(0.0, 0.975, 0.145), Vector3(0.07, 0.06, 0.03))
	# One hand on the hip, the other tosses a stolen signal key.
	maker.paint(cloth.lightened(0.05))
	_limb(maker, [Vector3(0.22, 1.32, 0.03), Vector3(0.40, 1.10, -0.02), Vector3(0.22, 0.98, 0.10)], [0.075, 0.06, 0.048])
	_limb(maker, [Vector3(-0.22, 1.32, 0.03), Vector3(-0.34, 1.08, 0.09), Vector3(-0.32, 1.20, 0.32)], [0.075, 0.06, 0.048])
	maker.paint(LEATHER.darkened(0.15))
	maker.ball(Vector3(0.21, 0.97, 0.12), Vector3(0.10, 0.10, 0.10))
	maker.ball(Vector3(-0.32, 1.22, 0.35), Vector3(0.10, 0.10, 0.11))
	maker.paint(STEEL.lightened(0.35))
	maker.tube([Vector3(-0.32, 1.26, 0.36), Vector3(-0.35, 1.50, 0.40)], [0.02, 0.003], 6, 0.35)
	# A hood pulled low over a masked face with two bright eyes.
	maker.paint(SOOT)
	maker.ball(Vector3(0.0, 1.60, 0.07), Vector3(0.20, 0.25, 0.21))
	maker.paint(cloth.darkened(0.1))
	var hood := Transform3D(Basis(Vector3.RIGHT, 0.22), Vector3(0.0, 1.43, -0.02))
	maker.lathe(hood, [Vector2(0.15, 0.0), Vector2(0.17, 0.10), Vector2(0.165, 0.20), Vector2(0.125, 0.285), Vector2(0.06, 0.325), Vector2(0.0, 0.335)], 20, Vector2(1.0, 1.08))
	maker.tube(NTShapeMaker.bend([Vector3(0.0, 1.71, -0.02), Vector3(0.0, 1.73, -0.17), Vector3(0.0, 1.62, -0.29)]), NTShapeMaker.spread([0.11, 0.07, 0.012], 13), 12)
	maker.paint(Color(0.55, 1.0, 0.86), 1.5)
	for side: float in [-1.0, 1.0]:
		maker.box(Transform3D(Basis(Vector3.BACK, side * 0.28), Vector3(side * 0.05, 1.605, 0.215)), Vector3(0.052, 0.016, 0.02))
	# The scarf goes around the neck, over one shoulder and away on the wind.
	var teal := Color(0.055, 0.50, 0.43)
	maker.paint(teal)
	maker.lathe(Transform3D(Basis(Vector3.RIGHT, 0.12), Vector3(0.0, 1.38, 0.02)), [Vector2(0.12, 0.0), Vector2(0.185, 0.02), Vector2(0.20, 0.08), Vector2(0.17, 0.14), Vector2(0.12, 0.15)], 20, Vector2(1.0, 0.95))
	maker.paint(teal, 0.0, 1.0)
	var tail := NTShapeMaker.bend([Vector3(0.10, 1.46, -0.10), Vector3(0.36, 1.62, -0.26), Vector3(0.68, 1.55, -0.30), Vector3(0.88, 1.24, -0.26), Vector3(0.86, 0.88, -0.22), Vector3(0.66, 0.60, -0.20)], 7)
	maker.tube(tail, NTShapeMaker.spread([0.016, 0.028, 0.037, 0.037, 0.026, 0.004], tail.size()), 12, 4.5, Vector3.BACK)


## A ribbon: a tall narrow coat, a round cap, and one long ticket that hides the face.
static func _make_mage(maker: NTShapeMaker) -> void:
	var coat := Color(0.10, 0.135, 0.27)
	for side: float in [-1.0, 1.0]:
		_boot(maker.paint(SOOT), Vector3(side * 0.11, 0.0, 0.07), 0.95)
	maker.paint(coat)
	maker.lathe(Transform3D.IDENTITY, [Vector2(0.33, 0.07), Vector2(0.30, 0.30), Vector2(0.235, 0.70), Vector2(0.18, 1.02), Vector2(0.20, 1.22), Vector2(0.225, 1.38), Vector2(0.17, 1.50), Vector2(0.09, 1.55)], 26, Vector2(1.0, 0.76))
	# The coat's hem, collar and front edge are gold braid.
	maker.paint(BRASS)
	maker.lathe(Transform3D.IDENTITY, [Vector2(0.332, 0.07), Vector2(0.342, 0.09), Vector2(0.338, 0.13), Vector2(0.325, 0.15)], 26, Vector2(1.0, 0.77))
	maker.tube([Vector3(0.05, 1.42, 0.165), Vector3(0.05, 1.02, 0.148), Vector3(0.05, 0.70, 0.187), Vector3(0.05, 0.12, 0.255)], [0.014, 0.014, 0.014, 0.014], 6)
	for index in 4:
		maker.ball(Vector3(-0.04, 1.32 - index * 0.13, 0.172 - 0.008 * index), Vector3.ONE * 0.035)
	maker.paint(coat.darkened(0.25))
	maker.lathe(Transform3D.IDENTITY, [Vector2(0.10, 1.47), Vector2(0.145, 1.52), Vector2(0.155, 1.62), Vector2(0.14, 1.62)], 20, Vector2(1.0, 0.95))
	# A short cape widens the shoulders a little.
	maker.paint(coat.lightened(0.06), 0.0, 0.1)
	maker.lathe(Transform3D.IDENTITY, [Vector2(0.325, 1.06), Vector2(0.30, 1.20), Vector2(0.27, 1.36), Vector2(0.18, 1.49), Vector2(0.11, 1.53)], 24, Vector2(1.0, 0.74))
	maker.paint(BRASS)
	maker.lathe(Transform3D.IDENTITY, [Vector2(0.327, 1.055), Vector2(0.334, 1.07), Vector2(0.330, 1.095), Vector2(0.318, 1.10)], 24, Vector2(1.0, 0.75))
	# One arm raises a guard's lamp on a staff, the other holds the ticket punch.
	maker.paint(coat)
	_limb(maker, [Vector3(-0.22, 1.36, 0.02), Vector3(-0.40, 1.12, 0.10), Vector3(-0.44, 1.24, 0.30)], [0.085, 0.085, 0.075])
	_limb(maker, [Vector3(0.22, 1.36, 0.02), Vector3(0.33, 1.06, 0.03), Vector3(0.24, 0.96, 0.26)], [0.085, 0.085, 0.075])
	maker.paint(Color(0.72, 0.70, 0.66))
	maker.ball(Vector3(-0.45, 1.26, 0.34), Vector3.ONE * 0.105)
	maker.ball(Vector3(0.23, 0.96, 0.30), Vector3.ONE * 0.10)
	maker.paint(STEEL.lightened(0.2))
	maker.tube([Vector3(0.23, 0.98, 0.33), Vector3(0.21, 1.04, 0.44)], [0.022, 0.014], 6)
	maker.paint(SOOT.lightened(0.10))
	maker.tube([Vector3(-0.47, 0.03, 0.36), Vector3(-0.445, 1.80, 0.35)], [0.019, 0.019], 8)
	maker.tube(NTShapeMaker.bend([Vector3(-0.445, 1.78, 0.35), Vector3(-0.47, 1.93, 0.36), Vector3(-0.58, 1.95, 0.38), Vector3(-0.63, 1.86, 0.39)]), NTShapeMaker.spread([0.017, 0.012], 19), 6)
	_lantern(maker, Vector3(-0.63, 1.64, 0.39), 0.95, Color(1.0, 0.72, 0.22))
	# The head stays dark. Nobody sees the Inspector's face.
	maker.paint(SOOT)
	maker.ball(Vector3(0.0, 1.70, 0.02), Vector3(0.23, 0.28, 0.24))
	maker.paint(coat.darkened(0.1))
	maker.lathe(Transform3D(Basis.IDENTITY, Vector3(0.0, 1.77, 0.0)), [Vector2(0.13, 0.0), Vector2(0.14, 0.05), Vector2(0.185, 0.10), Vector2(0.19, 0.145), Vector2(0.15, 0.175), Vector2(0.0, 0.185)], 24)
	maker.paint(BRASS)
	maker.lathe(Transform3D(Basis.IDENTITY, Vector3(0.0, 1.77, 0.0)), [Vector2(0.135, 0.005), Vector2(0.147, 0.01), Vector2(0.147, 0.04), Vector2(0.138, 0.045)], 24)
	maker.paint(SOOT)
	maker.lathe(Transform3D(Basis(Vector3.RIGHT, 0.32), Vector3(0.0, 1.775, 0.055)), [Vector2(0.0, 0.012), Vector2(0.155, 0.0), Vector2(0.0, -0.004)], 20, Vector2(0.95, 1.0))
	maker.paint(Color(0.93, 0.70, 0.20), 0.12, 0.18)
	var ticket := NTShapeMaker.bend([Vector3(0.0, 1.80, 0.17), Vector3(0.0, 1.72, 0.215), Vector3(0.0, 1.50, 0.235), Vector3(0.0, 1.22, 0.265), Vector3(0.0, 0.98, 0.33)], 5)
	maker.tube(ticket, NTShapeMaker.spread([0.075, 0.075], ticket.size()), 4, 0.08, Vector3.RIGHT)
	maker.paint(Color(0.25, 0.06, 0.05), 0.0, 0.18)
	maker.box(Transform3D(Basis(Vector3.RIGHT, -0.08), Vector3(0.0, 1.50, 0.246)), Vector3(0.014, 0.26, 0.008))
	maker.box(Transform3D(Basis(Vector3.RIGHT, -0.08), Vector3(0.0, 1.56, 0.243)), Vector3(0.075, 0.016, 0.008))
	maker.box(Transform3D(Basis(Vector3.RIGHT, -0.08), Vector3(0.0, 1.46, 0.251)), Vector3(0.075, 0.016, 0.008))


## A ring of lights: a bell-shaped robe under three lanterns on a bent pole.
static func _make_priest(maker: NTShapeMaker) -> void:
	var robe := Color(0.43, 0.40, 0.50)
	var veil := Color(0.21, 0.165, 0.33)
	maker.paint(robe)
	maker.lathe(Transform3D.IDENTITY, [Vector2(0.47, 0.0), Vector2(0.45, 0.10), Vector2(0.37, 0.38), Vector2(0.27, 0.76), Vector2(0.205, 1.04), Vector2(0.215, 1.22), Vector2(0.225, 1.36), Vector2(0.15, 1.49), Vector2(0.07, 1.53)], 28, Vector2(1.0, 0.84))
	maker.paint(veil)
	maker.lathe(Transform3D.IDENTITY, [Vector2(0.472, 0.0), Vector2(0.482, 0.02), Vector2(0.462, 0.11), Vector2(0.445, 0.12)], 28, Vector2(1.0, 0.85))
	# A stole down the front.
	for side: float in [-1.0, 1.0]:
		maker.tube([Vector3(side * 0.10, 1.47, 0.08), Vector3(side * 0.095, 1.30, 0.185), Vector3(side * 0.085, 1.02, 0.182), Vector3(side * 0.10, 0.66, 0.262), Vector3(side * 0.11, 0.34, 0.335)], [0.05, 0.052, 0.05, 0.058, 0.062], 8, 0.22, Vector3.RIGHT)
	maker.paint(BRASS)
	maker.lathe(Transform3D.IDENTITY, [Vector2(0.21, 1.0), Vector2(0.222, 1.015), Vector2(0.222, 1.05), Vector2(0.212, 1.065)], 24, Vector2(1.03, 0.90))
	for side: float in [-1.0, 1.0]:
		maker.box(Transform3D(Basis(Vector3.RIGHT, 0.2), Vector3(side * 0.108, 0.36, 0.348)), Vector3(0.09, 0.02, 0.02))
	# Wide sleeves, and both hands around a small lamp.
	for side: float in [-1.0, 1.0]:
		maker.paint(robe.darkened(0.08))
		_limb(maker, [Vector3(side * 0.21, 1.35, 0.02), Vector3(side * 0.36, 1.10, 0.08), Vector3(side * 0.15, 1.03, 0.30)], [0.085, 0.10, 0.125])
		maker.paint(SKIN.lightened(0.08))
		maker.ball(Vector3(side * 0.055, 1.03, 0.37), Vector3(0.09, 0.09, 0.09))
	_lantern(maker, Vector3(0.0, 1.03, 0.42), 0.8, Color(0.80, 0.66, 1.0))
	# A long veil around a calm face in shadow.
	maker.paint(SKIN.darkened(0.55))
	maker.ball(Vector3(0.0, 1.655, 0.055), Vector3(0.19, 0.25, 0.20))
	maker.paint(veil)
	maker.lathe(Transform3D(Basis.IDENTITY, Vector3(0.0, 0.0, -0.045)), [Vector2(0.235, 1.20), Vector2(0.215, 1.36), Vector2(0.165, 1.50), Vector2(0.155, 1.62), Vector2(0.155, 1.72), Vector2(0.115, 1.81), Vector2(0.0, 1.85)], 24, Vector2(1.0, 0.92))
	maker.paint(BRASS)
	maker.lathe(Transform3D(Basis(Vector3.RIGHT, -0.12), Vector3(0.0, 1.74, -0.04)), [Vector2(0.150, 0.0), Vector2(0.162, 0.008), Vector2(0.160, 0.035), Vector2(0.148, 0.04)], 24, Vector2(1.0, 0.95))
	# The pole rises behind the back and bends out over both shoulders.
	maker.paint(Color(0.24, 0.17, 0.13))
	maker.tube([Vector3(0.0, 0.70, -0.27), Vector3(0.0, 2.16, -0.27)], [0.024, 0.024], 8)
	var bow := NTShapeMaker.bend([Vector3(-0.66, 1.86, -0.15), Vector3(-0.42, 2.10, -0.23), Vector3(0.0, 2.19, -0.27), Vector3(0.42, 2.10, -0.23), Vector3(0.66, 1.86, -0.15)], 6)
	maker.tube(bow, NTShapeMaker.spread([0.014, 0.026, 0.014], bow.size()), 8)
	var light := Color(0.74, 0.60, 1.0)
	maker.paint(BRASS)
	for side: float in [-1.0, 1.0]:
		maker.tube([Vector3(side * 0.66, 1.86, -0.15), Vector3(side * 0.66, 1.72, -0.15)], [0.007, 0.007], 5)
		_lantern(maker, Vector3(side * 0.66, 1.52, -0.15), 1.15, light)
	_lantern(maker, Vector3(0.0, 2.22, -0.27), 1.15, light)


static func _limb(maker: NTShapeMaker, joints: PackedVector3Array, radii: PackedFloat32Array) -> void:
	var line := NTShapeMaker.bend(joints, 6)
	maker.tube(line, NTShapeMaker.spread(radii, line.size()), 12)
	maker.ball(joints[0], Vector3.ONE * radii[0] * 2.0)
	maker.ball(joints[-1], Vector3.ONE * radii[-1] * 2.0)


static func _boot(maker: NTShapeMaker, at: Vector3, size: float) -> void:
	maker.ball(at + Vector3(0.0, 0.07, -0.01) * size, Vector3(0.17, 0.18, 0.19) * size)
	maker.ball(at + Vector3(0.0, 0.05, 0.09) * size, Vector3(0.16, 0.11, 0.24) * size)
	maker.box_at(at + Vector3(0.0, 0.012, 0.045) * size, Vector3(0.14, 0.024, 0.28) * size)


## A small railway lantern. The place is the bottom of it.
static func _lantern(maker: NTShapeMaker, at: Vector3, size: float, light: Color) -> void:
	var place := Transform3D(Basis.from_scale(Vector3.ONE * size), at)
	maker.paint(BRASS.darkened(0.35))
	maker.lathe(place, [Vector2(0.0, 0.0), Vector2(0.075, 0.0), Vector2(0.075, 0.03), Vector2(0.05, 0.04)], 12)
	maker.lathe(place, [Vector2(0.06, 0.145), Vector2(0.085, 0.15), Vector2(0.05, 0.20), Vector2(0.02, 0.21), Vector2(0.0, 0.215)], 12)
	maker.paint(light, 1.05)
	maker.lathe(place, [Vector2(0.045, 0.035), Vector2(0.062, 0.07), Vector2(0.062, 0.11), Vector2(0.045, 0.15)], 12)
