"""Render ../refs/board-v4.html -> ../refs/board-v4.png. Run with /tmp/pwv/bin/python."""
import pathlib
from playwright.sync_api import sync_playwright
R = pathlib.Path(__file__).resolve().parent.parent / "refs"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 2688, "height": 1000}); pg.goto((R / "board-v4.html").as_uri()); pg.wait_for_timeout(600)
    print([f.family + ":" + f.status for f in []], pg.evaluate("[...document.fonts].map(f=>f.family+':'+f.status)"))
    pg.screenshot(path=str(R / "board-v4.png"), full_page=True); b.close()
