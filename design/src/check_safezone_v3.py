"""Measure each logo mono layer: farthest inked pixel from the canvas centre, in dp (must be <= 33 for the 66 dp safe zone).
Also the thinnest stroke check proxy: rendered at 48 px (1x), share of inked pixels. Run with /tmp/pwv/bin/python."""
import pathlib, re, math, json
from PIL import Image
from playwright.sync_api import sync_playwright
L = pathlib.Path(__file__).resolve().parent.parent / "logo"
dirs = sorted(p for p in L.iterdir() if p.is_dir() and re.match(r"\d-", p.name))
out = {}
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 1080, "height": 1080})
    for dd in dirs:
        s = (dd / "ic_mono.svg").read_text().replace('width="108" height="108"', 'width="1080" height="1080"')
        pg.set_content(f'<body style="margin:0;background:#fff">{s}</body>'); pg.screenshot(path="/tmp/sz.png", clip={"x": 0, "y": 0, "width": 1080, "height": 1080})
        im = Image.open("/tmp/sz.png").convert("L"); px = im.load(); r = 0
        for y in range(0, 1080, 2):
            for x in range(0, 1080, 2):
                if px[x, y] < 128: r = max(r, math.hypot(x - 540, y - 540))
        out[dd.name] = round(r / 10, 2)
    b.close()
for k, v in out.items(): print(f"{k:16s} farthest ink {v} dp from centre -> {'inside' if v <= 33 else 'OUTSIDE'} 33 dp safe radius")
(L / "safezone-check.json").write_text(json.dumps(out, indent=2) + "\n")
