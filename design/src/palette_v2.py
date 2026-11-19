"""Riffinery visual language v2: single source of truth for colours, type, shape.
Run: python3 palette_v2.py  -> writes ../tokens-v2.json and ../contrast-v2.md, exits 1 on any failing pair."""
import json, pathlib, sys

LIGHT = {
 # Material 3 roles
 "primary": "#B4235A", "onPrimary": "#FFFFFF", "primaryContainer": "#FFD9E4", "onPrimaryContainer": "#3E0019",
 "secondary": "#00696B", "onSecondary": "#FFFFFF", "secondaryContainer": "#BDF3EC", "onSecondaryContainer": "#00201F",
 "tertiary": "#A13D00", "onTertiary": "#FFFFFF", "tertiaryContainer": "#FFDBC9", "onTertiaryContainer": "#351000",
 "error": "#BA1A1A", "onError": "#FFFFFF", "errorContainer": "#FFDAD6", "onErrorContainer": "#410002",
 "background": "#FFF7FA", "onBackground": "#221A1F",
 "surface": "#FFF7FA", "onSurface": "#221A1F", "surfaceVariant": "#F6E1E6", "onSurfaceVariant": "#54434A",
 "surfaceTint": "#B4235A", "surfaceDim": "#E4D2DB", "surfaceBright": "#FFF7FA",
 "surfaceContainerLowest": "#FFFFFF", "surfaceContainerLow": "#FCEFF5", "surfaceContainer": "#F8E8F0",
 "surfaceContainerHigh": "#F2E1EA", "surfaceContainerHighest": "#ECDBE4",
 "outline": "#85737A", "outlineVariant": "#D8C2C9",
 "inverseSurface": "#382E33", "inverseOnSurface": "#FDEEF1", "inversePrimary": "#FFB0CA", "scrim": "#000000",
}
LIGHT_EXT = {
 # Riffinery extended roles (CompositionLocal, not in ColorScheme)
 "waveOriginal": "#0F8A82", "waveToned": "#E04A12", "playhead": "#221A1F",
 "record": "#D0102F", "onRecord": "#FFFFFF",
 "meterPanel": "#221A1F", "meterPanelBorder": "#221A1F", "meterTrack": "#3D3337", "meterSafe": "#7BE495", "meterHot": "#FF4D5E", "onMeterPanel": "#FFFFFF",
 "hintContainer": "#FFF0B3", "onHintContainer": "#3D2E00",
 "infoContainer": "#D9E8FF", "onInfoContainer": "#0A2A55", "infoAccent": "#2F5DA8",
 "warnContainer": "#FFE6A8", "onWarnContainer": "#3D2E00", "warnAccent": "#8A5A00",
 "pastelLilac": "#E9DDFF", "pastelSky": "#D6ECFF", "pastelButter": "#FFF0B3", "pastelMint": "#C9F5DD",
}
DARK = {
 "primary": "#FFB0CA", "onPrimary": "#650030", "primaryContainer": "#8E1747", "onPrimaryContainer": "#FFD9E4",
 "secondary": "#80D5CF", "onSecondary": "#003735", "secondaryContainer": "#00504F", "onSecondaryContainer": "#BDF3EC",
 "tertiary": "#FFB68F", "onTertiary": "#571E00", "tertiaryContainer": "#7B2E00", "onTertiaryContainer": "#FFDBC9",
 "error": "#FFB4AB", "onError": "#690005", "errorContainer": "#93000A", "onErrorContainer": "#FFDAD6",
 "background": "#1A1216", "onBackground": "#F0DEE3",
 "surface": "#1A1216", "onSurface": "#F0DEE3", "surfaceVariant": "#54434A", "onSurfaceVariant": "#D8C2C9",
 "surfaceTint": "#FFB0CA", "surfaceDim": "#1A1216", "surfaceBright": "#42373B",
 "surfaceContainerLowest": "#140D10", "surfaceContainerLow": "#231A1E", "surfaceContainer": "#271E22",
 "surfaceContainerHigh": "#32282C", "surfaceContainerHighest": "#3D3337",
 "outline": "#A08C93", "outlineVariant": "#54434A",
 "inverseSurface": "#F0DEE3", "inverseOnSurface": "#382E33", "inversePrimary": "#B4235A", "scrim": "#000000",
}
DARK_EXT = {
 "waveOriginal": "#5ED3C8", "waveToned": "#FF8A5C", "playhead": "#F0DEE3",
 "record": "#FF5A6B", "onRecord": "#2A0008",
 "meterPanel": "#000000", "meterPanelBorder": "#A08C93", "meterTrack": "#3D3337", "meterSafe": "#7BE495", "meterHot": "#FF5A6B", "onMeterPanel": "#FFFFFF",
 "hintContainer": "#4A3F00", "onHintContainer": "#FFE57A",
 "infoContainer": "#13325C", "onInfoContainer": "#D9E8FF", "infoAccent": "#9DC1FF",
 "warnContainer": "#4F3800", "onWarnContainer": "#FFDEA0", "warnAccent": "#F5BE48",
 "pastelLilac": "#3A2F52", "pastelSky": "#1F3550", "pastelButter": "#4A3F00", "pastelMint": "#1E4632",
}

