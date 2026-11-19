"""Riffinery logo exploration (task V2, part 2). Every mark is hand-written SVG path data in this file:
no stock, generated, traced or third-party art. Theme: a rough take turning into a finished one.
Banned motifs (Riccardo): pick, headstock, lightning bolt, Les Paul / Strat outline, flames.
Run: python3 build_logo_v3.py  (system python, needs fontTools for the outlined wordmark)
Writes design/logo/<n>-<slug>/ : ic_fg.svg, ic_bg.svg, ic_mono.svg, adaptive_preview.svg, wordmark_light.svg, wordmark_dark.svg
and design/logo/overview-logo-v3.html (render with render_logo_v3.py)."""
import pathlib, sys, math, base64, json
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import palette_v3 as P
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen

D = pathlib.Path(__file__).resolve().parent.parent
L = D / "logo"
C, SAFE_R = 54, 33          # 108 dp canvas centre, 66 dp safe-zone radius
L_, LX, LV = P.LIGHT, P.LIGHT_EXT, P.LIGHT_V3

def pts_path(pts, close=False):
    """Smooth hand path through points (Catmull-Rom -> cubic Bezier)."""
    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    n = len(pts)
    for i in range(n - 1 if not close else n):
        p0 = pts[i - 1] if (i > 0 or close) else pts[i]; p1 = pts[i]; p2 = pts[(i + 1) % n]
        p3 = pts[(i + 2) % n] if (i + 2 < n or close) else p2
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}"
    return d + (" Z" if close else "")

# ------------------------------------------------------------------ the five marks (fg layer content, colour = currentColor)
def m_takeline():
    # one loose cursive loop (the idea, hummed into the phone) that runs straight into a ruled line with a cut end (the take)
    loop = pts_path([(24, 63), (32, 56), (39.5, 44), (40, 34.5), (34, 33), (30.5, 41), (34, 55), (42, 66), (51, 70.5), (57, 71)])
    return (f'<g transform="translate(54 54) scale(0.86) translate(-51.5 -52.5)">'
            f'<path d="{loop}" fill="none" stroke="currentColor" stroke-width="7.6" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M56 71 H81" fill="none" stroke="currentColor" stroke-width="7.6" stroke-linecap="butt"/></g>')

def m_ring():
    # a sketched ring that overshoots where the pen started (the rough idea) around a pressed solid disc (the take)
    radii = [26.5, 25.2, 26.8, 27.3, 25.6, 24.8, 26.2, 27.4, 26.0, 25.0, 25.9, 27.0, 26.4, 24.9, 25.5, 26.9, 26.1, 25.2, 24.6, 23.6]
    a0, span = -70, 395
    pts = [(C + r * math.cos(math.radians(a0 + span * i / (len(radii) - 1))), C + r * math.sin(math.radians(a0 + span * i / (len(radii) - 1)))) for i, r in enumerate(radii)]
    return (f'<path d="{pts_path(pts)}" fill="none" stroke="currentColor" stroke-width="6.5" stroke-linecap="round"/>'
            f'<circle cx="{C}" cy="{C}" r="12" fill="currentColor"/>')

def m_inked_r():
    # a lowercase r: the stem still pencilled as three rough strokes, the shoulder already inked and cut square
    dashes = [((46, 38), (44.8, 48)), ((46.2, 53.5), (45.2, 63.5)), ((45, 69), (46, 78))]
    ds = "".join(f'<path d="M{a[0]} {a[1]} L{b[0]} {b[1]}" stroke="currentColor" stroke-width="8.5" stroke-linecap="round"/>' for a, b in dashes)
    return ds + '<path d="M49.5 58 C49.5 45 58 37.5 74 38 L74 47 C63.5 46.5 57.5 50.5 57.5 58 Z" fill="currentColor"/>'

