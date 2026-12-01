"""Riffinery brand sheet v5 -> ../brand-v5.png: palette (roles + contrast), type, logo + clear space, icon sizes, do / don't, sample screen."""
import base64, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import palette_v5 as P5
from palette_v2 import ratio
from playwright.sync_api import sync_playwright
S = P5.SCHEME; D = pathlib.Path(__file__).resolve().parent.parent; L = D / "logo/5-half-print/v5"
def b64(p): return base64.b64encode(pathlib.Path(p).read_bytes()).decode()
def svgsrc(p): return "data:image/svg+xml;base64," + b64(p)
F = "".join(f"@font-face{{font-family:'{n}';src:url(data:font/ttf;base64,{b64(D / p)})}}" for n, p in
            (("Archivo", "fonts/archivo/Archivo[wdth,wght].ttf"), ("DSEG7", "fonts/dseg/DSEG7Classic-Bold.ttf")))
def on(h): return S["onSurface"] if ratio(S["onSurface"], h) >= ratio("#FFFFFF", h) else "#FFFFFF"
SW = [("surface", "surface", "onSurface", "text"), ("onSurface", "ink · text", "surface", "text"), ("onSurfaceVariant", "secondary text", "surface", "text"),
      ("primary", "crimson · actions, icon bg", "surface", "text"), ("record", "record red", "onRecord", "text"), ("display", "display housing", "onDisplay", "text"),
      ("label", "cream label plate", "onLabel", "text"), ("led", "LED · meter hot", "display", "text"), ("meterSafe", "meter safe", "meterTrack", "ui"),
      ("waveOriginal", "teal · Original wave, non-text", "display", "ui"), ("waveToned", "tangerine · Toned wave, non-text", "display", "ui"), ("outline", "outline", "surface", "ui")]
sw = "".join(f'<div class="s"><div class="chip" style="background:{S[r]};color:{on(S[r])}">{S[r]}</div><b>{r}</b><span>{d}</span>'
             f'<span class="cr">{"" if not p else f"{ratio(S[r], S[p]):.2f}:1 vs {p}"} · {k}</span></div>' for r, d, p, k in SW)
icons = "".join(f'<div class="c"><img src="data:image/png;base64,{b64(L / "play_store_512.png")}" width="{w}" style="border-radius:{"50%" if w <= 96 else "20%"}"><span>{lab}</span></div>'
                for w, lab in ((256, "Play Store 512 px (50 %)"), (96, "96 dp"), (48, "48 dp launcher"), (24, "24 dp minimum")))
DONT = [("Mark in teal or tangerine", f'<div class="ic" style="background:{S["primary"]}"><img src="data:image/svg+xml;base64,{base64.b64encode((L / "ic_launcher_monochrome.svg").read_text().replace("#000000", S["waveOriginal"]).encode()).decode()}"></div>', "Teal and tangerine are wave colours only."),
        ("Blue mark on a blue bg", f'<div class="ic" style="background:{S["surface"]};outline:1px dashed {S["outline"]}"><img src="{svgsrc(L / "ic_launcher_foreground.svg")}"></div>', "No edge on light wallpapers."),
        ("Stretch or squash", f'<div class="ic" style="background:{S["primary"]}"><img src="{svgsrc(L / "ic_launcher_foreground.svg")}" style="transform:scale(1.45,0.7)"></div>', "Keep the 1:1 mark."),
        ("Words in DSEG7", f'<div class="ic" style="background:{S["display"]};color:{S["onDisplay"]};font:400 15px/72px DSEG7;text-align:center;width:150px">riffinery</div>', "DSEG7 is for numerals only."),
        ("Gradients, glows, shadows", f'<div class="ic" style="background:linear-gradient(135deg,{S["primary"]},#5A2BD6);box-shadow:0 8px 20px #0006"><img src="{svgsrc(L / "ic_launcher_foreground.svg")}"></div>', "Flat colour fields only.")]