FONTS = {
 "display": {"family": "Bricolage Grotesque", "file": "fonts/bricolagegrotesque/BricolageGrotesque[opsz,wdth,wght].ttf", "licence": "SIL OFL 1.1", "licenceFile": "fonts/bricolagegrotesque/OFL.txt"},
 "text":    {"family": "Atkinson Hyperlegible Next", "file": "fonts/atkinsonhyperlegiblenext/AtkinsonHyperlegibleNext[wght].ttf", "licence": "SIL OFL 1.1", "licenceFile": "fonts/atkinsonhyperlegiblenext/OFL.txt"},
 "numeric": {"family": "Atkinson Hyperlegible Mono", "file": "fonts/atkinsonhyperlegiblemono/AtkinsonHyperlegibleMono[wght].ttf", "licence": "SIL OFL 1.1", "licenceFile": "fonts/atkinsonhyperlegiblemono/OFL.txt"},
}
# Material 3 type scale: size/lineHeight in sp, letterSpacing in sp
TYPE = {
 "displayLarge":   ("display", 57, 64, 700, -0.5), "displayMedium": ("display", 45, 52, 700, -0.25), "displaySmall": ("display", 36, 44, 700, 0),
 "headlineLarge":  ("display", 32, 40, 700, 0),    "headlineMedium": ("display", 28, 36, 700, 0),   "headlineSmall": ("display", 24, 32, 700, 0),
 "titleLarge":     ("display", 22, 28, 600, 0),    "titleMedium": ("text", 16, 24, 700, 0.1),       "titleSmall": ("text", 14, 20, 700, 0.1),
 "bodyLarge":      ("text", 16, 24, 400, 0.15),    "bodyMedium": ("text", 14, 20, 400, 0.2),        "bodySmall": ("text", 12, 16, 400, 0.3),
 "labelLarge":     ("text", 14, 20, 700, 0.1),     "labelMedium": ("text", 12, 16, 700, 0.4),       "labelSmall": ("text", 12, 16, 600, 0.4),
}
TYPE_EXT = {  # Riffinery numeric styles (tabular by design: mono)
 "numericTimer": ("numeric", 56, 64, 500, 0), "numericLarge": ("numeric", 16, 24, 600, 0), "numericSmall": ("numeric", 12, 16, 500, 0),
}
SHAPE = {"extraSmall": 6, "small": 10, "medium": 16, "large": 24, "extraLarge": 32, "full": 999}

# (fg, bg, kind) kind: text=4.5, ui=3.0
PAIRS = [
 ("onSurface","surface","text"),("onSurface","surfaceContainer","text"),("onSurface","surfaceContainerHighest","text"),
 ("onSurfaceVariant","surface","text"),("onSurfaceVariant","surfaceContainerHigh","text"),
 ("onPrimary","primary","text"),("onPrimaryContainer","primaryContainer","text"),("primary","surface","text"),("primary","surfaceContainerLow","text"),
 ("onSecondary","secondary","text"),("onSecondaryContainer","secondaryContainer","text"),("secondary","surface","text"),
 ("onTertiary","tertiary","text"),("onTertiaryContainer","tertiaryContainer","text"),("tertiary","surface","text"),
 ("onError","error","text"),("onErrorContainer","errorContainer","text"),("error","surface","text"),
 ("inverseOnSurface","inverseSurface","text"),
 ("onHintContainer","hintContainer","text"),("onInfoContainer","infoContainer","text"),("onWarnContainer","warnContainer","text"),
 ("record","surface","text"),("onMeterPanel","meterPanel","text"),("meterHot","meterPanel","text"),
 ("outline","surface","ui"),("outline","surfaceContainerLow","ui"),("primary","surface","ui"),
 ("waveOriginal","surface","ui"),("waveOriginal","surfaceContainer","ui"),("waveToned","surface","ui"),("waveToned","surfaceContainer","ui"),
 ("playhead","surfaceContainer","ui"),("record","surface","ui"),("onRecord","record","ui"),
 ("meterSafe","meterTrack","ui"),("meterHot","meterTrack","ui"),("meterTrack","meterPanel","ui-info"),("meterPanelBorder","surface","ui"),
 ("infoAccent","infoContainer","ui"),("warnAccent","warnContainer","ui"),
 ("onSurfaceVariant","surfaceContainerLow","text"),("onSurfaceVariant","surfaceContainer","text"),("onSurfaceVariant","surfaceContainerHighest","text"),("onSurfaceVariant","surfaceContainerLowest","text"),
 ("surface","onSurface","text"),("onSurface","surfaceContainerLowest","text"),("onSurface","surfaceContainerLow","text"),
 ("tertiary","tertiaryContainer","ui"),("waveOriginal","surfaceContainerLow","ui"),("onRecord","record","text"),
 ("meterHot","meterSafe","ui-info"),("waveOriginal","waveToned","ui-info"),
]

