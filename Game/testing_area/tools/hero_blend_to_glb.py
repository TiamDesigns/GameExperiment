"""Turns painted class designs (.blend) into .glb files the testing area can load.

Run:  python hero_blend_to_glb.py OUT_FOLDER FILE.blend [FILE.blend ...]
Needs the `bpy` package, or run it with `blender -b -P hero_blend_to_glb.py -- OUT_FOLDER ...`.

The output is named Class_Design.glb, 1 unit = 1 m, facing +Z in Godot, without the Blender outline.
"""
import os
import sys

import bpy

METERS_PER_UNIT = 1.8 / 2.5  # In the class designs, 2.5 units stand for a 1.8 m hero.


def convert(path, out_folder):
    bpy.ops.wm.open_mainfile(filepath=path, use_scripts=False)
    bodies = [o for o in bpy.data.objects if o.type == "MESH" and o.name.endswith("_Body")]
    if len(bodies) != 1:
        raise SystemExit(f"{path}: expected one object ending in _Body, found {len(bodies)}")
    body = bodies[0]
    if body.name not in bpy.context.scene.objects:  # The files are saved as libraries, with no scene of their own.
        bpy.context.scene.collection.objects.link(body)
    body.modifiers.clear()  # The outline is a modifier. Godot draws its own.

    source = body.material_slots[0].material
    images = [n.image for n in source.node_tree.nodes if n.type == "TEX_IMAGE"]
    material = bpy.data.materials.new("Painted")
    material.use_nodes = True
    texture = material.node_tree.nodes.new("ShaderNodeTexImage")
    texture.image = images[0]
    shader = next(n for n in material.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    shader.inputs["Roughness"].default_value = 1.0
    material.node_tree.links.new(texture.outputs["Color"], shader.inputs["Base Color"])
    body.data.materials.clear()
    body.data.materials.append(material)

    body.scale = [s * METERS_PER_UNIT for s in body.scale]
    bpy.ops.object.select_all(action="DESELECT")
    body.select_set(True)
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    class_name = body.name.split("_")[0]
    design = os.path.splitext(os.path.basename(path))[0].split("_")[-1]
    body.name = design
    out = os.path.join(out_folder, f"{class_name}_{design}.glb")
    bpy.ops.export_scene.gltf(filepath=out, use_selection=True, export_apply=True, export_animations=False)
    size = body.dimensions
    print(f"OK {os.path.basename(out)} {size.x:.2f} x {size.y:.2f} x {size.z:.2f} m, {len(body.data.polygons)} faces")


if __name__ == "__main__":
    arguments = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    for blend in arguments[1:]:
        convert(blend, arguments[0])
