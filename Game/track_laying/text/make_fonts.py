"""Makes the small fonts for the track laying test: only the characters its text uses.
Usage: python make_fonts.py NotoSansSC.ttf   (from github.com/google/fonts, ofl/notosanssc)"""
import pathlib
import sys

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

here = pathlib.Path(__file__).parent
used = set((here / "track_text.csv").read_text(encoding="utf-8")) | set(map(chr, range(32, 127))) | set("×·–…中文")
for name, weight in (("medium", 500), ("bold", 800)):
    font = instancer.instantiateVariableFont(TTFont(sys.argv[1]), {"wght": weight})
    options = subset.Options(layout_features=["kern", "liga"])
    cutter = subset.Subsetter(options)
    cutter.populate(text="".join(sorted(used)))
    cutter.subset(font)
    font.save(here / f"track_{name}.ttf")
