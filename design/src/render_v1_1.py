import pathlib
from playwright.sync_api import sync_playwright
d = pathlib.Path(__file__).resolve().parent.parent
V = "v1.1"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 1760, "height": 1000}, device_scale_factor=1)
    pg.goto((d / f"wireframes-{V}.html").as_uri())
    issues = pg.evaluate("""() => { const r=[]; document.querySelectorAll('.screen').forEach((s,i)=>{
      const sb=s.getBoundingClientRect();
      s.querySelectorAll('*').forEach(e=>{const b=e.getBoundingClientRect(); if(b.width&&(b.bottom>sb.bottom+0.5||b.right>sb.right+0.5)) r.push(i+':'+e.className);});
      s.querySelectorAll('.pad,.sheet,.blk,.listrow,.cb').forEach(e=>{ if(e.scrollHeight>e.clientHeight+1||e.scrollWidth>e.clientWidth+1) r.push(i+':overflow:'+e.className);});
    }); return r; }""")
    print("issues:", issues)
    pg.screenshot(path=str(d / f"wireframes-{V}.png"), full_page=True)
    pg.locator(".flow").screenshot(path=str(d / f"wireframes-{V}-flow.png"))
    for col in pg.locator("section.col").all():
        slug = col.get_attribute("data-slug")
        col.screenshot(path=str(d / f"wireframes-{V}-{slug}.png"))
        print("wrote", slug)
    b.close()
