"""Copies TiamDesigns's scenes from Art/GodotLook into the game, so an update there can be brought over in one step.

Run from anywhere inside the repo: python Tools/copy_look.py
It copies the look, the breaking ice and the monsters, and makes the few changes the game needs:
- files get the names that AGENTS.md section 7 asks for;
- the look's own classes lose their name where the game already has one.
Change things in Art/GodotLook, not in the copies. Files the game adds beside them are left alone.
The battle is not copied: Game/battle grew out of Art/GodotLook/battle and is the newer one.
"""

import re
import shutil
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
LOOK = REPO / "Art/GodotLook"
GAME = REPO / "Game"
FOLDERS = ("train_look", "smash_test")
SKIPPED = {".godot", "__pycache__", "source", "tools"}
TEXT = {".gd", ".tscn", ".tres", ".json", ".gdshader", ".gdshaderinc", ".csv", ".md", ".import", ".uid"}
# The old name, and the one that fits its class. "NTLook" is taken by the game's own look.
RENAMED = {
    "smash_test/ice_block.gd": "smash_test/nt_ice_block.gd",
    "smash_test/ice_fracture.gd": "smash_test/nt_ice_fracture.gd",
    "smash_test/ice_shapes.gd": "smash_test/nt_ice_shapes.gd",
    "smash_test/train_momentum.gd": "smash_test/nt_train_momentum.gd",
    "train_look/meadow.gd": "train_look/nt_meadow.gd",
    "train_look/walker.gd": "train_look/nt_walker.gd",
}


def change_text(text, path):
    for old, new in RENAMED.items():
        text = text.replace(old, new)
    if path == "train_look/nt_look.gd":
        text = re.sub(r"^class_name NTLook\n", "", text, flags=re.MULTILINE)
    elif path.endswith(".gd"):
        # In the look project NTLook paints models. In the game it is something else, so name the script itself.
        text = re.sub(r"\bNTLook\.new\(\)", 'preload("res://train_look/nt_look.gd").new()', text)
        text = re.sub(r"\bNTLook\b(?=[ )\]:,=])", "Node3D", text)
    return text


def main():
    count = 0
    for folder in FOLDERS:
        for source in sorted((LOOK / folder).rglob("*")):
            if source.is_dir() or SKIPPED & set(source.relative_to(LOOK).parts):
                continue
            path = source.relative_to(LOOK).as_posix()
            stem = path.removesuffix(".uid")
            new_path = path.replace(stem, RENAMED.get(stem, stem))
            target = GAME / new_path
            target.parent.mkdir(parents=True, exist_ok=True)
            # The game chose its own import options for these, such as smaller textures.
            if source.suffix == ".import" and target.exists():
                continue
            if source.suffix in TEXT:
                target.write_text(change_text(source.read_text(encoding="utf-8"), path), encoding="utf-8", newline="\n")
            else:
                shutil.copyfile(source, target)
            count += 1
    for source in sorted((REPO / "Art/Creatures").glob("*/Godot/*")):
        target = GAME / "enemies" / source.parent.parent.name / source.name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        count += 1
    print(f"Copied {count} files.")


if __name__ == "__main__":
    main()
