"""Half Print logo, v5 colours (Stompbox on blue). Geometry = the fixed _v2 mark (6.5 dp gap, ink within 30.3 dp of centre), unchanged.
Writes ../logo/5-half-print/v5/: adaptive layers (fg, bg, monochrome) as SVG, previews, launcher mockups at 48 dp (light + dark wallpaper),
Play Store icon 512 px, outlined Archivo wordmark lockups, a DSEG7-vs-Archivo check, and logo-sheet-v5.png."""
import base64, json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
src = (pathlib.Path(__file__).resolve().parent / "build_logo_halfprint_v4.py").read_text()
ns = {"__file__": str(pathlib.Path(__file__).resolve().parent / "build_logo_halfprint_v4.py")}
exec(src[:src.index("\ndef main():")], ns)      # reuse the v2 geometry without re-running the v4 fix script
Lg, NEW_MARK, gap_cols = ns["Lg"], ns["NEW_MARK"], ns["gap_cols"]
import palette_v5 as P5
from palette_v2 import ratio
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.pens.svgPathPen import SVGPathPen
from playwright.sync_api import sync_playwright
from PIL import Image
S = P5.SCHEME; D = Lg.D; OUT = D / "logo/5-half-print/v5"; OUT.mkdir(parents=True, exist_ok=True)
BG, FG = S["primary"], S["surface"]                 # icon: v5 blue mark on a crimson bg layer (a blue-on-blue icon vanished on light wallpapers, see visual-language-v5.md)
DARK_BG, DARK_FG = S["display"], S["surface"]       # lockup on the dark display colour: blue mark
INK = S["onSurface"]
C = {"icon_mark_on_bg": round(ratio(FG, BG), 2), "dark_mark_on_bg": round(ratio(DARK_FG, DARK_BG), 2), "wordmark_ink_on_surface": round(ratio(INK, S["surface"]), 2), "lockup_mark_on_surface": round(ratio(S["primary"], S["surface"]), 2),
     "wordmark_ondisplay_on_display": round(ratio(S["onDisplay"], DARK_BG), 2)}
assert min(C.values()) >= 3.0, C
M = NEW_MARK
# Apple-style bars (Riccardo, 2026-11-25): each solid bar becomes a real path with continuous-curvature ends
# (half superellipse, n=3, fully round across the 6.5 width, easing 60 % further into the straight side; see squircle_bars.py).
# Positions, sizes, colours and squiggles stay as they are.
import re
from squircle_bars import bar_path
assert M.count("<rect ") == 3 and "rx=" not in M
def _bar(m):
    a = dict(re.findall(r'(\w+)="([^"]*)"', m.group(0)))
    return bar_path(float(a["x"]), float(a["y"]), float(a["width"]), float(a["height"]), a.get("fill", "currentColor"))
M = re.sub(r'<rect [^>]*/>', _bar, M)
assert M.count("<rect ") == 0 and M.count("<path ") >= 5
def svg(body, vb="0 0 108 108", w=108, h=108): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="{w}" height="{h}">{body}</svg>\n'
def icon(mark, bg, fg, mask, size, uid): return Lg.icon(mark, bg, fg, mask, size, uid)
# ---- adaptive layers
(OUT / "ic_launcher_background.svg").write_text(svg(f'<rect width="108" height="108" fill="{BG}"/>'))
(OUT / "ic_launcher_foreground.svg").write_text(svg(M.replace("currentColor", FG)))
(OUT / "ic_launcher_monochrome.svg").write_text(svg(M.replace("currentColor", "#000000")))
(OUT / "adaptive_preview.svg").write_text(svg(f'<rect width="108" height="108" fill="{BG}"/><circle cx="54" cy="54" r="33" fill="none" stroke="#00000055" stroke-width="0.5" stroke-dasharray="2 2"/>'
    f'<rect x="18" y="18" width="72" height="72" fill="none" stroke="#00000033" stroke-width="0.5"/><g style="color:{FG}">{M}</g>'))
