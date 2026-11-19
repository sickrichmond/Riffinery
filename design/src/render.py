import sys, pathlib
from playwright.sync_api import sync_playwright
d = pathlib.Path(__file__).resolve().parent.parent
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 1760, "height": 1000}, device_scale_factor=1)
    pg.goto((d / "wireframes-v1.html").as_uri())
    # overflow check: elements whose content overflows its box inside screens
    issues = pg.evaluate("""() => { const r=[]; document.querySelectorAll('.screen').forEach((s,i)=>{
      const sb=s.getBoundingClientRect();
      s.querySelectorAll('*').forEach(e=>{const b=e.getBoundingClientRect(); if(b.width&&(b.bottom>sb.bottom+0.5||b.right>sb.right+0.5)) r.push(i+':'+e.className+':'+Math.round(b.bottom-sb.bottom)+'/'+Math.round(b.right-sb.right));});
      s.querySelectorAll('.pad,.sheet').forEach(e=>{ if(e.scrollHeight>e.clientHeight+1) r.push(i+':scroll:'+e.className+':'+(e.scrollHeight-e.clientHeight));});
    }); return r; }""")
    print("issues:", issues)
    pg.screenshot(path=str(d / "wireframes-v1.png"), full_page=True)
    print(pg.evaluate("[document.documentElement.scrollWidth, document.documentElement.scrollHeight]"))
    b.close()