def m_tape():
    # a strip of masking tape, torn by hand on the left and cut clean on the right, with a stencil R knocked out
    torn = [(31, 41), (28.6, 44.5), (31.4, 47.5), (28.2, 51), (31.6, 54.5), (28.4, 58), (31.2, 61.5), (28.8, 65), (31, 68)]
    tape = "M" + " L".join(f"{x} {y}" for x, y in torn) + " L81 68 L81 41 Z"
    ox, oy, s = 46, 42.5, 1.0   # stencil R, 20 x 24 dp, gaps 2.4 dp
    def T(x, y): return f"{ox + x * s:.1f} {oy + y * s:.1f}"
    stem = f"M{T(0,0)} L{T(5.2,0)} L{T(5.2,24)} L{T(0,24)} Z"
    bowl = f"M{T(7.6,0)} L{T(13,0)} A6.6 6.6 0 0 1 {T(13,13.2)} L{T(7.6,13.2)} L{T(7.6,8.6)} L{T(12.6,8.6)} A2 2 0 0 0 {T(12.6,4.6)} L{T(7.6,4.6)} Z"
    leg = f"M{T(9.4,15.6)} L{T(14.6,15.6)} L{T(20.6,24)} L{T(15,24)} Z"
    return f'<g transform="rotate(-7 {C} {C})"><path d="{tape} {stem} {bowl} {leg}" fill="currentColor" fill-rule="evenodd"/></g>'

def m_print():
    # level bars split at the playhead: played (left) printed solid with a ruler, still to come (right) sketched as wobbly outlines
    sketch = [  # hand-wobbled outline bars (closed, smooth)
        [(26.2, 45.6), (29.6, 43.2), (33.8, 44.8), (32.6, 50.5), (34.2, 58.2), (33.4, 64.6), (29.0, 66.2), (25.2, 63.8), (26.4, 57.0), (24.6, 50.8)],
        [(39.6, 37.8), (43.4, 36.4), (46.8, 38.6), (45.2, 46.0), (46.9, 55.4), (45.6, 64.0), (46.6, 70.2), (42.2, 72.4), (38.6, 70.0), (39.8, 61.6), (38.2, 52.8), (39.4, 44.6)],
    ]
    out = "".join(f'<path d="{pts_path(b, close=True)}" fill="none" stroke="currentColor" stroke-width="4.8" stroke-linejoin="round"/>' for b in sketch)
    solid = [(53, 29, 8), (65, 36, 8), (77, 44.5, 7)]   # x, top y, width (mirrored about y=54)
    out += "".join(f'<rect x="{x}" y="{y}" width="{w}" height="{2 * (54 - y)}" fill="currentColor"/>' for x, y, w in solid)
    return f'<g transform="translate(108 0) scale(-1 1)">{out}</g>'  # mirrored: played bars (left) solid, bars still to come (right) sketched

DIRS = [
 # n, slug, name, mark fn, bg role, fg role, one sentence
 (1, "take-line", "Take Line", m_takeline, ("primary", L_), ("surface", L_),
  "One pen stroke: a loose cursive loop, the idea you hum into the phone, runs straight into a single ruled line, the take that’s done."),
 (2, "rough-ring", "Rough Ring", m_ring, ("onSurface", L_), ("meterHot", LX),
  "A ring sketched by hand, overshooting where the pen started, around a solid pressed disc: the rough idea circled, the record at its centre."),
 (3, "inked-r", "Inked r", m_inked_r, ("tertiaryContainer", L_), ("onSurface", L_),
  "A lowercase r whose stem is still three pencil strokes while its shoulder is already inked and cut square, a letter caught between sketch and print."),
 (4, "torn-tape", "Torn Tape", m_tape, ("secondary", L_), ("tape", LV),
  "The strip of masking tape you label a demo with, torn by hand on one end and cut clean on the other, with a stencilled R like a road case."),
 (5, "half-print", "Half Print", m_print, ("primaryContainer", L_), ("primary", L_),
  "Level bars split at the playhead: the ones already played are crisp solid blocks, the ones still to come are wobbly hand-drawn outlines, so the mark reads as a sketch being printed."),
]

def svg(body, vb="0 0 108 108", w=108, h=108, extra=""):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="{w}" height="{h}"{extra}>{body}</svg>\n'

# ------------------------------------------------------------------ masks (in 108 canvas coords; the launcher viewport is 18..90)
def squircle(n=4.0, k=96):
    pts = []
    for i in range(k):
        t = 2 * math.pi * i / k; c, s = math.cos(t), math.sin(t)
        pts.append((C + 36 * math.copysign(abs(c) ** (2 / n), c), C + 36 * math.copysign(abs(s) ** (2 / n), s)))
    return "M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in pts) + " Z"
