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
SCR = ["record-ready", "record", "record-clipped", "review", "sound", "tone"]; SCR4 = ["record", "review", "sound", "tone"]
CSS = B.faces() + f"""*{{box-sizing:border-box}}body{{margin:0;background:{S['surfaceContainerLowest']};color:{S['onSurface']};font-family:'Archivo'}}.pg{{padding:36px 40px}}
h1{{font:800 60px/0.9 'Archivo';font-stretch:72%;margin:0}}.line{{font-size:18px;line-height:1.4;max-width:1150px;margin:10px 0}}.meta{{font-size:14px;color:{S['onSurfaceVariant']}}}
.sw{{display:flex;margin:12px 0}}.sw div{{width:104px;padding:48px 6px 6px;font:700 11px/1.25 'Archivo'}}.row{{display:flex;gap:18px;align-items:flex-start;margin-top:14px}}
.cap{{font:800 12px/1.2 'Archivo';letter-spacing:1.4px;text-transform:uppercase;margin-bottom:6px}}.note{{font-size:13px;line-height:1.4;color:{S['onSurfaceVariant']};max-width:1250px;margin-top:14px}}
th{{text-align:left;font:800 13px/1.2 'Archivo';letter-spacing:1px;text-transform:uppercase;padding:0 12px 8px 0}}td{{vertical-align:top;padding:0 12px 14px 0}}ul{{font-size:16px;line-height:1.45;max-width:1250px}}"""
TS, TC = B5.TS, B5.TC; _r, _c = TS["record"], TC["record"]
def db(v): return f"{v:.2f}".replace("-", "−")
NOTE = (f"360 × 776 dp. All waveforms, times and meter values come from the A2b real takes as saved by the app on the Android emulator (src/take_data_v5.py); the synthetic A2 take is no longer used. "
        f"Clean frames: the strum take, {TS['duration_s']:.2f} s long (shown as {TS['duration_mss']}), 0 clip events, so no clip light, no clip markers and no “Too loud in places” card. Waveforms: max |sample| per bar on a 48 dB log display. "
        "Record (ready): timer 0:00, meter idle, the tune-up hint visible, Record footswitch. "
        f"Record (clean, recording): timer {_r['timer']} and meter {db(_r['meter_dbfs'])} dBFS from the same 20 ms buffer ({_r['buffer_span_s'][0]:.2f}–{_r['buffer_span_s'][1]:.2f} s); the hint is hidden once the take starts. Review at {B.mss(B.POS_REV * B.DUR)}, Sound and Tone at {B.mss(B.POS_SND * B.DUR)}. "
        "The Toned waveform is the same take: illustrative until A4 DSP exists. "
        f"Record (clipped), from app capture (emulator): Easy Soup take, timer {_c['timer']} and meter {db(_c['meter_dbfs'])} dBFS from buffer {_c['buffer_span_s'][0]:.2f}–{_c['buffer_span_s'][1]:.2f} s, the moment of the real screenshot; "
        f"latch “Clipped at {TC['clip_stamp']}” = first clip at {TC['first_clip_s']:.3f} s take time (≥ 3 samples ≥ 0.99, WAV and sidecar agree, {TC['clip_events_wav']} events). "
        "A 4 dp record-red (#C8102E) rim around the display housing marks the latch until Stop; the “Clipped at 0:12” badge is filled #C8102E with white text (5.88:1); the meter stays on the live level (it does not fill the whole too-loud zone). TalkBack announces the clip once, at latch time, with no repeats. "
        "Meter: −60 to 0 dBFS linear, 40 segments of 1.5 dB, 20 ms peak, too-loud zone from −3 dBFS, always hatched; a segment lights when the live peak is above its lower edge. 200 % renders use Android 14’s non-linear table (checked against AOSP FontScaleConverterFactory, main branch). "
        "A4c: knob ranges and steps are set (gain ±12 dB, EQ ±12 dB, drive 0–10, all in 0.5 steps; Drive default 3). Tone chain: Input gain → Low cut → EQ → Drive → Output guard. The transport is pinned (play/pause, position, Repeat state, AMP-SIM PREVIEW); at 200 % the controls scroll above it. "
        "Fonts rendered: Archivo and DSEG7 only (v5/fonts-rendered-v5.json).")
