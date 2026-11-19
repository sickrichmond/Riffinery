"""Task V3 step 1: reference board. Writes ../refs/README.md and ../refs/board-v4.html; render with render_refboard_v4.py.
Images were downloaded 2026-11-19 (Europe/Rome) into refs/apps (App Store screenshots via the iTunes lookup API) and refs/hw (Wikimedia Commons and makers' sites)."""
import json, pathlib, base64, io
from PIL import Image
D = pathlib.Path(__file__).resolve().parent.parent; R = D / "refs"
apps = json.loads((R / "apps/apps.json").read_text()); com = json.loads((R / "hw/commons.json").read_text())
MAKER = {
 "strymon-timeline": ("Strymon TimeLine (product photo)", "https://www.strymon.net/product/timeline/", "© Strymon, product page og:image", "strymon-timeline.jpg"),
 "chase-bliss-mood": ("Chase Bliss MOOD (product photo)", "https://www.chasebliss.com/mood", "© Chase Bliss, product page og:image", "chase-bliss-mood.jpg"),
 "quad-cortex": ("Neural DSP Quad Cortex (product image)", "https://neuraldsp.com/quad-cortex", "© Neural DSP, product page og:image", "quad-cortex.png"),
}
# (key, group, kind, title, take, avoid, image)
E = [
 ("moises", "Apps · model", "app", "Moises", "The one job (the stem faders) fills the screen and the transport is pinned at the bottom. You never hunt for it.", "The generic dark list chrome around it.", "moises-2.jpg"),
 ("guitartuna", "Apps · model", "app", "GuitarTuna", "One huge readout you can read a metre away, and colour that appears only when you're in tune. This is the bar for Record.", "The photoreal headstock render.", "guitartuna-3.jpg"),
 ("koala-sampler", "Apps · model", "app", "Koala Sampler", "Flat colour blocks as pads with chunky type. It feels like an instrument, not a form.", "16+ equal-weight buttons fighting on one screen.", "koala-sampler-1.jpg"),
 ("bandlab", "Apps · model", "app", "BandLab", "Confident big type, a colour per track, and a record button that's always one tap away.", "Purple gradients in marketing and social-feed clutter.", "bandlab-2.jpg"),
 ("ableton-note", "Apps · model", "app", "Ableton Note", "A strict grid of flat cells and tiny labels, where colour means state rather than decoration.", "Nothing explains itself to a first-timer.", "ableton-note-1.jpg"),
 ("endlesss", "Apps", "app", "Endlesss", "A signature colour field and a loud typographic identity you'd know from across the room.", "Neon gradients and the glossy phone-mockup look.", "endlesss-2.jpg"),
 ("cortex-cloud", "Apps · chain", "app", "Neural DSP Cortex Cloud (Quad Cortex chain)", "The signal chain drawn as a row of blocks on a grid. That's our Input gain → Drive → Speaker → EQ → Output guard.", "Dark-on-dark labels at low contrast.", "cortex-cloud-3.jpg"),
 ("tonebridge", "Apps · warning", "app", "Tonebridge", "Song-named presets make a tone findable.", "Photoreal pedal skins and an endless preset catalogue. It reads as a toy.", "tonebridge-1.jpg"),
 ("deplike", "Apps · warning", "app", "iRig Guitar Amp & FX · Deplike", "Instant playability.", "A wall of skeuomorphic amps and \"15 real tube amps\" counting as the pitch.", "deplike-2.jpg"),
 ("spark", "Apps · warning", "app", "Positive Grid Spark", "Chord names in big readable type.", "Red-gradient hero shots and \"Smart Jam\" AI-magic copy.", "spark-1.jpg"),
 ("strymon-timeline", "Hardware", "maker", "", "Few controls, tiny dense specific labels, a 7-segment readout as the only screen, and one LED colour.", "", None),
 ("chase-bliss-mood", "Hardware", "maker", "", "The enclosure is the colour: flat bold blocks, labels set small and exact, nothing decorative.", "", None),
 ("boss-ds1", "Hardware", "commons", "Boss DS-1", "One colour field and one block of type, with the switch taking half the body. Readable from standing height.", "", None),
 ("boss-pedals", "Hardware", "commons", "Boss pedal wall", "Colour codes function across an identical layout, so the system scales.", "", None),
 ("op-1", "Hardware", "commons", "Teenage Engineering OP-1", "A strict grid on white, four accent colours mapped to four encoders, and the screen does the drawing.", "", None),
 ("op-z", "Hardware", "commons", "Teenage Engineering OP-Z", "No screen at all: tiny numerals and caps on a grid, every key the same size.", "", None),
 ("digitakt", "Hardware", "commons", "Elektron Digitakt II", "A row of identical keys with tiny caps labels, and one accent per state.", "", None),
 ("octatrack", "Hardware", "commons", "Elektron Octatrack MKII", "Hierarchy by position, not decoration. Dense but calm.", "", None),
 ("quad-cortex", "Hardware", "maker", "", "Footswitch grid with each block's name on the screen above. The chain is the interface.", "", None),
 ("vox-ac30", "Hardware", "commons", "Vox AC30 control panel", "Controls read left to right like signal flow, with engraved labels and no ornament.", "", None),
 ("jcard", "Print", "commons", "ORWO K60 cassette J-card", "Flat colour bands, a huge product numeral (K60) and tiny technical text.", "", None),
 ("setlist", "Print", "commons", "Dexys set list, 2023", "Made under pressure to be read from the floor: a list, big marker, no decoration.", "", None),
 ("gig-poster", "Print", "commons", "Radiohead gig poster", "Crude hand lettering and one spot colour. It feels alive, not assembled.", "", None),
 ("blue-train", "Print", "commons", "Blue Note 1577, Blue Train (Reid Miles / Francis Wolff)", "A hard-cropped duotone photo, type set tight, and the catalogue number as a design element.", "", None),
 ("somethin-else", "Print", "commons", "Blue Note 1595, Somethin' Else", "Type only: a stacked list in alternating colours with huge size contrast.", "", None),
 ("mb-der-film", "Print", "commons", "Josef Müller-Brockmann, Der Film", "Giant words bleed off the edge while the small text sits on a strict grid.", "", None),
 ("mb-musica-viva", "Print", "commons", "Josef Müller-Brockmann, Musica Viva", "Rhythm drawn as a grid of marks, with a narrow column of small text.", "", None),
]
OUT = ["Gradient cards", "Sparkle / “magic” icons", "Centred hero + one big friendly button", "Copy like “Transform your sound”", "Stock Material layout (top app bar, card stack, rounded sheet)", "Fake amp skins / photoreal hardware"]

