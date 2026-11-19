"""v4 overviews: one sheet per direction (4 screens at 1x + 200 %), a combined 3-direction sheet, and the v2 / v3 / v4 structural comparison TASK_V3 asks for."""
import base64, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import palette_v4 as P, build_mockups_v4 as B
from playwright.sync_api import sync_playwright
D = pathlib.Path(__file__).resolve().parent.parent; V = D / "v4"
def img(p, w): return f'<img src="data:image/png;base64,{base64.b64encode(p.read_bytes()).decode()}" width="{w}">'
FONTS = {"stompbox": "DSEG7 Classic Bold (readouts only) · Archivo 72–100 % width (labels, headings) · Archivo body", 
         "sleeve": "Big Shoulders Display 800–900 (numerals, headings) · Atkinson Hyperlegible Next (text)",
         "grid": "Chivo 400–900 (UI, numerals with tnum) · Chivo Mono (values)"}
KEYS = {"stompbox": ["surface", "display", "label", "primary", "record", "waveOriginal", "waveToned", "led"],
        "sleeve": ["surface", "block", "block2", "block3", "tape", "waveOriginal", "waveTonedOnInk", "record"],
        "grid": ["surface", "cell", "lilac", "mint", "butter", "peach", "sky", "record", "waveOriginal", "waveToned"]}
SCR = ["record", "review", "sound", "tone"]
CSS = (B.faces() + """*{box-sizing:border-box}body{margin:0;background:#EDE8E1;color:#1B1714;font-family:'Atkinson Hyperlegible Next'}
.pg{padding:36px 40px}h1{font:900 64px/0.9 'Big Shoulders Display';margin:0 0 6px;text-transform:uppercase}h2{font:900 44px/0.9 'Big Shoulders Display';margin:0;text-transform:uppercase}
.line{font-size:18px;line-height:1.35;max-width:1100px;margin:8px 0 6px}.meta{font-size:14px;line-height:1.4;color:#4A423C}
.row{display:flex;gap:18px;align-items:flex-start;margin-top:14px}.cap{font:700 12px/1.2 'Atkinson Hyperlegible Next';letter-spacing:1.2px;text-transform:uppercase;margin-bottom:6px}
.sw{display:flex;gap:0;margin-top:10px}.sw div{width:96px;padding:46px 6px 6px;font:700 11px/1.25 'Atkinson Hyperlegible Next';border-right:1px solid #EDE8E1}
.dir{border-top:3px solid #1B1714;padding-top:16px;margin-top:22px}.n{font:900 120px/0.8 'Big Shoulders Display';float:right}
.note{font-size:13px;color:#4A423C;margin-top:10px;max-width:1500px}
.cmp td{vertical-align:top;padding:0 10px 14px 0}.cmp th{text-align:left;font:700 13px/1.2 'Atkinson Hyperlegible Next';letter-spacing:1px;text-transform:uppercase;padding:0 10px 8px 0}
ol{font-size:17px;line-height:1.4;max-width:1500px;padding-left:22px}""")
def lumtext(h):
    from palette_v2 import ratio
    return "#000" if ratio(h, "#000000") > ratio(h, "#FFFFFF") else "#FFF"
def dir_block(k, i, full):
    name, line = B.DIRS[k][0], B.DIRS[k][1]; sc = P.SCHEMES[k]
    sw = "".join(f'<div style="background:{sc[r]};color:{lumtext(sc[r])}">{r}<br>{sc[r]}</div>' for r in KEYS[k])
    one = "".join(f'<div><div class="cap">{s} · 1x</div>{img(V / f"mockups-v4-{k}-{s}.png", 300)}</div>' for s in SCR)
    two = "".join(f'<div><div class="cap">{s} · 200 % font</div>{img(V / f"mockups-v4-{k}-{s}-fs200.png", 220)}</div>' for s in SCR) if full else ""
    return f'''<div class="dir"><span class="n">0{i}</span><h2>{name}</h2><p class="line">{line}</p><p class="meta">Fonts: {FONTS[k]}</p><div class="sw">{sw}</div>
<div class="row">{one}</div>{f'<div class="row">{two}</div>' if full else ''}</div>'''
NOTE = ("360 × 776 dp. Waveforms are drawn from the real peaks of an A2 emulator take (take_20261119_173510.wav, 9.94 s, synthetic signal). "
        "That take has 0 clip events under the 3-sample rule, so the “Clipped at 0:04” light and the 0:04 / 0:07 markers are illustrative, placed on its two hottest regions. "
        "200 % renders use the Android 14 non-linear font-scale table (from AOSP memory, not checked on a device). Copy, flow and states: v1.2.")
