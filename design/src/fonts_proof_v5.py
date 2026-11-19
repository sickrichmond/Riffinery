"""Font proof for every v5.1 page: the platform fonts Chrome actually used to draw each page's text (CDP CSS.getPlatformFontsForNode on every
element, glyph counts summed by family) plus the @font-face families declared. -> ../v5/fonts-rendered-sheets-v5.json. Exits non-zero if any
page draws text in a font other than Archivo or DSEG7 Classic."""
import json, pathlib, sys
from playwright.sync_api import sync_playwright
D = pathlib.Path(__file__).resolve().parent.parent
PAGES = ["v5/mockups-v5-fs1.html", "v5/mockups-v5-fs2.html", "v5/overview-v5.html", "v5/compare-v4-v5.html", "v5/knob-spec-v5.html", "brand-v5.html",
         "logo/5-half-print/v5/logo-sheet-v5.html"]
OK = ("Archivo", "DSEG7")
out, bad = {}, []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"]); pg = b.new_page(viewport={"width": 1600, "height": 900})
    for f in PAGES:
        pg.goto((D / f).as_uri()); pg.evaluate("document.fonts.ready")
        cdp = pg.context.new_cdp_session(pg); cdp.send("DOM.enable"); cdp.send("CSS.enable")
        root = cdp.send("DOM.getDocument", {"depth": -1})["root"]["nodeId"]; used = {}
        for n in cdp.send("DOM.querySelectorAll", {"nodeId": root, "selector": "body, body *"})["nodeIds"]:
            for ft in cdp.send("CSS.getPlatformFontsForNode", {"nodeId": n})["fonts"]:
                used[ft["familyName"]] = used.get(ft["familyName"], 0) + ft["glyphCount"]
        cdp.detach()
        out[f] = {"declared": sorted(set(pg.evaluate("[...document.fonts].map(f=>f.family)"))), "drawn_glyphs_by_font": used}
        bad += [(f, k) for k in used if not k.startswith(OK)]
    b.close()
(D / "v5/fonts-rendered-sheets-v5.json").write_text(json.dumps(out, indent=1))
for f, r in out.items(): print(f, r["declared"], r["drawn_glyphs_by_font"])
if bad: sys.exit(f"FAIL other fonts drawn: {bad}")
print("only Archivo + DSEG7 drawn on every page")