def lum(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    c = [x/12.92 if x <= 0.04045 else ((x+0.055)/1.055)**2.4 for x in c]
    return 0.2126*c[0] + 0.7152*c[1] + 0.0722*c[2]
def ratio(a, b):
    x, y = sorted([lum(a), lum(b)]); return (y+0.05)/(x+0.05)

def check():
    rows, fails = [], []
    for theme, base, ext in (("light", LIGHT, LIGHT_EXT), ("dark", DARK, DARK_EXT)):
        allc = {**base, **ext}
        for fg, bg, kind in PAIRS:
            r = ratio(allc[fg], allc[bg])
            need = 4.5 if kind == "text" else 3.0
            ok = r >= need if kind != "ui-info" else True
            rows.append((theme, fg, allc[fg], bg, allc[bg], kind, r, need, ok))
            if not ok: fails.append(rows[-1])
    return rows, fails

if __name__ == "__main__":
    d = pathlib.Path(__file__).resolve().parent.parent
    rows, fails = check()
    md = ["| Theme | Foreground | Background | Use | Ratio | Needs | Result |", "|---|---|---|---|---|---|---|"]
    for t, fg, fh, bg, bh, k, r, n, ok in rows:
        use = {"text": "text", "ui": "UI / graphic", "ui-info": "decorative (info only)"}[k]
        md.append(f"| {t} | {fg} `{fh}` | {bg} `{bh}` | {use} | {r:.2f}:1 | {'–' if k=='ui-info' else f'{n}:1'} | {'pass' if ok and k!='ui-info' else ('n/a' if k=='ui-info' else '**FAIL**')} |")
    (d / "contrast-v2.md").write_text("# Riffinery v2 contrast table (WCAG 2.x, generated by src/palette_v2.py)\n\n" + "\n".join(md) + "\n", encoding="utf-8")
    tok = {
      "meta": {"name": "Riffinery visual language", "version": "2.0", "date": "2026-11-19", "dynamicColor": False,
               "notes": "Material 3. Dynamic colour (Material You) is disabled: always use these schemes. Sizes in sp (type) and dp (shape). Extended roles go in a CompositionLocal."},
      "color": {"light": {"scheme": LIGHT, "extended": LIGHT_EXT}, "dark": {"scheme": DARK, "extended": DARK_EXT}},
      "fonts": FONTS,
      "typography": {k: {"font": v[0], "family": FONTS[v[0]]["family"], "sizeSp": v[1], "lineHeightSp": v[2], "weight": v[3], "letterSpacingSp": v[4]} for k, v in {**TYPE, **TYPE_EXT}.items()},
      "shape": {k: {"cornerDp": v} for k, v in SHAPE.items()},
      "component": {"recordButtonDp": 72, "recordButtonRingDp": 4, "minTouchTargetDp": 48, "meterHeightDp": 20, "waveformBarDp": 3, "waveformGapDp": 2, "playheadDp": 2},
    }
    (d / "tokens").mkdir(exist_ok=True)
    (d / "tokens" / "colors.json").write_text(json.dumps({
      "meta": {"name": "Riffinery colours", "version": "2.0", "date": "2026-11-19", "format": "#RRGGBB", "dynamicColor": False,
               "notes": "Material 3 ColorScheme roles under 'scheme'; Riffinery-only roles under 'extended' (provide via CompositionLocal). Dynamic colour (Material You) is disabled. Generated by src/palette_v2.py; contrast in contrast-v2.md and contrast-v2-rendered.md."},
      "light": {"scheme": LIGHT, "extended": LIGHT_EXT}, "dark": {"scheme": DARK, "extended": DARK_EXT}}, indent=2) + "\n", encoding="utf-8")
    (d / "tokens-v2.json").write_text(json.dumps(tok, indent=2) + "\n", encoding="utf-8")
    print(f"{len(rows)} pairs, {len(fails)} failing")
    for f in fails: print("FAIL", f)
    sys.exit(1 if fails else 0)