CREDITS = ("Audio used as visual data only, no audio shipped: "
           "“Acoustic Guitar G-D-C” by alomsound, https://freesound.org/people/alomsound/sounds/765330/, CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). "
           "“Easy Soup” by Evandro.Meneses, https://freesound.org/people/Evandro.Meneses/sounds/854187/, CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). "
           "Both recorded on a phone, decoded from Freesound’s HQ preview, played into the emulator mic and saved by the app; waveforms and meter values are derived from those takes.")
CAP = {"record-ready": "record · ready", "record": "record · clean · recording", "record-clipped": "record · clipped · from app capture (emulator)"}
def page(body, w): return f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body style='width:{w}px'><div class='pg'>{body}</div></body></html>"
def main():
    sw = "".join(f'<div style="background:{S[r]};color:{on(S[r])};{"box-shadow:inset 0 0 0 1px " + S["outline"] if r == "surface" else ""}">{r}<br>{S[r]}</div>' for r in SW)
    one = "".join(f'<div><div class="cap">{CAP.get(s, s)} · 1x</div>{img(V5 / f"mockups-v5-{s}.png", 230)}</div>' for s in SCR)
    two = "".join(f'<div><div class="cap">{CAP.get(s, s)} · 200 % font</div>{img(V5 / f"mockups-v5-{s}-fs200.png", 180)}</div>' for s in SCR) + f'<div><div class="cap">tone · 200 % · scrolled to end</div>{img(V5 / "mockups-v5-tone-fs200-scrolled.png", 180)}</div>'
    ov = page(f'<h1>Riffinery v5.1 · Stompbox on blue</h1><p class="line">Riccardo’s pick: the Stompbox layout, type and components on Sleeve’s pale-blue surface. The pedal metaphor stays (7-segment display window, cream label plate, crimson primary, record red); everything else is re-tuned to sit on blue.</p>'
              f'<p class="meta">Fonts: DSEG7 Classic Bold (times only) · Archivo 72–100 % width (labels, headings, body)</p><div class="sw">{sw}</div><div class="row">{one}</div><div class="row">{two}</div><p class="note">{NOTE}</p><p class="note"><b>Credits.</b> {CREDITS}</p>', 1500)
    th = "<tr><th></th><th>v4 Stompbox (peach)</th><th>v5.1 (blue, real A2b strum take)</th></tr>"
    tr = "".join(f'<tr><th>{s}</th><td>{img(V4 / f"mockups-v4-stompbox-{s}.png", 300)}</td><td>{img(V5 / f"mockups-v5-{s}.png", 300)}</td></tr>' for s in SCR4)
    pairs = [("surface", "#FFD2BC", S["surface"]), ("display housing", "#16100E", S["display"]), ("label plate", "#FFE27A", S["label"]), ("on display", "#FFF3EA", S["onDisplay"]),
             ("LED / meter hot", "#FF4D5E", S["led"]), ("ink", "#1B1311", S["onSurface"]), ("primary", "#A3164D", S["primary"]), ("record", "#C8102E", S["record"])]
    ch = "".join(f"<li><b>{n}</b>: {a} → {b}</li>" for n, a, b in pairs)
    cmp_ = page(f'<h1>v4 Stompbox → v5.1</h1><p class="line">Same layout, type and components. Changes: the blue surface and re-tuned tokens, EQ range ±12 dB, “Level-matched” back on the A/B switch, the AMP-SIM PREVIEW stamp on Tone too, Drive 0–10 in 0.5 steps with default 3, and on Sound the value-only mini knobs are gone: the preset row is one “Edit tone” button; v5.1: Tone gets a pinned listening transport, evenly spaced chain labels, no hazard-tape stripe on the warning label, Archivo + DSEG7 only. A4c then set the Tone chain to Input gain → Low cut → EQ → Drive → Output guard, dropped the Speaker row and the A/B switch from Tone, and added a Repeat state on the transport. Data: v4 is drawn from the synthetic A2 take; v5.1 from the real A2b strum take (0 clips, so no clip light, markers or warning card).</p>'
                f'<div style="display:flex;gap:40px"><table>{th}{tr}</table><div><div class="cap">Token changes</div><ul>{ch}</ul></div></div>', 1300)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"]); pg = b.new_page(viewport={"width": 1800, "height": 900})
        for name, h in (("overview-v5", ov), ("compare-v4-v5", cmp_)):
            hp = V5 / f"{name}.html"; hp.write_text(h, encoding="utf-8"); pg.goto(hp.as_uri()); pg.evaluate("document.fonts.ready"); pg.screenshot(path=str(V5 / f"{name}.png"), full_page=True); print(V5 / f"{name}.png")
        b.close()
main()