def page(body, w): return f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body style='width:{w}px'><div class='pg'>{body}</div></body></html>"
def compare():
    rows = [("Record", "s2-record", "record"), ("Sound", "s4-sound", "sound"), ("Tone", "s5-tone", "tone")]
    th = "<tr><th></th><th>v2 (Nov, rejected)</th><th>v3 (rejected)</th>" + "".join(f"<th>v4 · {B.DIRS[k][0]}</th>" for k in B.DIRS) + "</tr>"
    tr = "".join(f'<tr><th>{lab}</th><td>{img(D / f"mockups-v2-bricolage-atkinson-light-{a}.png", 230)}</td><td>{img(D / f"mockups-v3-bricolage-atkinson-light-{a}.png", 230)}</td>'
                 + "".join(f'<td>{img(V / f"mockups-v4-{k}-{b}.png", 230)}</td>' for k in B.DIRS) + "</tr>" for lab, a, b in rows)
    sent = ["<b>Grid:</b> v2 and v3 were one centred column of rounded cards on a light surface with a top app bar; every v4 direction is built on an explicit structure that runs off the edges (a pedal enclosure with a display window, a 6-column sleeve grid with full-bleed colour blocks, a 4-column cell grid), and nothing is centred.",
            "<b>Scale:</b> v2/v3 used one modest type ramp (about 1.5× from body to title); v4 jumps from 11–13 sp labels straight to 72–200 sp numerals and words, so the take time and the take name carry the screen and everything else is quiet.",
            "<b>Hierarchy:</b> in v2/v3 the waveform, controls and next step had equal weight inside equal cards; in v4 the meter + timer (Record) and the real take waveform (Review/Sound) are the hero, and the one forward action sits as a solid colour block in the bottom-right thumb zone while secondary actions drop to plain text."]
    return f'<h1>What changed structurally</h1><p class="line">Same copy, flow and states in every column. Light themes shown.</p><table class="cmp">{th}{tr}</table><ol>{"".join(f"<li>{s}</li>" for s in sent)}</ol>'
def main():
    jobs = {}
    for i, k in enumerate(B.DIRS, 1):
        jobs[f"overview-v4-{k}.png"] = page(f'<h1>Riffinery v4 · direction {i}</h1>' + dir_block(k, i, True) + f'<p class="note">{NOTE}</p>', 1360)
    jobs["overview-v4-directions.png"] = page('<h1>Riffinery v4 · three directions</h1><p class="line">Record · Review · Sound · Tone, light, 1x. Same v1.2 copy, flow and states. Per-direction sheets carry the 200 % renders.</p>'
                                             + "".join(dir_block(k, i, False) for i, k in enumerate(B.DIRS, 1)) + f'<p class="note">{NOTE}</p>', 1360)
    jobs["compare-v2-v3-v4.png"] = page(compare(), 1400)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"]); pg = b.new_page(viewport={"width": 1400, "height": 900})
        for f, h in jobs.items():
            hp = V / f.replace(".png", ".html"); hp.write_text(h); pg.goto(hp.as_uri()); pg.evaluate("document.fonts.ready")
            out = (D / f) if f == "overview-v4-directions.png" else (V / f)
            pg.screenshot(path=str(out), full_page=True); print(out)
        b.close()
main()
