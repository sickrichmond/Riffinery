"""Half Print fix (v4): the two sketched outline bars almost touched (about 0-1 dp between their ink edges, invisible at 48 dp in mono).
New layout pre-mirror, centred on x=54: sketch ink 9.9 dp wide (open counter about 3 dp), sketch-sketch gap 6.5 dp, sketch-solid gap 5 dp, solid bars 6.5 dp with 3.5 dp gaps; stroke 4.8 -> 3.4.
Writes logo/5-half-print/*_v2.svg + PNGs and logo/half-print-fix-v4.png. Measures the gap (empty pixel columns) on the rendered mono layer at 48 px 1x and 3x."""
import base64, json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build_logo_v3 as Lg
import palette_v3 as P
from playwright.sync_api import sync_playwright
from PIL import Image
D = Lg.D; HP = D / "logo/5-half-print"
OLD = [[(26.2, 45.6), (29.6, 43.2), (33.8, 44.8), (32.6, 50.5), (34.2, 58.2), (33.4, 64.6), (29.0, 66.2), (25.2, 63.8), (26.4, 57.0), (24.6, 50.8)],
       [(39.6, 37.8), (43.4, 36.4), (46.8, 38.6), (45.2, 46.0), (46.9, 55.4), (45.6, 64.0), (46.6, 70.2), (42.2, 72.4), (38.6, 70.0), (39.8, 61.6), (38.2, 52.8), (39.4, 44.6)]]
SW = 3.4
def remap(pts, lo, hi):
    a, b = min(x for x, _ in pts), max(x for x, _ in pts)
    return [(lo + (x - a) * (hi - lo) / (b - a), y) for x, y in pts]
def m_print_v2():
    sketch = [remap(OLD[0], 26.8, 33.3), remap(OLD[1], 43.2, 49.7)]
    out = "".join(f'<path d="{Lg.pts_path(b, close=True)}" fill="none" stroke="currentColor" stroke-width="{SW}" stroke-linejoin="round"/>' for b in sketch)
    solid = [(56.4, 29, 6.5), (66.4, 36, 6.5), (76.4, 44.5, 6.5)]
    out += "".join(f'<rect x="{x}" y="{y}" width="{w}" height="{2 * (54 - y)}" fill="currentColor"/>' for x, y, w in solid)
    return f'<g transform="translate(108 0) scale(-1 1)">{out}</g>'
OLD_MARK, NEW_MARK = Lg.m_print(), m_print_v2()
BG, FG = P.LIGHT["primaryContainer"], P.LIGHT["primary"]

def write_files():
    m = NEW_MARK
    (HP / "ic_bg_v2.svg").write_text(Lg.svg(f'<rect width="108" height="108" fill="{BG}"/>'))
    (HP / "ic_fg_v2.svg").write_text(Lg.svg(m.replace("currentColor", FG)))
    (HP / "ic_mono_v2.svg").write_text(Lg.svg(m.replace("currentColor", "#000000")))
    (HP / "adaptive_preview_v2.svg").write_text(Lg.svg(f'<rect width="108" height="108" fill="{BG}"/><circle cx="54" cy="54" r="33" fill="none" stroke="#00000055" stroke-width="0.5" stroke-dasharray="2 2"/>'
        f'<rect x="18" y="18" width="72" height="72" fill="none" stroke="#00000033" stroke-width="0.5"/><g style="color:{FG}">{m}</g>'))
    (HP / "wordmark_light_v2.svg").write_text(Lg.wordmark(m, P.LIGHT["onSurface"], P.LIGHT["surface"], "wl5v2"))
    (HP / "wordmark_dark_v2.svg").write_text(Lg.wordmark(m, P.DARK["onSurface"], P.DARK["surface"], "wd5v2"))