def thumb(p, w=420, h=420):
    im = Image.open(p).convert("RGB"); im.thumbnail((w, h)); b = io.BytesIO(); im.save(b, "JPEG", quality=82)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()

cards, md = [], []
for k, grp, kind, title, take, avoid, img in E:
    if kind == "app":
        a = apps[k]; path = R / "apps" / img; src = f'{a["url"]} (App Store screenshot, app updated {a["version_date"]}, {a["rating"]:.1f}★ from {a["ratings"]:,} ratings, fetched 2026-11-19)'
        credit = f'App Store · {a["name"]} · {a["seller"]}'; title = title or a["name"]; rel = f"apps/{img}"
    elif kind == "maker":
        t, url, cr, f = MAKER[k]; path = R / "hw" / f; src = url; credit = cr; title = title or t; rel = f"hw/{f}"
    else:
        c = com[k]; path = R / "hw" / c["file"]; src = c["page"]; credit = f'Wikimedia Commons · {c["author"][:60]} · {c["licence"]}'; rel = f"hw/{c['file']}"
    tall = kind == "app"
    cards.append(f'<figure class="{"app" if tall else "obj"} {grp.split(" ")[0].lower()}"><div class="im"><img src="{thumb(path, 300 if tall else 420, 560 if tall else 300)}"></div>'
                 f'<figcaption><span class="g">{grp}</span><b>{title}</b><span class="t"><i>Take</i> {take}</span>'
                 + (f'<span class="a"><i>Avoid</i> {avoid}</span>' if avoid else "") + f'<span class="c">{credit}</span></figcaption></figure>')
    md.append(f"| `{rel}` | {grp} | {title} | {take} | {avoid or '–'} | {src} | {credit} |")

