"""V5B: static Archivo instances + renamed DSEG7 subset for the APK (run with the rig venv + fonttools)."""
import sys
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools import subset

D = Path(__file__).resolve().parents[2] / "design/fonts"   # repo root / design/fonts
# usage: python tools/build_fonts.py app/src/main/res/font   (needs fonttools)
OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
LATIN = "U+0020-007E,U+00A0-00FF,U+2013,U+2014,U+2018,U+2019,U+201C,U+201D,U+2022,U+2026,U+2212,U+00B7"

def names(f, family, style, ps):
    n = f["name"]
    for rec in list(n.names):
        if rec.nameID in (1, 2, 3, 4, 6, 16, 17, 25): n.removeNames(nameID=rec.nameID)
    for nid, s in ((1, family), (2, style), (3, f"{ps};v5b"), (4, f"{family} {style}"), (6, ps)):
        n.setName(s, nid, 3, 1, 0x409); n.setName(s, nid, 1, 0, 0)

def sub(f, unicodes):
    o = subset.Options(); o.layout_features = ["kern", "liga", "calt", "tnum", "lnum", "case"]; o.name_IDs = ["*"]; o.notdef_outline = True
    s = subset.Subsetter(o); s.populate(unicodes=subset.parse_unicodes(unicodes)); s.subset(f)

ARCH = D / "archivo/Archivo[wdth,wght].ttf"
for fname, wght, wdth, family, style in [
    ("archivo_regular", 400, 100, "Archivo", "Regular"),
    ("archivo_semibold", 600, 100, "Archivo", "SemiBold"),
    ("archivo_bold", 700, 100, "Archivo", "Bold"),
    ("archivo_extrabold", 800, 100, "Archivo", "ExtraBold"),
    ("archivo_semicondensed_bold", 700, 87.5, "Archivo SemiCondensed", "Bold"),
    ("archivo_condensed_extrabold", 800, 75, "Archivo Condensed", "ExtraBold"),
]:
    f = instancer.instantiateVariableFont(TTFont(ARCH), {"wght": wght, "wdth": wdth})
    sub(f, LATIN); names(f, family, style, f"{family.replace(' ', '')}-{style}")
    f.save(OUT / f"{fname}.ttf"); print(fname, (OUT / f"{fname}.ttf").stat().st_size)

# DSEG7 Classic Bold declares Reserved Font Name "DSEG": the modified (subset) copy must not use it.
f = TTFont(D / "dseg/DSEG7Classic-Bold.ttf"); sub(f, "U+0020,U+002D,U+002E,U+0030-003A")
names(f, "Riffinery Seg7", "Bold", "RiffinerySeg7-Bold"); f["name"].removeNames(nameID=19)  # sample text "DSEG.7 12:34"
leftover = sorted({r.nameID for r in f["name"].names if "DSEG" in r.toUnicode()})  # expected: copyright (0) and licence (13) only
f.save(OUT / "riffinery_seg7_bold.ttf"); print("riffinery_seg7_bold", (OUT / "riffinery_seg7_bold.ttf").stat().st_size, "name records still containing DSEG:", leftover)
