"""Render v3 key screens to PNG (2x) and verify fonts + overflow. Copied from render_mockups_v2.py. Run with /tmp/pwv/bin/python."""
import pathlib, json
from playwright.sync_api import sync_playwright
d = pathlib.Path(__file__).resolve().parent.parent
CHECK = """() => { const r=[]; document.querySelectorAll('.screen').forEach((s,i)=>{
  const sb=s.getBoundingClientRect(); const id=(s.closest('[id]')||{}).id+'#'+i;
  s.querySelectorAll('*').forEach(e=>{const b=e.getBoundingClientRect(); if(b.width&&(b.bottom>sb.bottom+0.5||b.right>sb.right+0.5)) r.push(id+':'+(e.className.baseVal??e.className));});
  s.querySelectorAll('.pad,.sheet,.blk,.listrow,.cb,.hint,.btn,.sg,.lock,.ltag,.corner,.stage,.ab').forEach(e=>{ if(e.scrollHeight>e.clientHeight+1||e.scrollWidth>e.clientWidth+1) r.push(id+':overflow:'+e.className);});
}); return r; }"""
FONTS = """async () => { await document.fonts.ready; const out={};
  for (const f of document.fonts) out[f.family+' '+f.weight]=f.status;
  const fams=["Bricolage Grotesque","Atkinson Hyperlegible Next","Atkinson Hyperlegible Mono"];
  const chk={}; for(const f of fams) chk[f]=document.fonts.check("16px '"+f+"'");
  const t=document.querySelector('.ttl'); const cs=getComputedStyle(t);
  return {faces:out, check:chk, title:{family:cs.fontFamily, fvs:cs.fontVariationSettings, w:t.getBoundingClientRect().width}}; }"""
GLYPHS = """() => { const s=document.body.innerText; return {arrow:(s.match(/[→↔▾]/g)||[]).length}; }"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 1400, "height": 1000}, device_scale_factor=2)
    pg.goto((d / "mockups-v3.html").as_uri()); pg.wait_for_timeout(800)
    print("fonts:", json.dumps(pg.evaluate(FONTS)))
    print("glyphs left:", pg.evaluate(GLYPHS))
    print("issues:", pg.evaluate(CHECK))
    for col in pg.locator(".grid[id] section.col").all():
        name = f"mockups-v3-{col.get_attribute('data-pair')}-{col.get_attribute('data-theme')}-{col.get_attribute('data-slug')}.png"
        col.screenshot(path=str(d / name)); print("wrote", name)
    pg.screenshot(path=str(d / "mockups-v3.png"), full_page=True)
    b.close()
