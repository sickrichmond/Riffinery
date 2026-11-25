"""Before/after for the Apple-style bars: circular pill rx 3.25 vs current squircle paths. Writes logo/5-half-print/v5/compare-apple-bars.png."""
import subprocess, base64, io, pathlib
from playwright.sync_api import sync_playwright
from PIL import Image
OUT = pathlib.Path(__file__).resolve().parent.parent / "logo/5-half-print/v5"
after = (OUT / "ic_launcher_foreground.svg").read_text()
before = subprocess.check_output(["git", "-C", str(OUT), "show", "ff9e2a4:design/logo/5-half-print/v5/ic_launcher_foreground.svg"], text=True).replace('rx="2" ry="2"', 'rx="3.25" ry="3.25"')
def inner(s): return s.split(">", 1)[1].rsplit("</svg>", 1)[0]
def svg(s, vb, w, h): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="{w}" height="{h}"><rect x="0" y="0" width="108" height="108" fill="#A3164D"/>{inner(s)}</svg>'
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    x4 = {}
    for k, s in (("before", before), ("after", after)):
        pg = b.new_page(viewport={"width": 48, "height": 48}); pg.set_content(f"<html><body style='margin:0'>{svg(s,'18 18 72 72',48,48)}</body></html>")
        im = Image.open(io.BytesIO(pg.screenshot())).resize((192, 192), Image.NEAREST); pg.close()
        buf = io.BytesIO(); im.save(buf, "PNG"); x4[k] = base64.b64encode(buf.getvalue()).decode()
    col = lambda k, s, t: (f'<div class=c><h2>{t}</h2>{svg(s,"18 18 72 72",512,512)}<div class=cap>Play Store 512 px</div>'
        f'<div class=sm>{svg(s,"18 18 72 72",48,48)}<img src="data:image/png;base64,{x4[k]}" width=192 height=192></div><div class=cap>48 dp at 1× and 4× (pixels, not smoothed)</div>'
        f'{svg(s,"28 26 27 18",360,240)}<div class=cap>Bar tops, zoomed</div></div>')
    html = (f"<html><head><style>body{{margin:0;padding:48px;background:#DCE9FF;color:#0E1420;font-family:Archivo,sans-serif}}h1{{font-size:34px;margin:0 0 28px}}h2{{font-size:24px;margin:0 0 12px}}"
            f".row{{display:flex;gap:56px}}.cap{{font-size:17px;margin:8px 0 22px}}.sm{{display:flex;gap:24px;align-items:flex-end}}</style></head><body>"
            f"<h1>Half Print bars: circular pill (rx 3.25) vs Apple-style continuous ends</h1><div class=row>{col('before',before,'Before: circular pill, rx 3.25')}{col('after',after,'After: Apple-style, continuous curvature')}</div></body></html>")
    pg = b.new_page(viewport={"width": 1180, "height": 800}); pg.set_content(html); pg.screenshot(path=str(OUT / "compare-apple-bars.png"), full_page=True); b.close()
print(OUT / "compare-apple-bars.png", Image.open(OUT / "compare-apple-bars.png").size)