# ---- outlined Archivo wordmark (wdth 75, wght 800)
f = TTFont(str(D / "fonts/archivo/Archivo[wdth,wght].ttf")); inst = instancer.instantiateVariableFont(f, {"wght": 800, "wdth": 75})
gs = inst.getGlyphSet(); cmap = inst.getBestCmap(); hmtx = inst["hmtx"]; cap = inst["OS/2"].sCapHeight
x, parts = 0, []
for ch in "Riffinery":
    gn = cmap[ord(ch)]; pen = SVGPathPen(gs); gs[gn].draw(pen); parts.append(f'<path transform="translate({x} 0)" d="{pen.getCommands()}"/>'); x += hmtx[gn][0] - 6
WM_W = x
def lockup(mark_fg, text_fg, bg, uid, h=160):
    s = 72 / cap * 0.62   # cap height = 62 % of the 72 px mark box... scale font units to px
    s = (h * 0.42) / cap; tw = WM_W * s; mark = h * 0.8; pad = h * 0.25   # clear space = 0.25 h on every side (= one solid-bar height at the mark's base)
    w = pad + mark + h * 0.12 + tw + pad
    base = h / 2 + cap * s / 2
    body = (f'<rect width="{w:.0f}" height="{h}" fill="{bg}"/><svg x="{pad:.1f}" y="{(h - mark) / 2:.1f}" width="{mark:.1f}" height="{mark:.1f}" viewBox="18 18 72 72" style="color:{mark_fg}">{M}</svg>'
            f'<g transform="translate({pad + mark + h * 0.12:.1f} {base:.1f}) scale({s:.5f} {-s:.5f})" fill="{text_fg}">{"".join(parts)}</g>')
    return svg(body, vb=f"0 0 {w:.0f} {h}", w=round(w), h=h)
(OUT / "wordmark_lockup_light.svg").write_text(lockup(S["primary"], INK, S["surface"], "l"))
(OUT / "wordmark_lockup_dark.svg").write_text(lockup(DARK_FG, S["onDisplay"], DARK_BG, "d"))
(OUT / "wordmark_lockup_mono.svg").write_text(lockup("#000000", "#000000", "#FFFFFF", "m"))
# ---- renders
def b64(p): return base64.b64encode(pathlib.Path(p).read_bytes()).decode()
def b64s(s): return base64.b64encode(s.encode()).decode()
F = "".join(f"@font-face{{font-family:'{n}';src:url(data:font/ttf;base64,{base64.b64encode((D / p).read_bytes()).decode()})}}" for n, p in
            (("Archivo", "fonts/archivo/Archivo[wdth,wght].ttf"), ("DSEG7", "fonts/dseg/DSEG7Classic-Bold.ttf")))   # v5.1: Archivo + DSEG7 only
THEMED = [("themed light", "#D6E2F7", "#26324A"), ("themed dark", "#1E2635", "#C9D6EB")]  # example wallpaper-derived tints (Android picks these, not us)
def launcher(dark):
    wall = "linear-gradient(160deg,#1A2233,#0B0F18)" if dark else "linear-gradient(160deg,#EAF0FA,#C9D6EB)"
    txt = "#EEF4FF" if dark else "#0E1420"
    others = "".join(f'<div class="ap"><div class="ph" style="background:{c}"></div><span>App</span></div>' for c in (["#3A4356", "#4A5368", "#2E3646"] if dark else ["#B8C4D8", "#C7D0E0", "#A9B6CC"]))
    _, tb, tf = THEMED[1] if dark else THEMED[0]
    return (f'<div class="ls" style="background:{wall};color:{txt}"><div class="lab">{"Dark" if dark else "Light"} wallpaper · 48 dp icons</div><div class="rowi">'
            f'<div class="ap">{icon(M, BG, FG, "circle", 48, f"lc{dark}")}<span>Riffinery</span></div>{others}'
            f'<div class="ap">{icon(M, tb, tf, "circle", 48, f"th{dark}")}<span>Themed</span></div></div></div>')
