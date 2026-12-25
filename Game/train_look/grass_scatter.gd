@tool
extends MultiMeshInstance3D
## Scatters small grass tufts when the scene opens. The grass shader hides the ones that land on bare ground.

## Higher is thicker grass.
@export var tufts := 5200
@export var area := Rect2(-46, -28, 74, 74)
@export var ground_height := -0.26
## Nothing is planted this close to the railway, in metres.
@export var rail_gap := 10.0
@export var seed_number := 11

func _ready() -> void:
	var r := RandomNumberGenerator.new()
	r.seed = seed_number
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 9:
		var a := r.randf() * TAU
		var out := Vector3(cos(a), 0, sin(a))
		var root := out * r.randf() * 0.14
		var side := Vector3(-sin(a), 0, cos(a)) * 0.045
		var height := r.randf_range(0.25, 0.55)
		var points := [root - side, root + side, root + out * height * 0.5 + Vector3.UP * height]
		for k in 3:
			st.set_normal(Vector3.UP)
			st.set_uv(Vector2(0, 1.0 if k == 2 else 0.0))
			st.add_vertex(points[k])
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.mesh = st.commit()
	mm.instance_count = tufts
	for i in tufts:
		var x := r.randf_range(area.position.x, area.end.x)
		if absf(x) < rail_gap:
			x = signf(x) * r.randf_range(rail_gap, rail_gap + 12.0)
		var z := r.randf_range(area.position.y, area.end.y)
		var b := Basis(Vector3.UP, r.randf() * TAU).scaled(Vector3.ONE * r.randf_range(0.6, 1.3))
		mm.set_instance_transform(i, Transform3D(b, Vector3(x, ground_height - 0.02, z)))
		mm.set_instance_color(i, Color(r.randf(), 0, 0))
	multimesh = mm
