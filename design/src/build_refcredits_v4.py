"""Text-only credits version of the v4 reference board (no third-party images), safe to keep in git.
Reads ../refs/README.md (the table of references) and renders ../refs/board-v4-credits.png."""
import html, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build_mockups_v4 as B
from playwright.sync_api import sync_playwright
D = pathlib.Path(__file__).resolve().parent.parent; R = D / "refs"
md = (R / "README.md").read_text(encoding="utf-8")
rows = [l for l in md.splitlines() if l.startswith("| `")]
def cells(l): return [c.strip() for c in l.strip().strip("|").split(" | ")]
def link(t): return re.sub(r"(https?://\S+)", lambda m: f'<span class="u">{m.group(1)}</span>', html.escape(t))
out = []
for l in rows:
    c = cells(l)
    if len(c) < 7: continue
    f, grp, ref, take, avoid, src, cred = c[:7]
    out.append(f"<tr><td class='g'>{html.escape(grp)}</td><td class='r'>{html.escape(ref)}</td><td>{html.escape(take)}</td><td>{html.escape(avoid)}</td><td class='s'>{link(src)}<br><i>{html.escape(cred)}</i></td></tr>")
out_list = ""
m = re.search(r"\n## [^\n]*out[^\n]*\n(.*?)(\n## |\Z)", md, re.S | re.I)
if m: out_list = "<h2>Explicitly out</h2><ul>" + "".join(f"<li>{html.escape(x.lstrip('- ').strip())}</li>" for x in m.group(1).splitlines() if x.strip().startswith("-")) + "</ul>"
page = f"""<!doctype html><html><head><meta charset="utf-8"><style>{B.faces()}
body{{margin:0;width:1800px;background:#F4EFE9;color:#1B1714;font-family:'Atkinson Hyperlegible Next'}}.pg{{padding:36px 40px}}
h1{{font:900 60px/0.9 'Big Shoulders Display';text-transform:uppercase;margin:0}}h2{{font:900 30px/1 'Big Shoulders Display';text-transform:uppercase;margin:22px 0 6px}}
p{{font-size:16px;line-height:1.4;max-width:1500px}}table{{border-collapse:collapse;width:100%;font-size:13px;line-height:1.35}}
th,td{{text-align:left;vertical-align:top;border-top:1px solid #1B1714;padding:7px 12px 7px 0}}th{{font-size:11px;letter-spacing:1.2px;text-transform:uppercase}}
.g{{width:120px;font-weight:700}}.r{{width:170px;font-weight:700;font-size:15px}}.s{{width:420px;font-size:11.5px;color:#4A423C;word-break:break-all}}.u{{text-decoration:underline}}
li{{font-size:15px;line-height:1.4}}</style></head><body><div class="pg"><h1>Riffinery v4 · reference board, credits only</h1>
<p>This text-only version of <b>refs/board-v4.png</b> is for git. The board itself and every image on it (App Store screenshots, maker photos, Wikimedia Commons photos) stay local and out of git, because they are other people's work. Use: internal design reference only. Sources were fetched 2026-11-19.</p>
<table><tr><th>Group</th><th>Reference</th><th>What we take</th><th>What we avoid</th><th>Source · credit</th></tr>{''.join(out)}</table>{out_list}</div></body></html>"""
(R / "board-v4-credits.html").write_text(page, encoding="utf-8")
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"]); pg = b.new_page(viewport={"width": 1800, "height": 900})
    pg.goto((R / "board-v4-credits.html").as_uri()); pg.evaluate("document.fonts.ready"); pg.screenshot(path=str(R / "board-v4-credits.png"), full_page=True); b.close()
print(len(out), "rows; OUT list:", bool(out_list))