def mono_html(mark, px): return f"<html><body style='margin:0;background:#fff'>{Lg.icon(mark, '#FFFFFF', '#000000', 'circle', px, 'm')}</body></html>"
def gap_cols(png, thr=160):
    """Per row, find dark runs; between the 4th and 5th dark run from the left (mirrored order: solid,solid,solid,sketch2 outline L/R...) is messy,
    so instead: in the right half (sketch side), count the widest fully-empty column band between the two outline bars, rows limited to where both exist."""
    im = Image.open(png).convert("L"); W, H = im.size; px = im.load()
    cols = [sum(1 for y in range(H) if px[x, y] < thr) for x in range(W)]
    # sketch bars occupy roughly x in (56..86)/108 canvas -> viewport (18..90): fraction (56-18)/72 .. (86-18)/72
    a, b = int(W * (56 - 18) / 72), int(math.ceil(W * (86 - 18) / 72))
    seg = cols[a:b]; runs, cur = [], 0
    # find empty runs strictly between two inked runs
    inked = [c > 0 for c in seg]; first = inked.index(True); last = len(inked) - 1 - inked[::-1].index(True)
    for c in inked[first:last + 1]:
        if not c: cur += 1
        else:
            if cur: runs.append(cur); cur = 0
    return max(runs) if runs else 0, cols[a:b]
def ink_extent(mark):
    """Farthest ink from centre, computed from a 4x raster of the mono layer on the full 108 canvas."""
    return None