def sheet(): return f"""<!doctype html><html><head><meta charset="utf-8"><style>{F}*{{box-sizing:border-box}}
body{{margin:0;width:1500px;background:{S['surface']};color:{INK};font-family:'Archivo'}}.pg{{padding:36px 40px}}h1{{font:800 56px/0.9 'Archivo';font-stretch:72%;margin:0}}
h2{{font:800 24px/1 'Archivo';font-stretch:80%;margin:0 0 10px}}p{{font-size:15px;line-height:1.4;max-width:1300px;margin:8px 0}}
.sec{{border-top:2px solid {INK};padding:16px 0 20px}}.g{{display:flex;gap:26px;align-items:flex-end;flex-wrap:wrap}}.c{{display:flex;flex-direction:column;gap:6px;align-items:center;font-size:12px;font-weight:600}}
.ls{{width:430px;padding:16px 18px 22px;border-radius:0}}.ls .lab{{font:700 12px/1 'Archivo';letter-spacing:1.2px;text-transform:uppercase;margin-bottom:16px}}
.rowi{{display:flex;gap:22px}}.ap{{display:flex;flex-direction:column;align-items:center;gap:6px;font:500 12px/1 'Archivo'}}.ph{{width:48px;height:48px;border-radius:50%}}
.wm{{display:flex;gap:30px;align-items:center}}.dseg{{font:400 54px/1 'DSEG7';background:{DARK_BG};color:{S['onDisplay']};padding:16px 22px}}.arch{{font:800 60px/1 'Archivo';font-stretch:75%;padding:12px 20px}}
.x4{{image-rendering:pixelated;border:1px solid {S['outline']}}}</style></head><body><div class="pg">
<h1>Half Print · v5.1 colours</h1><p>The fixed v2 geometry with one change: the three solid bars have Apple-style continuous-curvature ends (half superellipse, n = 3, fully round across the 6.5 width, easing 60 % into the straight side; real paths, no circular arcs). Outline-to-outline gap 6.5 dp, farthest ink re-measured in checks-v5.json, inside the 33 dp safe radius. Icon: mark <b>{FG}</b> (v5 blue surface) on bg layer <b>{BG}</b> (crimson primary) = <b>{C['icon_mark_on_bg']}:1</b>. A blue bg layer was tried first and dropped: on light wallpapers the icon had no edge. Lockups: crimson mark + ink on blue ({C['wordmark_ink_on_surface']}:1 ink), blue mark + white on the display colour ({C['dark_mark_on_bg']}:1).</p>
<div class="sec"><h2>Adaptive icon: layers and masks</h2><div class="g">
 <div class="c"><img src="data:image/svg+xml;base64,{b64s((OUT / 'ic_launcher_background.svg').read_text())}" width="120" style="outline:1px solid {S['outline']}">background layer</div>
 <div class="c"><img src="data:image/svg+xml;base64,{b64s((OUT / 'ic_launcher_foreground.svg').read_text())}" width="120" style="outline:1px solid {S['outline']};background:repeating-conic-gradient(#C9D6EB 0 25%,#AEBBD0 0 50%) 0 0/12px 12px">foreground layer (transparent)</div>
 <div class="c"><img src="data:image/svg+xml;base64,{b64s((OUT / 'ic_launcher_monochrome.svg').read_text())}" width="120" style="outline:1px solid {S['outline']};background:#fff">monochrome layer</div>
 <div class="c"><img src="data:image/svg+xml;base64,{b64s((OUT / 'adaptive_preview.svg').read_text())}" width="120">108 dp canvas, 72 dp viewport, 66 dp safe circle</div>
 {"".join(f'<div class="c">{icon(M, BG, FG, mk, 112, f"mk{mk}")}{mk}</div>' for mk in Lg.MASKS)}
</div></div>
<div class="sec"><h2>Launcher at 48 dp</h2><div class="g">{launcher(False)}{launcher(True)}
 <div class="c"><img class="x4" src="data:image/png;base64,{b64(OUT / 'mono_48dp_circle_x4.png')}" width="144">mono at 48 px, 1x, zoomed 3×</div></div>
 <p>Themed icon = the monochrome layer only, tinted by the system from the wallpaper. The tints shown are examples; Android chooses them.</p></div>
<div class="sec"><h2>Play Store icon · 512 px</h2><div class="g"><div class="c"><img src="data:image/png;base64,{b64(OUT / 'play_store_512.png')}" width="256" style="border-radius:20%">512 × 512 PNG, full-bleed square (Play rounds the corners; shown at 50 %)</div></div></div>
<div class="sec"><h2>Wordmark lockup</h2><div class="g" style="flex-direction:column;align-items:flex-start">
 <img src="data:image/svg+xml;base64,{b64s((OUT / 'wordmark_lockup_light.svg').read_text())}" height="120">
 <img src="data:image/svg+xml;base64,{b64s((OUT / 'wordmark_lockup_dark.svg').read_text())}" height="120"></div>
 <p>Clear space = 0.25 × lockup height on every side (included in the files). Minimum size: mark 24 dp, lockup 32 dp tall.</p>
 <h2 style="margin-top:14px">Archivo or DSEG7?</h2><div class="wm"><span class="arch">Riffinery</span><span class="dseg">Riffinery</span><span class="dseg">0:07</span></div>
 <p><b>Archivo wins for the name.</b> DSEG7 is a seven-segment face: it has no real lowercase, so “f”, “i”, “n”, “r” and “y” collapse into approximations that read as a code, not a word. Its letters also share the same 7 strokes, so the word loses its shape at small sizes. DSEG7 stays for numerals only (the take timer, times, versions), where it is the pedal's voice. The wordmark is Archivo ExtraBold at 75 % width, outlined to paths so it needs no font file.</p></div>
</div></body></html>"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 48, "height": 48}); pg.set_content(f"<html><body style='margin:0;background:#fff'>{icon(M, '#FFFFFF', '#000000', 'circle', 48, 'm')}</body></html>")
    pg.screenshot(path=str(OUT / "mono_48dp_circle.png")); pg.close()
    Image.open(OUT / "mono_48dp_circle.png").resize((144, 144), Image.NEAREST).save(OUT / "mono_48dp_circle_x4.png")
    gap48 = gap_cols(str(OUT / "mono_48dp_circle.png"))[0]
    pg = b.new_page(viewport={"width": 512, "height": 512}); pg.set_content(f"<html><body style='margin:0'>{svg(f'<rect width=\"108\" height=\"108\" fill=\"{BG}\"/><g style=\"color:{FG}\">{M}</g>', vb='18 18 72 72', w=512, h=512)}</body></html>")
    pg.screenshot(path=str(OUT / "play_store_512.png")); pg.close()
    for n in ("light", "dark"):
        pg = b.new_page(viewport={"width": 1200, "height": 400}, device_scale_factor=2); svgt = (OUT / f"wordmark_lockup_{n}.svg").read_text()
        pg.set_content(f"<html><body style='margin:0'>{svgt}</body></html>"); pg.locator("svg").first.screenshot(path=str(OUT / f"wordmark_lockup_{n}.png")); pg.close()
    (OUT / "logo-sheet-v5.html").write_text(sheet(), encoding="utf-8")
    pg = b.new_page(viewport={"width": 1500, "height": 900}, device_scale_factor=2); pg.goto((OUT / "logo-sheet-v5.html").as_uri()); pg.evaluate("document.fonts.ready")
    pg.screenshot(path=str(OUT / "logo-sheet-v5.png"), full_page=True)
    pg.set_viewport_size({"width": 1500, "height": 900})
    for dark in (False, True):
        pg.locator(".ls").nth(int(dark)).screenshot(path=str(OUT / f"launcher_48dp_{'dark' if dark else 'light'}.png"))
    b.close()
im = Image.open(OUT / "play_store_512.png"); C.update({"play_store_px": im.size, "play_store_kb": round((OUT / "play_store_512.png").stat().st_size / 1024), "mono_48px_gap_px": gap48})
# Farthest ink from centre on the full 108 dp canvas at 10 px/dp (same method as build_logo_halfprint_v4.py). Safe radius is 33 dp (66 dp circle).
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 1080, "height": 1080})
    pg.set_content(f"<html><body style='margin:0'>{svg(M.replace('currentColor', '#000'), w=1080, h=1080)}</body></html>")
    tmp = OUT / "_farthest_ink.png"; pg.screenshot(path=str(tmp)); pg.close(); b.close()
ink = Image.open(tmp).convert("L"); px = ink.load(); far = 0; SAFE = 33
for y in range(0, 1080, 1):
    for x in range(0, 1080, 1):
        if px[x, y] < 128: far = max(far, math.hypot(x / 10 - 54, y / 10 - 54))
tmp.unlink()
C.update({"farthest_ink_dp": round(far, 2), "safe_radius_dp": SAFE, "inside_safe_zone": round(far, 2) <= SAFE})
assert C["inside_safe_zone"], C
(OUT / "checks-v5.json").write_text(json.dumps(C, indent=1) + "\n"); print(C)
