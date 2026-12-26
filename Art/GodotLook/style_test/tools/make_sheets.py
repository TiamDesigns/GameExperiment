"""Puts the pictures from take_pictures.gd on labeled sheets and measures how busy each style is.

Usage: python3 make_sheets.py <picture folder> <output folder>
Busy is the average brightness step between neighboring pixels on the train, seen from the game's camera at 1000 pixels wide.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

NAMES = ["Now", "Anime / Ghibli painterly", "16-bit retro pixel art", "Dark gothic / ink & wash",
         "Vintage art deco poster", "Cozy low-poly 3D", "Stylized graphic / Arcane"]
BACK, TEXT, SOFT = (24, 30, 40), (240, 232, 214), (170, 176, 188)
WIDE, HIGH, GAP, LABEL = 900, 657, 24, 54


def font(size, bold=False):
    return ImageFont.truetype(f"DejaVuSans{'-Bold' if bold else ''}.ttf", size)


def sheet(folder, view, title, out, notes):
    image = Image.new("RGB", (WIDE * 2 + GAP * 3, 100 + 4 * (HIGH + LABEL + GAP)), BACK)
    draw = ImageDraw.Draw(image)
    draw.text((GAP, 28), title, TEXT, font(36, True))
    for i, name in enumerate(NAMES):
        x, y = GAP + i % 2 * (WIDE + GAP), 100 + i // 2 * (HIGH + LABEL + GAP)
        picture = Image.open(folder / f"{i}_{view}.png").convert("RGB")
        image.paste(picture.resize((WIDE, HIGH), Image.LANCZOS), (x, y))
        draw.text((x, y + HIGH + 10), f"{i}  {name}", TEXT, font(26, True))
    x, y = GAP * 2 + WIDE, 100 + 3 * (HIGH + LABEL + GAP)
    for k, line in enumerate(notes):
        draw.text((x + 30, y + 180 + k * 44), line, SOFT, font(28))
    image.save(out, quality=74)


def busy(path):
    gray = np.asarray(Image.open(path).convert("L").resize((1000, 730), Image.LANCZOS)).astype(float)
    train = gray[150:620]
    return (np.abs(np.diff(train, axis=0)).mean() + np.abs(np.diff(train, axis=1)).mean()) / 2


folder, out = Path(sys.argv[1]), Path(sys.argv[2])
HOW = ["", "The number is the key that shows the style", "in the playable scene. B switches between woods", "and snow, G switches the camera."]
SAME = ["Same train, same camera, same light direction,", "and the same plants and rocks in every style."]
sheet(folder, "picture", "The Night Train in six art styles: woods", out / "styles-woods.jpg", SAME + ["Styles 1, 2, 4 and 5 hide the rivets."] + HOW)
sheet(folder, "snow", "The Night Train in six art styles: snow", out / "styles-snow.jpg", SAME + HOW)
sheet(folder, "game", "The same styles from the game's camera", out / "styles-game-camera.jpg", SAME + ["The red capsule stands in for a hero, 1.8 m tall."] + HOW)
now = busy(folder / "0_game.png")
for i, name in enumerate(NAMES):
    value = busy(folder / f"{i}_game.png")
    print(f"{name:28} {value:5.2f}  {value / now * 100:4.0f}% of now")