MASKS = {
 "circle": f'<circle cx="{C}" cy="{C}" r="36"/>',
 "squircle": f'<path d="{squircle()}"/>',
 "teardrop": f'<path d="M54 18 A36 36 0 0 0 18 54 A36 36 0 0 0 54 90 H82 A8 8 0 0 0 90 82 V54 A36 36 0 0 0 54 18 Z"/>',
}

def icon(mark, bg, fg, mask, size, uid):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="18 18 72 72" width="{size}" height="{size}">'
            f'<defs><clipPath id="{uid}">{MASKS[mask]}</clipPath></defs>'
            f'<g clip-path="url(#{uid})"><rect x="0" y="0" width="108" height="108" fill="{bg}"/><g style="color:{fg}">{mark}</g></g></svg>')

# ------------------------------------------------------------------ outlined wordmark (OFL Bricolage Grotesque, wdth 75, wght 800)
def outlined(text, wght=800, wdth=75, opsz=96):
    f = TTFont(str(D / "fonts/bricolagegrotesque/BricolageGrotesque[opsz,wdth,wght].ttf"))
    inst = instancer.instantiateVariableFont(f, {"wght": wght, "wdth": wdth, "opsz": opsz})
    gs = inst.getGlyphSet(); cmap = inst.getBestCmap(); hmtx = inst["hmtx"]; upm = inst["head"].unitsPerEm
    kern = {}
    x, parts = 0, []
    for ch in text:
        gn = cmap[ord(ch)]; pen = SVGPathPen(gs); gs[gn].draw(pen)
        parts.append(f'<path transform="translate({x} 0)" d="{pen.getCommands()}"/>'); x += hmtx[gn][0] - 10
    asc = inst["OS/2"].sCapHeight
    return parts, x, asc, upm

WM_PARTS, WM_W, WM_CAP, UPM = outlined("Riffinery")

def wordmark(mark, fg, bg, uid):
    s = 0.07  # font units -> px
    h = 140; cap = WM_CAP * s; base_y = 70 + cap / 2
    mark_svg = f'<svg x="24" y="22" width="96" height="96" viewBox="18 18 72 72" style="color:{fg}">{mark}</svg>'
    text = f'<g transform="translate(132 {base_y:.1f}) scale({s} {-s})" fill="{fg}">{"".join(WM_PARTS)}</g>'
    w = int(132 + WM_W * s + 32)
    return svg(f'<rect width="{w}" height="{h}" fill="{bg}"/>{mark_svg}{text}', vb=f"0 0 {w} {h}", w=w, h=h)

def contrast_note(fgc, bgc): return P.ratio(fgc, bgc)

