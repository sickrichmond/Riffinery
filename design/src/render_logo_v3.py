"""Render the logo exploration. Run with /tmp/pwv/bin/python after python3 build_logo_v3.py.
1) each mono layer at 48 px (1x, circle mask, flat black on white) -> logo/<dir>/mono_48dp_circle.png (+ 4x nearest-neighbour zoom)
2) logo/overview-logo-v3.html -> ../overview-logo-v3.png, plus one PNG per direction and per comparison row."""
import pathlib, re
from PIL import Image
from playwright.sync_api import sync_playwright
d = pathlib.Path(__file__).resolve().parent.parent; L = d / "logo"
dirs = sorted(p for p in L.iterdir() if p.is_dir() and re.match(r"\d-", p.name))
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 48, "height": 48}, device_scale_factor=1)
    for dd in dirs:
        mono = (dd / "ic_mono.svg").read_text()
        inner = mono[mono.index(">") + 1:mono.rindex("</svg>")]
        html = ('<body style="margin:0;background:#fff"><svg xmlns="http://www.w3.org/2000/svg" viewBox="18 18 72 72" width="48" height="48">'
                '<defs><clipPath id="c"><circle cx="54" cy="54" r="36"/></clipPath></defs>'
                f'<g clip-path="url(#c)"><rect width="108" height="108" fill="#fff"/>{inner}</g>'
                '<circle cx="54" cy="54" r="35.6" fill="none" stroke="#bbb" stroke-width=".8"/></svg></body>')
        pg.set_content(html); pg.screenshot(path=str(dd / "mono_48dp_circle.png"), clip={"x": 0, "y": 0, "width": 48, "height": 48})
        Image.open(dd / "mono_48dp_circle.png").resize((192, 192), Image.NEAREST).save(dd / "mono_48dp_circle_x4.png")
    pg = b.new_page(viewport={"width": 2504, "height": 1000}, device_scale_factor=1)
    pg.goto((L / "overview-logo-v3.html").as_uri()); pg.wait_for_timeout(800)
    print(pg.evaluate("[...document.fonts].map(f=>f.family+':'+f.status)"))
    print("broken imgs:", pg.evaluate("[...document.images].filter(i=>!i.naturalWidth).map(i=>i.src)"))
    pg.screenshot(path=str(d / "overview-logo-v3.png"), full_page=True)
    for dd in dirs:
        n = dd.name.split("-")[0]
        pg.locator(f"#dir-{n}").screenshot(path=str(dd / "preview_masks_mono_wordmark.png"))
        pg.locator(f"#cmp-{n}").screenshot(path=str(dd / "compare_real_apps.png"))
    b.close()
print("ok")
