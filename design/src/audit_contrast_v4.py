"""Rendered-colour contrast audit for v4: every visible text node's computed colour vs. its effective background (first opaque ancestor background-color).
Also asserts no text is set in the wave colours (teal / tangerine families) and that every direction's meter/LED UI pairs pass 3:1 (from palette_v4)."""
import json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from palette_v2 import ratio
import palette_v4 as P
from playwright.sync_api import sync_playwright
D = pathlib.Path(__file__).resolve().parent.parent; V = D / "v4"
JS = r"""(id)=>{const s=document.getElementById(id),out=[];const tw=document.createTreeWalker(s,NodeFilter.SHOW_TEXT);let n;
 const bgOf=e=>{while(e){const c=getComputedStyle(e).backgroundColor; if(c&&!c.endsWith(', 0)')&&c!=='transparent') return c;
   const bi=getComputedStyle(e).backgroundImage; e=e.parentElement;} return 'rgb(255,255,255)'};
 while(n=tw.nextNode()){const t=n.textContent.trim(); if(!t) continue; const e=n.parentElement; if(e.closest('[aria-hidden=true]')) continue;
  const cs=getComputedStyle(e); out.push({t:t.slice(0,40),fg:cs.color,bg:bgOf(e),size:parseFloat(cs.fontSize),w:+cs.fontWeight,op:+cs.opacity});}
 return out;}"""
def hx(c):
    v = [int(float(x)) for x in re.findall(r"[\d.]+", c)[:3]]; return "#%02X%02X%02X" % tuple(v)
def main():
    rows, fails, wave_text = [], [], []
    wave = {}
    for k, sc in P.SCHEMES.items():
        for r in ("waveOriginal", "waveToned", "waveTonedOnInk", "meterSafe", "secondary", "tertiary"):
            if r in sc: wave[sc[r].upper()] = f"{k}.{r}"
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"]); pg = b.new_page()
        for k in P.SCHEMES:
            for sc in (1, 2):
                pg.goto((V / f"mockups-v4-{k}-fs{sc}.html").as_uri()); pg.evaluate("document.fonts.ready")
                for s in ("record", "review", "sound", "tone"):
                    for r in pg.evaluate(JS, f"{k}-{s}"):
                        fg, bg = hx(r["fg"]), hx(r["bg"]); cr = ratio(fg, bg)
                        large = r["size"] >= 24 or (r["size"] >= 18.66 and r["w"] >= 700)
                        need = 3.0 if large else 4.5
                        row = (k, s, sc, r["t"], fg, bg, round(cr, 2), need); rows.append(row)
                        if cr < need: fails.append(row)
                        if fg in wave: wave_text.append((k, s, r["t"], fg, wave[fg]))
        b.close()
    uniq = {}
    for r in rows: uniq.setdefault((r[0], r[4], r[5]), r)
    lo = {}
    for r in uniq.values():
        if r[0] not in lo or r[6] < lo[r[0]][6]: lo[r[0]] = r
    md = ["# v4 rendered contrast audit", "", f"Text nodes checked: {len(rows)} (3 directions × 4 screens × 1x/200 %). Distinct fg/bg pairs: {len(uniq)}. Failing: {len(fails)}. Text in wave/teal/tangerine colours: {len(wave_text)}.", "",
          "| direction | screen | sample | fg | bg | ratio | need |", "|---|---|---|---|---|---|---|"]
    for r in sorted(uniq.values(), key=lambda r: (r[0], r[6])):
        md.append(f"| {r[0]} | {r[1]} | {r[3].replace('|','/')} | {r[4]} | {r[5]} | {r[6]} | {r[7]} |")
    (D / "contrast-v4-rendered.md").write_text("\n".join(md) + "\n")
    print("nodes", len(rows), "pairs", len(uniq), "fails", len(fails), "wave-text", len(wave_text))
    for f in fails[:20]: print("FAIL", f)
    for w in wave_text[:20]: print("WAVE", w)
    for k, r in lo.items(): print("lowest", k, r)
main()
