"""Riffinery v4: three composition directions, each with its own generated colour scheme.
Seeds are a handful of hex values per direction; every other role (M3 + extended) is derived in code with mix().
Run: python3 palette_v4.py -> ../tokens-v4.json, ../contrast-v4.md (exits 1 on any failing pair)."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from palette_v2 import ratio

def _rgb(h): h = h.lstrip('#'); return [int(h[i:i+2], 16) for i in (0, 2, 4)]
def mix(a, b, t): return "#" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(_rgb(a), _rgb(b)))

def m3(s):
    """Material 3 role set from direction seeds: field (surface), ink (onSurface), accent (primary), accent2 (secondary), accent3 (tertiary), error."""
    f, ink, p, sec, ter = s["field"], s["ink"], s["primary"], s["secondary"], s["tertiary"]
    dark = sum(_rgb(f)) < 300
    on = lambda c: "#FFFFFF" if ratio("#FFFFFF", c) >= ratio(ink if not dark else "#121016", c) else (ink if not dark else "#121016")
    r = {
     "primary": p, "onPrimary": on(p), "primaryContainer": mix(p, f, 0.78), "onPrimaryContainer": mix(p, ink, 0.7),
     "secondary": sec, "onSecondary": on(sec), "secondaryContainer": mix(sec, f, 0.78), "onSecondaryContainer": mix(sec, ink, 0.75),
     "tertiary": ter, "onTertiary": on(ter), "tertiaryContainer": mix(ter, f, 0.75), "onTertiaryContainer": mix(ter, ink, 0.75),
     "error": s["error"], "onError": on(s["error"]), "errorContainer": mix(s["error"], f, 0.8), "onErrorContainer": mix(s["error"], ink, 0.75),
     "background": f, "onBackground": ink, "surface": f, "onSurface": ink,
     "surfaceVariant": mix(f, ink, 0.08), "onSurfaceVariant": mix(ink, f, 0.22),
     "surfaceContainerLowest": mix(f, "#FFFFFF" if not dark else "#000000", 0.5), "surfaceContainerLow": mix(f, ink, 0.03),
     "surfaceContainer": mix(f, ink, 0.06), "surfaceContainerHigh": mix(f, ink, 0.09), "surfaceContainerHighest": mix(f, ink, 0.12),
     "outline": mix(ink, f, 0.42), "outlineVariant": mix(f, ink, 0.25),
     "inverseSurface": ink, "inverseOnSurface": f, "inversePrimary": mix(p, f, 0.5), "scrim": "#000000",
    }
    return r

# ---------------------------------------------------------------- seeds
SEEDS = {
 "stompbox": {"name": "Stompbox", "field": "#FFD2BC", "ink": "#1B1311", "primary": "#A3164D", "secondary": "#00615C", "tertiary": "#9A3A00", "error": "#B3121F"},
 "sleeve":   {"name": "Sleeve",   "field": "#DCE9FF", "ink": "#0E1420", "primary": "#B0174F", "secondary": "#005F63", "tertiary": "#A33600", "error": "#B3121F"},
 "grid":     {"name": "Grid",     "field": "#131116", "ink": "#F3EEF7", "primary": "#FF6B9D", "secondary": "#6FD6CB", "tertiary": "#FF9A63", "error": "#FF6B6B"},
}

def ext(k, s, r):
    f, ink = s["field"], s["ink"]
    if k == "stompbox":
        disp = "#16100E"
        return {"display": disp, "onDisplay": "#FFF3EA", "onDisplayVariant": mix("#FFF3EA", disp, 0.3),
                "displayLine": mix(disp, "#FFF3EA", 0.16), "waveOriginal": "#5ED3C8", "waveToned": "#FF8A5C", "waveDim": mix(disp, "#FFF3EA", 0.28),
                "led": "#FF4D5E", "ledOff": mix(disp, "#FFF3EA", 0.2), "meterSafe": "#7BE495", "meterHot": "#FF4D5E", "meterTrack": mix(disp, "#FFF3EA", 0.14),
                "record": "#C8102E", "onRecord": "#FFFFFF", "label": "#FFE27A", "onLabel": ink, "screen": mix(f, ink, 0.07),
                "knob": ink, "knobPointer": f, "tick": mix(ink, f, 0.25)}
    if k == "sleeve":
        return {"block": s["primary"], "onBlock": "#FFFFFF", "block2": "#0E1420", "onBlock2": "#F4F7FF", "block3": "#FFB59A", "onBlock3": ink,
                "waveOriginal": "#0B6E68", "waveToned": "#C93B0B", "waveTonedOnInk": "#FF8A5C", "waveDim": mix(f, ink, 0.3),
                "meterSafe": "#0B6E68", "meterHot": "#C8102E", "meterTrack": mix(f, ink, 0.14), "rule": ink, "hair": mix(f, ink, 0.3),
                "record": "#C8102E", "onRecord": "#FFFFFF", "tape": "#FFE27A", "onTape": ink, "ghost": mix(f, "#FFFFFF", 0.45)}
    return {"cell": "#1F1C24", "cellLine": "#2E2A34", "cellOff": "#29252F", "lilac": "#CDBFFF", "mint": "#AEE8CA", "butter": "#FFE49A", "peach": "#FFC4AE", "sky": "#BFD9FF",
            "onPastel": "#131116", "onPastelVariant": "#3A3540", "waveOriginal": "#55D1C4", "waveToned": "#FF8A4C", "waveDim": "#3A3540",
            "meterSafe": "#AEE8CA", "meterHot": "#FF6B9D", "record": "#FF6B9D", "onRecord": "#131116", "textDim": mix(ink, f, 0.3)}

# (fg, bg, kind) per direction
PAIRS = {
 "stompbox": [("onSurface","surface","text"),("onSurfaceVariant","surface","text"),("onDisplay","display","text"),("onDisplayVariant","display","text"),
   ("led","display","text"),("onPrimary","primary","text"),("primary","surface","text"),("onLabel","label","text"),("onRecord","record","text"),
   ("waveOriginal","display","ui"),("waveToned","display","ui"),("meterSafe","meterTrack","ui"),("meterHot","meterTrack","ui"),("record","surface","ui"),
   ("knob","surface","ui"),("knobPointer","knob","ui"),("tick","surface","ui"),("onSurface","screen","text"),("onSurfaceVariant","screen","text"),("display","surface","ui"),
   ("onSurface","surfaceContainerHighest","text"),("onPrimaryContainer","primaryContainer","text"),("outline","surface","ui")],
 "sleeve": [("onSurface","surface","text"),("onSurfaceVariant","surface","text"),("onBlock","block","text"),("onBlock2","block2","text"),("onBlock3","block3","text"),
   ("onPrimary","primary","text"),("primary","surface","text"),("onTape","tape","text"),("onRecord","record","text"),("waveOriginal","surface","ui"),("waveToned","surface","ui"),
   ("waveTonedOnInk","block2","ui"),("meterSafe","meterTrack","ui"),("meterHot","meterTrack","ui"),("meterSafe","surface","ui"),("meterHot","block","ui-info"),("rule","surface","ui"),
   ("record","surface","ui"),("onSurface","ghost","text"),("onSurfaceVariant","ghost","text"),("outline","surface","ui"),("onBlock","record","text"),("meterHot","surface","ui"),("onSurface","block3","text")],
 "grid": [("onSurface","surface","text"),("onSurfaceVariant","surface","text"),("textDim","surface","text"),("onSurface","cell","text"),("onSurfaceVariant","cell","text"),("textDim","cell","text"),
   ("onPastel","lilac","text"),("onPastel","mint","text"),("onPastel","butter","text"),("onPastel","peach","text"),("onPastel","sky","text"),
   ("onPastelVariant","lilac","text"),("onPastelVariant","mint","text"),("onPastelVariant","butter","text"),("onPastelVariant","peach","text"),("onPastelVariant","sky","text"),
   ("onRecord","record","text"),("onPrimary","primary","text"),("primary","surface","text"),("primary","cell","text"),("waveOriginal","surface","ui"),("waveToned","surface","ui"),
   ("waveOriginal","cell","ui"),("waveToned","cell","ui"),("meterSafe","cellOff","ui"),("meterHot","cellOff","ui"),("cellLine","surface","ui-info"),("record","surface","ui"),("outline","cell","ui")],
}
SCHEMES = {}
for k, s in SEEDS.items():
    r = m3(s); SCHEMES[k] = {**r, **ext(k, s, r)}

def check():
    rows, fails = [], []
    for k, prs in PAIRS.items():
        c = SCHEMES[k]
        for fg, bg, kind in prs:
            rr = ratio(c[fg], c[bg]); need = 4.5 if kind == "text" else 3.0; ok = rr >= need or kind == "ui-info"
            rows.append((k, fg, c[fg], bg, c[bg], kind, rr, need, ok))
            if not ok: fails.append(rows[-1])
    return rows, fails

if __name__ == "__main__":
    d = pathlib.Path(__file__).resolve().parent.parent
    rows, fails = check()
    md = ["| Direction | Foreground | Background | Use | Ratio | Needs | Result |", "|---|---|---|---|---|---|---|"]
    for k, fg, fh, bg, bh, kind, rr, n, ok in rows:
        md.append(f"| {k} | {fg} `{fh}` | {bg} `{bh}` | {kind} | {rr:.2f}:1 | {'–' if kind=='ui-info' else f'{n}:1'} | {'n/a' if kind=='ui-info' else ('pass' if ok else '**FAIL**')} |")
    graded = [r for r in rows if r[5] != "ui-info"]
    lo = {k: (min((r for r in graded if r[0] == k and r[5] == "text"), key=lambda r: r[6]), min((r for r in graded if r[0] == k and r[5] == "ui"), key=lambda r: r[6])) for k in SEEDS}
    summ = "\n".join(f"- **{k}**: lowest text {t[1]} on {t[3]} = {t[6]:.2f}:1; lowest UI {u[1]} on {u[3]} = {u[6]:.2f}:1" for k, (t, u) in lo.items())
    (d / "contrast-v4.md").write_text("# Riffinery v4 token contrast (generated by src/palette_v4.py)\n\n" + f"{len(rows)} pairs, {len(fails)} failing.\n\n" + summ +
        "\n\nTeal (waveOriginal) and tangerine (waveToned) are bars, icons and LEDs only, never text (also asserted in the rendered audit).\n\n" + "\n".join(md) + "\n")
    (d / "tokens-v4.json").write_text(json.dumps({"meta": {"version": "4.0-explore", "date": "2026-11-19", "dynamicColor": False,
        "notes": "Three directions; one scheme each (the direction's own light or dark use scene). M3 roles derived from seeds by m3(); extended roles per direction."},
        "seeds": SEEDS, "schemes": SCHEMES}, indent=2) + "\n")
    print(f"{len(rows)} pairs, {len(fails)} failing"); print(summ)
    for f in fails: print("FAIL", f)
    sys.exit(1 if fails else 0)