if __name__ == "__main__":
    L.mkdir(exist_ok=True); info = []
    for n, slug, name, fn, (bgk, bgsrc), (fgk, fgsrc), line in DIRS:
        d = L / f"{n}-{slug}"; d.mkdir(exist_ok=True)
        mark = fn(); bg, fg = bgsrc[bgk], fgsrc[fgk]
        (d / "ic_bg.svg").write_text(svg(f'<rect width="108" height="108" fill="{bg}"/>'))
        # explicit colours (no currentColor) so Android Studio's Vector Asset import gets plain fills/strokes
        (d / "ic_fg.svg").write_text(svg(mark.replace("currentColor", fg)))
        (d / "ic_mono.svg").write_text(svg(mark.replace("currentColor", "#000000")))
        (d / "adaptive_preview.svg").write_text(svg(
            f'<rect width="108" height="108" fill="{bg}"/><circle cx="54" cy="54" r="33" fill="none" stroke="#00000055" stroke-width="0.5" stroke-dasharray="2 2"/>'
            f'<rect x="18" y="18" width="72" height="72" fill="none" stroke="#00000033" stroke-width="0.5"/><g style="color:{fg}">{mark}</g>'))
        (d / "wordmark_light.svg").write_text(wordmark(mark, L_["onSurface"], L_["surface"], f"wl{n}"))
        (d / "wordmark_dark.svg").write_text(wordmark(mark, P.DARK["onSurface"], P.DARK["surface"], f"wd{n}"))
        info.append({"n": n, "slug": slug, "name": name, "bg": f"{bgk} {bg}", "fg": f"{fgk} {fg}", "fg_on_bg": round(contrast_note(fg, bg), 2), "line": line})
    (L / "directions.json").write_text(json.dumps(info, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for i in info: print(i["n"], i["name"], i["fg"], "on", i["bg"], f'{i["fg_on_bg"]}:1')

# ------------------------------------------------------------------ overview page
REFS = [("GarageBand", "garageband.jpg"), ("BandLab", "bandlab.png"), ("Fender Tune", "fender-tune.png"), ("Fender Tone", "fender-tone.png"),
        ("GuitarTuna", "guitartuna.png"), ("Yousician", "yousician.png"), ("BIAS FX 2", "bias-fx-2.jpg"), ("Ultimate Guitar", "ultimate-guitar.png"),
        ("Spotify", "spotify.png"), ("SoundCloud", "soundcloud.png")]
# themed-icon preview tints: Android derives these from the wallpaper; here they are taken from our own tokens for a neutral preview
THEMED = [("themed light", P.LIGHT["surfaceContainerHighest"], P.LIGHT["onSurfaceVariant"]), ("themed dark", P.DARK["surfaceContainerHighest"], P.DARK["onSurface"])]

def build_overview():
    def b64(p): return base64.b64encode(p.read_bytes()).decode()
    ff = "".join(f"@font-face{{font-family:'{fam}';src:url(data:font/ttf;base64,{b64(D / path)});font-weight:200 800;{st}}}" for fam, path, st in [
        ("Bricolage Grotesque", "fonts/bricolagegrotesque/BricolageGrotesque[opsz,wdth,wght].ttf", "font-stretch:75% 100%;"),
        ("Atkinson Hyperlegible Next", "fonts/atkinsonhyperlegiblenext/AtkinsonHyperlegibleNext[wght].ttf", "")])
    S, X = P.LIGHT, P.LIGHT_V3
    css = f"""{ff}
body{{margin:0;background:{S['surface']};color:{S['onSurface']};font:15px/1.45 'Atkinson Hyperlegible Next';padding:44px 52px;width:2400px}}
h1{{font:800 60px/1 'Bricolage Grotesque';font-variation-settings:'wdth' 75;margin:0 0 8px;letter-spacing:-1px}}
.sub{{font-size:17px;color:{S['onSurfaceVariant']};border-bottom:3px solid {X['ruleStrong']};padding-bottom:16px;margin-bottom:8px;max-width:2300px}}
h2{{font:800 30px/1 'Bricolage Grotesque';font-variation-settings:'wdth' 75;margin:0}}
.dir{{display:grid;grid-template-columns:330px 1fr;gap:24px;border-bottom:1px solid {X['rule']};padding:18px 0}}
.dir p{{margin:8px 0 0;font-size:15px}}.dir .meta{{font-size:13px;color:{S['onSurfaceVariant']};margin-top:8px}}
.cells{{display:flex;gap:22px;align-items:flex-end;flex-wrap:nowrap}}
.cell{{display:flex;flex-direction:column;align-items:center;gap:6px;font-size:12px;letter-spacing:.6px;text-transform:uppercase;color:{S['onSurfaceVariant']}}}
.layer{{width:144px;height:144px;border:1px solid {X['rule']};background:repeating-conic-gradient(#e9e3e6 0 25%,#fff 0 50%) 0 0/16px 16px}}
.pair{{display:flex;gap:10px;align-items:flex-end}}
.wm img{{height:70px;display:block;border:1px solid {X['rule']}}}
.x4{{image-rendering:pixelated;width:192px;height:192px}}
h3{{font:800 30px/1 'Bricolage Grotesque';font-variation-settings:'wdth' 75;margin:30px 0 6px;border-top:2px solid {X['ruleStrong']};padding-top:12px}}
.cmp{{display:flex;gap:14px;align-items:center;padding:8px 0;border-bottom:1px solid {X['rule']}}}
.cmp .ours{{width:96px}}.cmp img.ref{{width:96px;height:96px;border-radius:22px}}
.cmp figure{{margin:0;text-align:center;font-size:11px;line-height:14px;width:96px}}
.cmp .sep{{width:2px;height:96px;background:{X['ruleStrong']}}}
.note{{font-size:14px;max-width:2200px}}
"""
    rows = ""
    for n, slug, name, fn, (bgk, bgsrc), (fgk, fgsrc), line in DIRS:
        m = fn(); bg, fg = bgsrc[bgk], fgsrc[fgk]; dd = f"{n}-{slug}"
        layers = (f'<div class="cell"><div class="layer">{svg(f"<g style=\'color:{fg}\'>{m}</g><circle cx=\'54\' cy=\'54\' r=\'33\' fill=\'none\' stroke=\'#000\' stroke-opacity=\'.45\' stroke-width=\'.6\' stroke-dasharray=\'2 2\'/>", w=144, h=144)}</div>fg layer · 66 dp zone</div>'
                  f'<div class="cell"><div class="layer">{svg(f"<rect width=\'108\' height=\'108\' fill=\'{bg}\'/>", w=144, h=144)}</div>bg layer</div>')
        masks = "".join(f'<div class="cell"><div class="pair">{icon(m, bg, fg, k, 192, f"o{n}{k}192")}{icon(m, bg, fg, k, 48, f"o{n}{k}48")}</div>{k} · 192 + 48</div>' for k in MASKS)
        mono = "".join(f'<div class="cell"><div class="pair">{icon(m, tb, tf, "circle", 96, f"t{n}{i}")}{icon(m, tb, tf, "circle", 48, f"t{n}{i}s")}</div>{lab}</div>' for i, (lab, tb, tf) in enumerate(THEMED))
        mono += f'<div class="cell"><img class="x4" src="{dd}/mono_48dp_circle_x4.png">mono at 48 px, 4× zoom</div>'
        wm = f'<div class="cell wm"><img src="{dd}/wordmark_light.svg"><img src="{dd}/wordmark_dark.svg">wordmark light / dark</div>'
        rows += (f'<section class="dir" id="dir-{n}"><div><h2>{n} · {name}</h2><p>{line}</p>'
                 f'<div class="meta">bg {bgk} <code>{bg}</code> · fg {fgk} <code>{fg}</code> · {P.ratio(fg, bg):.2f}:1</div></div>'
                 f'<div><div class="cells">{layers}{masks}</div><div class="cells" style="margin-top:14px">{mono}{wm}</div></div></section>')
    cmp = ""
    for n, slug, name, fn, (bgk, bgsrc), (fgk, fgsrc), line in DIRS:
        m = fn()
        refs = "".join(f'<figure><img class="ref" src="reference/{f}"><br>{a}</figure>' for a, f in REFS)
        cmp += f'<div class="cmp" id="cmp-{n}"><figure class="ours">{icon(m, bgsrc[bgk], fgsrc[fgk], "squircle", 96, f"c{n}")}<br><b>{n} · {name}</b></figure><span class="sep"></span>{refs}</div>'
    html = (f'<!doctype html><html><head><meta charset="utf-8"><style>{css}</style></head><body>'
            f'<h1>Riffinery V2 task · Part 2 · logo directions</h1>'
            f'<div class="sub">Five hand-written SVG marks, all from one idea: a rough take turning into a finished one. No pick, headstock, bolt, guitar body or flames. '
            f'Each is an adaptive icon (fg + bg layers, 108 dp canvas, mark inside the dashed 66 dp circle), shown under circle, squircle and teardrop at 192 and 48 px, '
            f'as a one-colour themed icon, and as a wordmark (Bricolage Grotesque, SIL OFL 1.1, outlined to paths). Colours from src/palette_v3.py.</div>'
            f'{rows}<h3>Next to real music-app icons, all at 96 px</h3>'
            f'<div class="note">Reference icons are the apps’ own store artwork (see logo/reference/README.md), used only for this internal check.</div>{cmp}'
            f'</body></html>')
    (L / "overview-logo-v3.html").write_text(html, encoding="utf-8")

build_overview()
