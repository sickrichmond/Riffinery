"""Render v5 screens (1x and 200 % font) to ../v5/mockups-v5-<screen>[-fs200].png, run the v4 layout checks, a knob sweep-room check and the rendered contrast audit.
Writes ../v5/render-checks-v5.json and ../contrast-v5-rendered.md."""
import json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from palette_v2 import ratio
import palette_v5 as P5
from playwright.sync_api import sync_playwright
D = pathlib.Path(__file__).resolve().parent.parent; V = D / "v5"
src4 = (pathlib.Path(__file__).resolve().parent / "render_mockups_v4.py").read_text()
CHECK = re.search(r'CHECK = r"""(.*?)"""', src4, re.S).group(1)
src_a = (pathlib.Path(__file__).resolve().parent / "audit_contrast_v4.py").read_text()
TXT = re.search(r'JS = r"""(.*?)"""', src_a, re.S).group(1)
KNOBS = r"""(id)=>{const s=document.getElementById(id),R=s.getBoundingClientRect();return [...s.querySelectorAll('.kc')].map(k=>{const r=k.querySelector('svg').getBoundingClientRect();
 return {name:k.getAttribute('aria-label'),cy:(r.top+r.bottom)/2-R.top,above:(r.top+r.bottom)/2-R.top,below:R.bottom-(r.top+r.bottom)/2}})}"""
SCR = ["record", "review", "sound", "tone"]
def hx(c): v = [int(float(x)) for x in re.findall(r"[\d.]+", c)[:3]]; return "#%02X%02X%02X" % tuple(v)
def main():
    import build_mockups_v5 as B5
    rep, rows = {}, []
    wave = {P5.SCHEME[k].upper(): k for k in ("waveOriginal", "waveToned", "secondary", "tertiary", "meterSafe")}
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--force-color-profile=srgb"])
        pg = b.new_page(viewport={"width": 1600, "height": 900}, device_scale_factor=2)
        for sc in (1, 2):
            pg.goto((V / f"mockups-v5-fs{sc}.html").as_uri()); pg.evaluate("document.fonts.ready")
            fonts = sorted(set(pg.evaluate("[...document.fonts].filter(f=>f.status==='loaded').map(f=>f.family)")))
            for s in SCR:
                sid = f"v5-{s}"; r = pg.evaluate(CHECK, sid); r["fonts"] = fonts; sfx = "" if sc == 1 else "-fs200"
                if s == "tone":
                    room = pg.evaluate(KNOBS, sid); r["knob_room"] = []
                    for k in room:
                        lo, hi, st, d, u = B5.B.PARAMS[k["name"]]; cur = B5.B.CUR[k["name"]]; dp = B5.DP_STEP[k["name"]]
                        up, down = (hi - cur) / st * dp, (cur - lo) / st * dp
                        r["knob_room"].append({**k, "need_up_dp": up, "need_down_dp": down, "full_sweep_dp": (hi - lo) / st * dp,
                                               "fits": k["above"] - 28 >= up and k["below"] - 22 >= down})
                pg.locator(f"#{sid}").screenshot(path=str(V / f"mockups-v5-{s}{sfx}.png")); rep[sid + sfx] = r
                for t in pg.evaluate(TXT, sid):
                    fg, bg = hx(t["fg"]), hx(t["bg"]); cr = ratio(fg, bg)
                    large = t["size"] >= 24 or (t["size"] >= 18.66 and t["w"] >= 700)
                    rows.append((s, sc, t["t"], fg, bg, round(cr, 2), 3.0 if large else 4.5, fg in wave))
            pg.locator(".wrap").screenshot(path=str(V / f"mockups-v5-fs{sc}-strip.png"))
        b.close()
    (V / "render-checks-v5.json").write_text(json.dumps(rep, indent=1))
    fails = [r for r in rows if r[5] < r[6]]; wv = [r for r in rows if r[7]]
    uniq = {}
    for r in rows: uniq.setdefault((r[3], r[4]), r)
    lm = [r for r in rows if r[2].startswith("Level-matched")]
    md = ["# v5 rendered contrast audit (src/render_mockups_v5.py)", "",
          f"Text nodes checked: {len(rows)} (4 screens × 1x/200 %). Distinct fg/bg pairs: {len(uniq)}. Failing: {len(fails)}. Text in teal/tangerine/meter colours: {len(wv)}.",
          f"\"Level-matched\" label: {', '.join(f'{r[3]} on {r[4]} = {r[5]}:1 ({'1x' if r[1]==1 else '200 %'})' for r in lm) or 'NOT FOUND'}.", "",
          "| screen | sample | fg | bg | ratio | need |", "|---|---|---|---|---|---|"]
    md += [f"| {r[0]} | {r[2].replace('|','/')} | {r[3]} | {r[4]} | {r[5]} | {r[6]} |" for r in sorted(uniq.values(), key=lambda r: r[5])]
    (D / "contrast-v5-rendered.md").write_text("\n".join(md) + "\n")
    for k, r in rep.items():
        bad = {a: r[a] for a in ("overflowX", "overlap", "clipped", "small") if r[a]}
        print(k, r["h"], "OVERFLOW-Y" if r["overflowY"] and "fs200" not in k else "", bad or "clean")
        for kr in r.get("knob_room", []): print("   knob", kr["name"], "up", kr["need_up_dp"], "/", round(kr["above"]), "down", kr["need_down_dp"], "/", round(kr["below"]), "fits" if kr["fits"] else "NO ROOM")
    lo = min(uniq.values(), key=lambda r: r[5])
    print("nodes", len(rows), "fails", len(fails), "wave-text", len(wv), "lowest", lo, "LM", [(r[3], r[4], r[5]) for r in lm], rep["v5-record"]["fonts"])
main()