DO = [("Crimson icon, blue mark", f'<div class="ic" style="background:{S["primary"]}"><img src="{svgsrc(L / "ic_launcher_foreground.svg")}"></div>', "6.17:1, reads on light and dark wallpapers."),
      ("Times in DSEG7", f'<div class="ic" style="background:{S["display"]};color:{S["onDisplay"]};font:400 26px/72px DSEG7;text-align:center;width:150px">0:07</div>', "Pedal display voice."),
      ("Cream label for warnings", f'<div class="ic" style="background:{S["label"]};color:{S["onLabel"]};font:700 12px/1.25 Archivo;padding:10px;width:150px;text-align:left">Too loud in places</div>', "Ink on cream, 14+:1.")]
def phone(name):   # v5.1: each sample sits in a device frame that clips to the 360 x 776 dp screen, so nothing reads as outside the phone
    return f'<figure class="phone"><img src="data:image/png;base64,{b64(D / f"v5/mockups-v5-{name}.png")}" width="360" height="776" alt=""><figcaption>{name} · 1x</figcaption></figure>'
def card(t, art, n, ok): return f'<div class="dd {"ok" if ok else "no"}">{art}<b>{"Do" if ok else "Don’t"}: {t}</b><span>{n}</span></div>'
html = f"""<!doctype html><html><head><meta charset="utf-8"><style>{F}*{{box-sizing:border-box}}body{{margin:0;width:1600px;background:{S['surface']};color:{S['onSurface']};font-family:'Archivo'}}
.pg{{padding:40px 44px}}h1{{font:800 72px/0.9 'Archivo';font-stretch:72%;margin:0}}h2{{font:800 26px/1 'Archivo';font-stretch:80%;margin:0 0 12px}}p{{font-size:15px;line-height:1.4;margin:6px 0;max-width:1400px}}
.sec{{border-top:2px solid {S['onSurface']};padding:16px 0 22px}}.grid{{display:grid;grid-template-columns:repeat(6,1fr);gap:14px}}
.s{{display:flex;flex-direction:column;gap:3px;font-size:12px}}.chip{{height:78px;display:flex;align-items:flex-end;padding:6px 8px;font:700 13px/1 'Archivo';box-shadow:inset 0 0 0 1px {S['outline']}}}.s span{{color:{S['onSurfaceVariant']}}}.cr{{font-weight:700}}
.two{{display:grid;grid-template-columns:1.25fr 1fr;gap:40px}}.ty div{{border-bottom:1px solid {S['outlineVariant']};padding:8px 0;display:flex;align-items:baseline;gap:18px}}.ty em{{font:600 12px/1.2 'Archivo';font-style:normal;color:{S['onSurfaceVariant']};width:230px;flex:none}}
.cs{{position:relative;display:inline-block;outline:2px dashed {S['primary']};outline-offset:0}}.cs .m{{position:absolute;font:700 11px/1 'Archivo';color:{S['primary']}}}
.g{{display:flex;gap:28px;align-items:flex-end;flex-wrap:wrap}}.c{{display:flex;flex-direction:column;align-items:center;gap:6px;font-size:12px;font-weight:600}}
.dds{{display:grid;grid-template-columns:repeat(4,1fr);gap:18px}}.dd{{display:flex;flex-direction:column;gap:5px;font-size:12.5px;padding-top:8px;border-top:4px solid}}.dd.ok{{border-color:{S['onSurface']}}}.dd.no{{border-color:{S['record']}}}
.dd b{{font-size:14px}}.ic{{width:72px;height:72px;display:flex;align-items:center;justify-content:center;overflow:hidden}}.ic img{{width:72px;height:72px}}
code{{font-family:'Archivo';font-weight:600;font-stretch:87%;background:{S['surfaceContainerHigh']};padding:0 3px}}.sample{{display:flex;gap:36px;align-items:flex-start;margin-top:12px}}.phone{{margin:0;display:flex;flex-direction:column;gap:8px;font:700 12px/1 'Archivo'}}
.phone img{{display:block;width:360px;height:776px;object-fit:cover;object-position:top;border:10px solid {S['onSurface']};border-radius:34px;box-sizing:content-box;background:{S['surface']};overflow:hidden}}</style></head><body><div class="pg">
<h1>Riffinery · brand v5.1</h1><p>The phone is the pedal: a pale-blue enclosure, a black seven-segment display window for the take, a cream warning label, crimson for the one forward action and record red for recording. Flat colour fields, tiny exact labels, nothing glossy.</p>
<div class="sec"><h2>Palette · roles and contrast</h2><div class="grid">{sw}</div><p>Text pairs ≥ 4.5:1, UI ≥ 3:1, checked by <code>src/palette_v5.py</code> (35 pairs, 0 failing; lowest text 5.88:1, lowest UI 3.18:1, the filled clip badge on the display housing). Teal and tangerine never carry text.</p></div>
<div class="sec two"><div><h2>Type</h2><div class="ty">
 <div><em>DSEG7 Classic Bold · numerals only (timer, times)</em><span style="font:400 64px/1 DSEG7">0:07</span><span style="font:400 28px/1 DSEG7">0:03 0:09</span></div>
 <div><em>Archivo 800 · 72 % width · titles 34–48 sp</em><span style="font:800 46px/1 Archivo;font-stretch:72%">Take 3</span></div>
 <div><em>Archivo 800 · 80 % width · action blocks 26 sp</em><span style="font:800 26px/1 Archivo;font-stretch:80%">Apply tone</span></div>
 <div><em>Archivo 700 · 87 % width · caps labels 11 sp, +1.6 tracking</em><span style="font:700 11px/1 Archivo;font-stretch:87%;letter-spacing:1.6px;text-transform:uppercase">Input level · AMP-SIM PREVIEW · Level-matched</span></div>
 <div><em>Archivo 400–600 · body 12–14 sp</em><span style="font:400 14px/1.35 Archivo">Some parts may crackle. Try again a bit further away?</span></div></div>
 <p>All OFL (see LICENSES.md). DSEG has the Reserved Font Name “DSEG”: rename any subset shipped in the APK.</p></div>
<div><h2>Logo and clear space</h2><div class="cs"><img src="{svgsrc(L / 'wordmark_lockup_light.svg')}" height="150"><span class="m" style="left:6px;top:6px">clear space = ¼ height</span></div>
 <p style="margin-top:12px">Half Print: level bars split at the playhead, solid where played, hand-drawn where still to come. Wordmark: Archivo ExtraBold 75 %, outlined. Minimum: mark 24 dp, lockup 32 dp tall.</p>
 <img src="{svgsrc(L / 'wordmark_lockup_dark.svg')}" height="90" style="margin-top:8px"></div></div>
<div class="sec"><h2>Icon at its sizes</h2><div class="g">{icons}<div class="c"><img src="data:image/png;base64,{b64(L / 'launcher_48dp_light.png')}" width="400"><span>launcher, light</span></div><div class="c"><img src="data:image/png;base64,{b64(L / 'launcher_48dp_dark.png')}" width="400"><span>launcher, dark (themed icon = mono layer)</span></div></div></div>
<div class="sec"><h2>Do · don’t</h2><div class="dds">{"".join(card(*d, True) for d in DO)}{"".join(card(*d, False) for d in DONT)}</div></div>
<div class="sec"><h2>Sample screen</h2><p style="max-width:1400px">Record, Sound and Tone at 360 × 776 dp, each inside its phone frame, drawn from the real A2b strum take (“Acoustic Guitar G-D-C” by alomsound, CC BY 4.0; visual data only, no audio shipped). The meter and timer are the hero on Record (−60 to 0 dBFS, 20 ms peak; 0:12 at −8.41 dBFS, same buffer). The Toned waveform is the same take, illustrative until A4 DSP exists. The waveform is the hero on Sound (48 dB log display, Original hollow / Toned filled). Tone keeps listening in reach: a transport pinned to the bottom with play/pause, position, a Repeat state and the AMP-SIM PREVIEW stamp. The chain is Input gain → Low cut → EQ → Drive → Output guard. One forward action per screen, as a crimson block bottom-right.</p><div class="sample">{phone('record')}{phone('sound')}{phone('tone')}</div></div>
</div></body></html>"""
(D / "brand-v5.html").write_text(html, encoding="utf-8")
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"]); pg = b.new_page(viewport={"width": 1600, "height": 900}, device_scale_factor=1.5)
    pg.goto((D / "brand-v5.html").as_uri()); pg.evaluate("document.fonts.ready"); pg.screenshot(path=str(D / "brand-v5.png"), full_page=True); b.close()
print(D / "brand-v5.png")