def main():
    write_files(); res = {}
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        for tag, mark in (("before", OLD_MARK), ("after", NEW_MARK)):
            for dpr in (1, 3):
                pg = b.new_page(viewport={"width": 48, "height": 48}, device_scale_factor=dpr); pg.set_content(mono_html(mark, 48))
                f = f"/tmp/hp_{tag}_{dpr}.png"; pg.screenshot(path=f); pg.close()
                g, _ = gap_cols(f); res[f"{tag}_48dp_{dpr}x_gap_px"] = g
            # farthest ink from centre on the full 108 canvas at 10 px/dp
            pg = b.new_page(viewport={"width": 1080, "height": 1080})
            pg.set_content(f"<html><body style='margin:0'>{Lg.svg(mark.replace('currentColor', '#000'), w=1080, h=1080)}</body></html>"); f = f"/tmp/hp_{tag}_full.png"; pg.screenshot(path=f); pg.close()
            im = Image.open(f).convert("L"); px = im.load(); far = 0
            for y in range(0, 1080, 2):
                for x in range(0, 1080, 2):
                    if px[x, y] < 128: far = max(far, math.hypot(x / 10 - 54, y / 10 - 54))
            res[f"{tag}_farthest_ink_dp"] = round(far, 2)
            # gap in dp on the full canvas (min over rows of the empty run between the two outline bars)
            res[f"{tag}_gap_dp_cols"] = gap_cols(f.replace("_full", "_full"))[0] / 10 if False else None
        # mono 48 px files for v2
        pg = b.new_page(viewport={"width": 48, "height": 48}); pg.set_content(mono_html(NEW_MARK, 48)); pg.screenshot(path=str(HP / "mono_48dp_circle_v2.png")); pg.close()
        Image.open(HP / "mono_48dp_circle_v2.png").resize((192, 192), Image.NEAREST).save(HP / "mono_48dp_circle_v2_x4.png")
        Image.open("/tmp/hp_before_1.png").resize((192, 192), Image.NEAREST).save("/tmp/hp_before_x4.png")
        def b64(pth): return base64.b64encode(pathlib.Path(pth).read_bytes()).decode()
        faces = "".join(f"@font-face{{font-family:'{n}';src:url(data:font/ttf;base64,{base64.b64encode((D / pth).read_bytes()).decode()})}}" for n, pth in
                        (("BSD", "fonts/bigshouldersdisplay/BigShouldersDisplay[wght].ttf"), ("AHN", "fonts/atkinsonhyperlegiblenext/AtkinsonHyperlegibleNext[wght].ttf")))
        THEMED = Lg.THEMED
        def row(tag, mark, x4, wl, wd, uid):
            masks = "".join(f'<div class="c">{Lg.icon(mark, BG, FG, mk, 112, f"{uid}{mk}")}<span>{mk}</span></div>' for mk in Lg.MASKS)
            th = "".join(f'<div class="c">{Lg.icon(mark, tb, tf, "circle", 48, f"{uid}t{i}")}<span>{lab} 48</span></div>' for i, (lab, tb, tf) in enumerate(THEMED))
            return (f'<div class="r"><h2>{tag}</h2><div class="g">{masks}{th}<div class="c"><img src="data:image/png;base64,{b64(x4)}" width="144" style="image-rendering:pixelated;border:1px solid #ccc"><span>mono 48 px, 1x, zoomed</span></div>'
                    f'<div class="c"><img src="data:image/svg+xml;base64,{base64.b64encode(wl.encode()).decode()}" height="72"><img src="data:image/svg+xml;base64,{base64.b64encode(wd.encode()).decode()}" height="72"><span>wordmark</span></div></div></div>')
        wl0 = (HP / "wordmark_light.svg").read_text(); wd0 = (HP / "wordmark_dark.svg").read_text()
        html = (f"<html><head><meta charset='utf-8'><style>{faces}body{{margin:0;padding:28px 32px;background:#F4EFE9;font-family:AHN;color:#1B1714;width:1420px}}h1{{font:900 52px/0.9 BSD;margin:0 0 6px;text-transform:uppercase}}"
                "h2{font:900 30px/1 BSD;margin:0 0 10px;text-transform:uppercase}.r{border-top:3px solid #1B1714;padding:14px 0 18px}.g{display:flex;gap:22px;align-items:flex-end;flex-wrap:wrap}"
                ".c{display:flex;flex-direction:column;gap:6px;align-items:center;font-size:13px}p{font-size:16px;max-width:1300px;line-height:1.4}</style></head><body>"
                f"<h1>Half Print · gap fix</h1><p>The last two outlined bars now sit apart: ink-to-ink gap between them widened from about 0–1 dp to 6.5 dp on the 108 dp canvas (outline stroke 4.8 → 3.4 dp so each outline keeps an open counter, solid bars 8 → 6.5 dp, everything re-spaced around the centre). "
                f"Measured on the rendered mono layer at 48 px: widest clear column band between the two outline bars {res['before_48dp_1x_gap_px']} px → {res['after_48dp_1x_gap_px']} px at 1x, {res['before_48dp_3x_gap_px']} px → {res['after_48dp_3x_gap_px']} px at 3x (xxhdpi). "
                f"Farthest ink from centre {res['before_farthest_ink_dp']} → {res['after_farthest_ink_dp']} dp (limit 33).</p>"
                + row("Before (v1)", OLD_MARK, "/tmp/hp_before_x4.png", wl0, wd0, "b") + row("After (v2)", NEW_MARK, str(HP / "mono_48dp_circle_v2_x4.png"), (HP / "wordmark_light_v2.svg").read_text(), (HP / "wordmark_dark_v2.svg").read_text(), "a")
                + "</body></html>")
        (D / "logo/half-print-fix-v4.html").write_text(html)
        pg = b.new_page(viewport={"width": 1484, "height": 800}, device_scale_factor=2); pg.goto((D / "logo/half-print-fix-v4.html").as_uri()); pg.evaluate("document.fonts.ready")
        pg.screenshot(path=str(D / "logo/half-print-fix-v4.png"), full_page=True)
        # masks + mono + wordmark sheet for v2 alone
        pg.set_content(html.replace(row("Before (v1)", OLD_MARK, "/tmp/hp_before_x4.png", wl0, wd0, "b"), "")); pg.evaluate("document.fonts.ready")
        pg.screenshot(path=str(HP / "preview_masks_mono_wordmark_v2.png"), full_page=True); b.close()
    res = {k: v for k, v in res.items() if v is not None}
    (HP / "fix-v4.json").write_text(json.dumps(res, indent=1)); print(res)
main()
