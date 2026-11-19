"""Render overview-v3-part1.html -> overview-v3-part1.png. Run with /tmp/pwv/bin/python."""
import pathlib
from playwright.sync_api import sync_playwright
d = pathlib.Path(__file__).resolve().parent.parent
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 2812, "height": 1000}, device_scale_factor=1)
    pg.goto((d / "overview-v3-part1.html").as_uri()); pg.wait_for_timeout(800)
    print(pg.evaluate("[...document.fonts].map(f=>f.family+':'+f.status)"))
    pg.screenshot(path=str(d / "overview-v3-part1.png"), full_page=True); b.close()
