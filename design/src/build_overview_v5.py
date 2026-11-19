"""v5 overview (4 screens at 1x + 200 %) and v4 Stompbox vs v5 comparison."""
import base64, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build_mockups_v5 as B5, palette_v5 as P5
from palette_v2 import ratio
from playwright.sync_api import sync_playwright
B = B5.B; D = pathlib.Path(__file__).resolve().parent.parent; V5 = D / "v5"; V4 = D / "v4"; S = P5.SCHEME
def img(p, w): return f'<img src="data:image/png;base64,{base64.b64encode(p.read_bytes()).decode()}" width="{w}">'
def on(h): return "#000" if ratio(h, "#000000") > ratio(h, "#FFFFFF") else "#FFF"
SW = ["surface", "display", "label", "primary", "record", "onSurface", "outline", "waveOriginal", "waveToned", "meterSafe", "led"]
SCR = ["record", "review", "sound", "tone"]
CSS = B.faces() + f"""*{{box-sizing:border-box}}body{{margin:0;background:{S['surfaceContainerLowest']};color:{S['onSurface']};font-family:'Archivo'}}.pg{{padding:36px 40px}}
h1{{font:800 60px/0.9 'Archivo';font-stretch:72%;margin:0}}.line{{font-size:18px;line-height:1.4;max-width:1150px;margin:10px 0}}.meta{{font-size:14px;color:{S['onSurfaceVariant']}}}
.sw{{display:flex;margin:12px 0}}.sw div{{width:104px;padding:48px 6px 6px;font:700 11px/1.25 'Archivo'}}.row{{display:flex;gap:18px;align-items:flex-start;margin-top:14px}}
.cap{{font:800 12px/1.2 'Archivo';letter-spacing:1.4px;text-transform:uppercase;margin-bottom:6px}}.note{{font-size:13px;line-height:1.4;color:{S['onSurfaceVariant']};max-width:1250px;margin-top:14px}}
th{{text-align:left;font:800 13px/1.2 'Archivo';letter-spacing:1px;text-transform:uppercase;padding:0 12px 8px 0}}td{{vertical-align:top;padding:0 12px 14px 0}}ul{{font-size:16px;line-height:1.45;max-width:1250px}}"""
NOTE = ("360 × 776 dp. Waveforms: real peaks of the synthetic A2 emulator take on a 48 dB log display; the “Clipped at 0:04” light and the 0:04 / 0:07 markers are illustrative (that take has 0 clip events). "
        "Meter: −60 to 0 dBFS, 20 ms peak, too-loud zone from −3 dBFS, value −17.8 dBFS = the take’s 20 ms peak at 0:07. 200 % renders use Android 14’s non-linear table (checked against AOSP FontScaleConverterFactory, main branch). "
        "Knob ranges, Drive’s 0.5 step and its default of 3 are placeholders until the A4 brief. Tone: the transport is pinned to the bottom; at 200 % the controls scroll above it (last frame: scrolled to the end). "
        "Fonts rendered: Archivo and DSEG7 only (v5/fonts-rendered-v5.json).")
def page(body, w): return f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body style='width:{w}px'><div class='pg'>{body}</div></body></html>"
def main():
    sw = "".join(f'<div style="background:{S[r]};color:{on(S[r])};{"box-shadow:inset 0 0 0 1px " + S["outline"] if r == "surface" else ""}">{r}<br>{S[r]}</div>' for r in SW)
    one = "".join(f'<div><div class="cap">{s} · 1x</div>{img(V5 / f"mockups-v5-{s}.png", 300)}</div>' for s in SCR)
    two = "".join(f'<div><div class="cap">{s} · 200 % font</div>{img(V5 / f"mockups-v5-{s}-fs200.png", 230)}</div>' for s in SCR) + f'<div><div class="cap">tone · 200 % · scrolled to end</div>{img(V5 / "mockups-v5-tone-fs200-scrolled.png", 230)}</div>'
    ov = page(f'<h1>Riffinery v5.1 · Stompbox on blue</h1><p class="line">Riccardo’s pick: the Stompbox layout, type and components on Sleeve’s pale-blue surface. The pedal metaphor stays (7-segment display window, cream label plate, crimson primary, record red); everything else is re-tuned to sit on blue.</p>'
              f'<p class="meta">Fonts: DSEG7 Classic Bold (times only) · Archivo 72–100 % width (labels, headings, body)</p><div class="sw">{sw}</div><div class="row">{one}</div><div class="row">{two}</div><p class="note">{NOTE}</p>', 1360)
    th = "<tr><th></th><th>v4 Stompbox (peach)</th><th>v5.1 (blue)</th></tr>"
    tr = "".join(f'<tr><th>{s}</th><td>{img(V4 / f"mockups-v4-stompbox-{s}.png", 300)}</td><td>{img(V5 / f"mockups-v5-{s}.png", 300)}</td></tr>' for s in SCR)
    pairs = [("surface", "#FFD2BC", S["surface"]), ("display housing", "#16100E", S["display"]), ("label plate", "#FFE27A", S["label"]), ("on display", "#FFF3EA", S["onDisplay"]),
             ("LED / meter hot", "#FF4D5E", S["led"]), ("ink", "#1B1311", S["onSurface"]), ("primary", "#A3164D", S["primary"]), ("record", "#C8102E", S["record"])]
    ch = "".join(f"<li><b>{n}</b>: {a} → {b}</li>" for n, a, b in pairs)
    cmp_ = page(f'<h1>v4 Stompbox → v5.1</h1><p class="line">Same layout, type and components. Changes: the blue surface and re-tuned tokens, EQ placeholder range ±12 dB, “Level-matched” back on the A/B switch, the AMP-SIM PREVIEW stamp on Tone too, Drive 0–10 in 0.5 steps with default 3 (placeholder), and on Sound the value-only mini knobs are gone: the preset row is one “Edit tone” button; v5.1: Tone gets a pinned listening transport, evenly spaced chain labels, no hazard-tape stripe on the warning label, Archivo + DSEG7 only.</p>'
                f'<div style="display:flex;gap:40px"><table>{th}{tr}</table><div><div class="cap">Token changes</div><ul>{ch}</ul></div></div>', 1300)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"]); pg = b.new_page(viewport={"width": 1400, "height": 900})
        for name, h in (("overview-v5", ov), ("compare-v4-v5", cmp_)):
            hp = V5 / f"{name}.html"; hp.write_text(h, encoding="utf-8"); pg.goto(hp.as_uri()); pg.evaluate("document.fonts.ready"); pg.screenshot(path=str(V5 / f"{name}.png"), full_page=True); print(V5 / f"{name}.png")
        b.close()
main()