(R / "README.md").write_text(
 "# Riffinery reference board (task V3, step 1) · INTERNAL REFERENCE ONLY\n\n"
 "These images belong to their owners (app makers, hardware makers, photographers, designers). They are here **only** as internal design reference for the Riffinery team. "
 "Nothing is copied, traced or shipped, and none of it may appear in the app, the store listing or any public material. Wikimedia Commons items keep their stated licence and author. "
 "App screenshots are the publishers' own App Store artwork (fetched with the public iTunes lookup API). Maker photos are the og:image on each product page. Everything was downloaded on 2026-11-19 (Europe/Rome).\n\n"
 "Board: `board-v4.png` (built by `../src/build_refboard_v4.py` + `render_refboard_v4.py`).\n\n"
 f"**{sum(1 for e in E if e[2]=='app')} shipping apps** (models, plus 3 warnings), {sum(1 for e in E if e[1]=='Hardware')} hardware, {sum(1 for e in E if e[1]=='Print')} print, {len(E)} in total.\n\n"
 "| File | Group | Reference | What we take (what generic AI app UI never does) | What we avoid | Source | Credit / licence |\n|---|---|---|---|---|---|---|\n" + "\n".join(md) +
 "\n\n## Explicitly out\n" + "\n".join(f"- {o}" for o in OUT) + "\n")

css = """
@font-face{font-family:'BG';src:url(data:font/ttf;base64,%s);font-weight:200 800;font-stretch:75%% 100%%}
@font-face{font-family:'AH';src:url(data:font/ttf;base64,%s);font-weight:200 800}
body{margin:0;background:#F4EFE6;color:#1B1714;font:13px/1.35 'AH';padding:40px 44px;width:2600px}
h1{white-space:nowrap;font:800 88px/0.9 'BG';font-variation-settings:'wdth' 75;margin:0;letter-spacing:-2px}
.sub{display:flex;gap:40px;align-items:flex-end;border-bottom:4px solid #1B1714;padding-bottom:14px;margin-bottom:18px}
.sub p{margin:0;max-width:900px;font-size:15px}
.out{background:#1B1714;color:#F4EFE6;padding:10px 16px;font-size:13px;max-width:1000px}.out b{color:#FF6A4D;letter-spacing:1px}
.grid{display:grid;grid-template-columns:repeat(10,1fr);gap:18px 16px;align-items:start}
figure{margin:0}.im{background:#E6DED1;display:flex;align-items:center;justify-content:center}
figure.app .im{height:430px}figure.obj .im{height:200px}
figure img{max-width:100%%;max-height:100%%;display:block}
figcaption{display:flex;flex-direction:column;gap:3px;padding-top:6px;border-top:2px solid #1B1714;margin-top:6px}
.g{font-size:10px;letter-spacing:1.4px;text-transform:uppercase;color:#6B5F55}
figcaption b{font:800 19px/1 'BG';font-variation-settings:'wdth' 75}
i{font-style:normal;font-weight:700;font-size:10px;letter-spacing:1px;text-transform:uppercase;margin-right:4px}
.t i{color:#0B6B4F}.a i{color:#B3261E}.c{font-size:10px;color:#6B5F55}
figure.apps .g{color:#1B1714}
.sect{grid-column:1/-1;font:800 34px/1 'BG';font-variation-settings:'wdth' 75;margin-top:10px;border-top:1px solid #1B1714;padding-top:8px}
"""
b64 = lambda p: base64.b64encode((D / p).read_bytes()).decode()
css = css % (b64("fonts/bricolagegrotesque/BricolageGrotesque[opsz,wdth,wght].ttf"), b64("fonts/atkinsonhyperlegiblenext/AtkinsonHyperlegibleNext[wght].ttf"))
n_app = sum(1 for e in E if e[2] == "app")
html = (f"<!doctype html><html><head><meta charset='utf-8'><style>{css}</style></head><body>"
        f"<div class='sub'><h1>Riffinery · reference board v4</h1><p>{len(E)} references: {n_app} shipping apps (real App Store screenshots), plus hardware and print. "
        "For each one: what it does that generic AI app UI never does, and what we avoid. Internal reference only; nothing is copied. Sources in refs/README.md.</p>"
        "<div class='out'><b>OUT</b> · " + " · ".join(OUT) + "</div></div>"
        "<div class='grid'><div class='sect'>Apps people actually use</div>" + "".join(cards[:n_app]) +
        "<div class='sect'>Hardware</div>" + "".join(cards[n_app:n_app+10]) + "<div class='sect'>Print</div>" + "".join(cards[n_app+10:]) + "</div></body></html>")
(R / "board-v4.html").write_text(html, encoding="utf-8"); print("ok", len(E), n_app)
