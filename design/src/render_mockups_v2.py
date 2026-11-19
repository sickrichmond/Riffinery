"""Render v2 mockups to PNG and verify fonts + overflow. Run with /tmp/pwv/bin/python."""
import pathlib, json
from playwright.sync_api import sync_playwright
d = pathlib.Path(__file__).resolve().parent.parent
CHECK = """() => { const r=[]; document.querySelectorAll('.screen').forEach((s,i)=>{
  const sb=s.getBoundingClientRect(); const id=(s.closest('[id]')||{}).id+'#'+i;
  s.querySelectorAll('*').forEach(e=>{const b=e.getBoundingClientRect(); if(b.width&&(b.bottom>sb.bottom+0.5||b.right>sb.right+0.5)) r.push(id+':'+(e.className.baseVal??e.className));});
  s.querySelectorAll('.pad,.sheet,.blk,.listrow,.cb,.hint,.btn,.sg,.lock,.ltag,.corner').forEach(e=>{ if(e.scrollHeight>e.clientHeight+1||e.scrollWidth>e.clientWidth+1) r.push(id+':overflow:'+e.className);});
}); return r; }"""
FONTS = """async () => { await document.fonts.ready; const out={};
  for (const f of document.fonts) out[f.family+' '+f.weight]=f.status;
  const fams=["Bricolage Grotesque","Atkinson Hyperlegible Next","Atkinson Hyperlegible Mono","Familjen Grotesk","Instrument Sans","Spline Sans Mono","Recursive"];
  const chk={}; for(const f of fams) chk[f]=document.fonts.check("16px '"+f+"'");
  return {faces:out, check:chk}; }"""
# fallback test: width of a string in the real face vs in a fallback-only family must differ
WIDTH = """(fam) => { const c=document.createElement('canvas').getContext('2d');
  const t='Riffinery àèìòù 0:42 dB'; const m=f=>{c.font=f;return Math.round(c.measureText(t).width*10)/10};
  return {face_mono_fb:m("40px '"+fam+"', monospace"), mono:m("40px monospace"), face_serif_fb:m("40px '"+fam+"', serif"), serif:m("40px serif")}; }"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 1800, "height": 1000}, device_scale_factor=1)
    # main
    pg.goto((d / "mockups-v2.html").as_uri()); pg.wait_for_timeout(500)
    print("main fonts:", json.dumps(pg.evaluate(FONTS)))
    for f in ["Bricolage Grotesque","Atkinson Hyperlegible Next","Atkinson Hyperlegible Mono"]: print(" width", f, pg.evaluate(WIDTH, f))
    print("main issues:", pg.evaluate(CHECK))
    pg.screenshot(path=str(d / "mockups-v2.png"), full_page=True)
    for col in pg.locator("#a-light section.col").all():
        col.screenshot(path=str(d / f"mockups-v2-{col.get_attribute('data-slug')}.png"))
    # pairings (2x for review sharpness of key screens)
    pg2 = b.new_page(viewport={"width": 1800, "height": 1000}, device_scale_factor=2)
    pg2.goto((d / "mockups-v2-pairings.html").as_uri()); pg2.wait_for_timeout(800)
    print("pairing fonts:", json.dumps(pg2.evaluate(FONTS)))
    for f in ["Familjen Grotesk","Instrument Sans","Spline Sans Mono","Recursive"]: print(" width", f, pg2.evaluate(WIDTH, f))
    print("pairing issues:", pg2.evaluate(CHECK))
    for col in pg2.locator(".grid[id] section.col").all():
        name = f"mockups-v2-{col.get_attribute('data-pair')}-{col.get_attribute('data-theme')}-{col.get_attribute('data-slug')}.png"
        col.screenshot(path=str(d / name)); print("wrote", name)
    for i in (1, 2, 3):
        pg2.locator(f"#explore-{i}").screenshot(path=str(d / f"mockups-v2-explore-{i}.png"))
    pg2.screenshot(path=str(d / "mockups-v2-pairings.png"), full_page=True)
    b.close()
