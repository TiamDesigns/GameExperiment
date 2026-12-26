"""Writes testing_area.tscn once: ground, sun, jump course, lens layer and labels."""
import os
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
boxes = []  # name, x, y, z, size x, y, z, tilt
for i, h in enumerate((0.5, 1.0, 1.5, 2.0, 3.0)):
    boxes.append((f"Block{i + 1}", -3 + i * 3.4, h / 2, 26, 2.4, h, 2.4, 0, f"{h:g} m"))
for i, gap in enumerate((2, 3, 4, 5)):
    x = -3 + sum((2, 3, 4, 5)[:i + 1]) + (i + 1) * 2 - 2
    boxes.append((f"Gap{i + 1}", x, 0.5, 30.5, 2, 1, 2, 0, f"{gap} m gap"))
boxes.append(("GapStart", -5, 0.5, 30.5, 2, 1, 2, 0, "Start"))
for i, a in enumerate((15, 30, 45)):
    boxes.append((f"Slope{i + 1}", -14 - i * 3.6, 0.6, 24.5, 3, 0.4, 6, a, f"{a}° slope"))
sub, nodes = [], []
import math
for name, x, y, z, sx, sy, sz, tilt, text in boxes:
    if tilt:
        y = math.sin(math.radians(tilt)) * sz / 2 - 0.15
    c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    sub.append(f'[sub_resource type="BoxMesh" id="mesh_{name}"]\nsize = Vector3({sx}, {sy}, {sz})\nmaterial = SubResource("wood")\n')
    sub.append(f'[sub_resource type="BoxShape3D" id="shape_{name}"]\nsize = Vector3({sx}, {sy}, {sz})\n')
    nodes.append(f'[node name="{name}" type="StaticBody3D" parent="Course"]\ntransform = Transform3D(1, 0, 0, 0, {c:.6g}, {-s:.6g}, 0, {s:.6g}, {c:.6g}, {x:g}, {y:.4g}, {z:g})\n\n[node name="Shape" type="CollisionShape3D" parent="Course/{name}"]\nshape = SubResource("shape_{name}")\n\n[node name="Mesh" type="MeshInstance3D" parent="Course/{name}"]\nmesh = SubResource("mesh_{name}")\n')
    top = (2 * y + 0.7 if tilt else y + sy / 2 + 0.35)
    nodes.append(f'[node name="{name}Label" type="Label3D" parent="Course"]\ntransform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, {x:g}, {top:.4g}, {z - (3 if tilt else 0):g})\nbillboard = 1\nmodulate = Color(1, 0.95, 0.85, 1)\noutline_modulate = Color(0.1, 0.07, 0.125, 1)\ntext = "{text}"\nfont_size = 72\noutline_size = 20\npixel_size = 0.008\n')
def text(name, body):
    return f'[node name="{name}" type="Label" parent="Interface"]\ntheme_override_colors/font_color = Color(1, 0.96, 0.9, 1)\ntheme_override_colors/font_outline_color = Color(0.1, 0.07, 0.125, 1)\ntheme_override_constants/outline_size = 6\ntheme_override_font_sizes/font_size = 15\ntheme_override_styles/normal = SubResource("label_back")\n{body}'
scene = f'''[gd_scene format=3]

[ext_resource type="Script" path="res://testing_area/nt_testing_area.gd" id="main"]
[ext_resource type="PackedScene" path="res://testing_area/world/test_town.tscn" id="town"]
[ext_resource type="PackedScene" path="res://track/track.tscn" id="track"]
[ext_resource type="PackedScene" path="res://train/train.tscn" id="moving_train"]
[ext_resource type="Shader" path="res://testing_area/shaders/ground.gdshader" id="ground"]
[ext_resource type="Shader" path="res://testing_area/shaders/lens.gdshader" id="lens"]

[sub_resource type="ShaderMaterial" id="ground_material"]
shader = ExtResource("ground")

[sub_resource type="PlaneMesh" id="ground_mesh"]
size = Vector2(1000, 1000)

[sub_resource type="WorldBoundaryShape3D" id="ground_shape"]

[sub_resource type="StyleBoxFlat" id="label_back"]
content_margin_left = 10.0
content_margin_top = 6.0
content_margin_right = 10.0
content_margin_bottom = 6.0
bg_color = Color(0.085, 0.065, 0.11, 0.62)
corner_radius_top_left = 5
corner_radius_top_right = 5
corner_radius_bottom_right = 5
corner_radius_bottom_left = 5

[sub_resource type="ShaderMaterial" id="lens_material"]
shader = ExtResource("lens")

[sub_resource type="StandardMaterial3D" id="wood"]
resource_name = "TestWood"
albedo_color = Color(0.5, 0.36, 0.3, 1)

[sub_resource type="Environment" id="environment"]
background_mode = 1
ambient_light_source = 2
fog_sky_affect = 0.0
glow_blend_mode = 0
glow_bloom = 0.0
ssao_radius = 1.5
adjustment_enabled = true

{chr(10).join(sub)}
[node name="TestingArea" type="Node3D"]
script = ExtResource("main")

[node name="WorldEnvironment" type="WorldEnvironment" parent="."]
environment = SubResource("environment")

[node name="Sun" type="DirectionalLight3D" parent="."]
shadow_enabled = true
directional_shadow_max_distance = 130.0

[node name="Ground" type="StaticBody3D" parent="."]

[node name="Shape" type="CollisionShape3D" parent="Ground"]
shape = SubResource("ground_shape")

[node name="Mesh" type="MeshInstance3D" parent="Ground"]
material_override = SubResource("ground_material")
mesh = SubResource("ground_mesh")

[node name="TestTown" parent="." instance=ExtResource("town")]

[node name="MovingTrack" parent="." instance=ExtResource("track")]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0.24, 190)

[node name="MovingTrain" parent="." node_paths=PackedStringArray("track") instance=ExtResource("moving_train")]
track = NodePath("../MovingTrack")

[node name="ParkedTrack" parent="." instance=ExtResource("track")]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0.24, 14)
points = PackedVector3Array(-74, 0, 0, 60, 0, 0)
closed = false

[node name="ParkedTrain" parent="." node_paths=PackedStringArray("track") instance=ExtResource("moving_train")]
track = NodePath("../ParkedTrack")

[node name="Course" type="Node3D" parent="."]

{chr(10).join(nodes)}
[node name="Lens" type="CanvasLayer" parent="."]
layer = 5

[node name="Picture" type="ColorRect" parent="Lens"]
material = SubResource("lens_material")
anchors_preset = 15
anchor_right = 1.0
anchor_bottom = 1.0
mouse_filter = 2

[node name="Interface" type="CanvasLayer" parent="."]
layer = 10

{text("Stats", "offset_left = 16.0" + chr(10) + "offset_top = 12.0" + chr(10))}
{text("Help", "anchor_top = 1.0" + chr(10) + "anchor_bottom = 1.0" + chr(10) + "offset_left = 16.0" + chr(10) + "offset_top = -70.0" + chr(10) + "offset_bottom = -12.0" + chr(10))}
{text("Message", "offset_left = 16.0" + chr(10) + "offset_top = 180.0" + chr(10))}'''
open(os.path.join(HERE, "testing_area.tscn"), "w", newline="\n").write(scene)
