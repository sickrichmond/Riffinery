"""Part 1 overview: tells list + before (v2) / after (v3) for Record, Sound, Tone, light and dark.
Run: python3 build_overview_v3.py && /tmp/pwv/bin/python render_overview_v3.py  -> ../overview-v3-part1.png"""
import pathlib, base64, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import palette_v3 as P
D = pathlib.Path(__file__).resolve().parent.parent
TELLS = [
 ("Rounded tinted cards for everything", "16–28 dp cards on the waveform, the list row, every Tone block, the info and the hint", "Ink rules and hairlines on the page; corners 0–4 dp. Only the record button and LEDs stay round."),
 ("Pills everywhere", "Badges, buttons, tags and the lock chip all 999 dp", "4 dp buttons, a rubber-stamp AMP-SIM PREVIEW, an outlined Always on plate, LATER in tracked caps."),
 ("Stacked pastel blobs", "Blue info, yellow hint, peach tag, same radius, same weight", "Info is a footnote under a rule; the hint is a torn masking-tape strip, the one tactile pastel."),
 ("Centred, symmetric composition", "Timer, transport row and captions all centred", "Left-aligned editorial grid: condensed title on a 2 dp ink rule, flush-left timer, play button first, time on a rule."),
 ("Flat type hierarchy", "22 sp titles, weight 700 on everything", "Bricolage Grotesque condensed (wdth 75) 800 at 34 sp, tracked caps section labels with run-out rules, mono only for measurements."),
 ("Stock M3 slider and switch", "Round thumb on a pill track; pill switch", "Faders with a 10-step scale and a rectangular cap with a centre line; square switch with an LED beside On."),
 ("Smooth level bar", "One rounded bar with a hatched end", "24-segment LED ladder; too-loud segments hatched and labelled."),
 ("Generic dark rounded panel", "28 dp black card for the live stage", "Faceplate: 6 dp corners, four screws, grille-cloth weave behind the live waveform."),
 ("Two loose buttons for A/B", "Separate rounded Original / Toned buttons", "One joined A/B selector in an ink frame, LED on the active side, like a footswitch box."),
 ("Glyphs and a lightning bolt as icons", "Arrow, double-arrow and triangle glyphs from the font; a lightning bolt for Toned", "Drawn SVG: patch-cable connector, range bar, chevron; Toned = speaker-cab icon, Original = hand-drawn squiggle."),
 ("Soft waveform", "Rounded bars, teardrop playhead", "Square bars, flat tape-head cap, waveform on a tape track between rules."),
 ("Dashed rounded Later boxes", "Dashed 16 dp outlines", "Plain text and dashed hairline rows; LATER printed, not boxed."),
]
def img(p): return f'<img src="data:image/png;base64,{base64.b64encode((D/p).read_bytes()).decode()}">'
SCREENS = [("s2-record", "Record"), ("s4-sound", "Sound"), ("s5-tone", "Tone")]
rows = ""
for theme in ("light", "dark"):
    cells = "".join(f'<figure><figcaption>{n} · v2 before</figcaption>{img(f"mockups-v2-bricolage-atkinson-{theme}-{s}.png")}</figure>'
                    f'<figure class="after"><figcaption>{n} · v3 after</figcaption>{img(f"mockups-v3-bricolage-atkinson-{theme}-{s}.png")}</figure>' for s, n in SCREENS)
    rows += f'<h2>{theme.capitalize()}</h2><div class="ba">{cells}</div>'
tl = "".join(f'<li><b>{i}. {a}</b><span class="was">{b}</span><span class="now">{c}</span></li>' for i, (a, b, c) in enumerate(TELLS, 1))
L, X = P.LIGHT, P.LIGHT_V3
def b64(p): return base64.b64encode((D / p).read_bytes()).decode()
ff = (f"@font-face{{font-family:'Bricolage Grotesque';src:url(data:font/ttf;base64,{b64('fonts/bricolagegrotesque/BricolageGrotesque[opsz,wdth,wght].ttf')});font-weight:200 800;font-stretch:75% 100%}}"
      f"@font-face{{font-family:'Atkinson Hyperlegible Next';src:url(data:font/ttf;base64,{b64('fonts/atkinsonhyperlegiblenext/AtkinsonHyperlegibleNext[wght].ttf')});font-weight:200 800}}")
css = f"""{ff}
body{{margin:0;background:{L['surface']};color:{L['onSurface']};font:15px/1.45 'Atkinson Hyperlegible Next';padding:48px 56px;width:2700px}}
h1{{font:800 64px/1 'Bricolage Grotesque';font-variation-settings:'wdth' 75;margin:0 0 6px;letter-spacing:-1px}}
.sub{{font-size:18px;color:{L['onSurfaceVariant']};border-bottom:3px solid {X['ruleStrong']};padding-bottom:18px;margin-bottom:22px}}
h2{{font:800 36px/1 'Bricolage Grotesque';font-variation-settings:'wdth' 75;margin:34px 0 14px;border-top:2px solid {X['ruleStrong']};padding-top:12px}}
ol{{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(3,1fr);gap:0 40px}}
li{{display:flex;flex-direction:column;border-bottom:1px solid {X['rule']};padding:10px 0}}
li b{{font-size:16px}}.was{{color:{L['onSurfaceVariant']};font-size:14px}}.was::before{{content:"v2  ";font-weight:700}}.now::before{{content:"v3  ";font-weight:700;color:{L['primary']}}}
.ba{{display:flex;gap:18px;align-items:flex-start}}
figure{{margin:0;width:420px}}figure img{{width:420px;display:block;border:1px solid {X['rule']}}}
figure.after img{{border:2px solid {X['ruleStrong']}}}
figure:nth-child(2n){{margin-right:26px}}
figcaption{{font:700 14px/20px 'Atkinson Hyperlegible Next';letter-spacing:1px;text-transform:uppercase;margin-bottom:6px}}
.after figcaption{{color:{L['primary']}}}
.foot{{margin-top:24px;font-size:14px;color:{L['onSurfaceVariant']}}}
"""
html = (f'<!doctype html><html><head><meta charset="utf-8"><style>{css}</style></head><body>'
        f'<h1>Riffinery V2 task · Part 1 · less template, more gear</h1>'
        f'<div class="sub">Pairing A (Bricolage Grotesque condensed + Atkinson Hyperlegible Next + Atkinson Hyperlegible Mono). Layouts and copy = wireframes v1.2. '
        f'Colours from src/palette_v3.py; contrast in contrast-v3.md (146 token pairs) and contrast-v3-rendered.md (every rendered text pair), 0 failing.</div>'
        f'<h2>Twelve tells and what replaces them</h2><ol>{tl}</ol>{rows}'
        f'<div class="foot">Teal and tangerine appear only as bars, icons and LEDs, never as text. 2026-11-19.</div></body></html>')
(D / "overview-v3-part1.html").write_text(html, encoding="utf-8"); print("ok")
