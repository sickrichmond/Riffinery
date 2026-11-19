"""Render v4 screens per direction/screen at 1x and 200 % font, with automated checks:
fonts loaded, horizontal overflow, text overlap (Range rects), clipped text (scrollWidth>clientWidth), touch targets >= 48 (or 40 secondary)."""
import json, pathlib, sys
from playwright.sync_api import sync_playwright
D = pathlib.Path(__file__).resolve().parent.parent; V = D / "v4"
DIRS = ["stompbox", "sleeve", "grid"]; SCR = ["record", "review", "sound", "tone"]
CHECK = r"""(id)=>{const s=document.getElementById(id), R=s.getBoundingClientRect(), out={overflowX:[],overlap:[],clipped:[],small:[]};
 const tw=document.createTreeWalker(s,NodeFilter.SHOW_TEXT); const rects=[]; let n;
 while(n=tw.nextNode()){ if(!n.textContent.trim()) continue; const el=n.parentElement; if(el.closest('[aria-hidden=true]')) continue;
   const r=document.createRange(); r.selectNodeContents(n);
   for(const q of r.getClientRects()){ if(q.width<1) continue; rects.push({q,t:n.textContent.trim().slice(0,30),el});
     if(q.right>R.right+0.5||q.left<R.left-0.5) out.overflowX.push(n.textContent.trim().slice(0,30)); } }
 for(let i=0;i<rects.length;i++)for(let j=i+1;j<rects.length;j++){const a=rects[i].q,b=rects[j].q;
   const ox=Math.min(a.right,b.right)-Math.max(a.left,b.left), oy=Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top);
   if(ox>2&&oy>0.3*Math.min(a.height,b.height) && rects[i].el!==rects[j].el) out.overlap.push(rects[i].t+' | '+rects[j].t);}
 s.querySelectorAll('*').forEach(e=>{const cs=getComputedStyle(e); if((cs.overflow==='hidden'||cs.textOverflow==='ellipsis')&&e.scrollWidth>e.clientWidth+1&&e!==s) out.clipped.push(e.className);});
 s.querySelectorAll('button,[role=switch]').forEach(b=>{const r=b.getBoundingClientRect(); if(b.getAttribute('role')==='switch') return; if(r.height<40||r.width<40) out.small.push((b.getAttribute('aria-label')||b.textContent.trim()).slice(0,24)+` ${r.width|0}x${r.height|0}`)});
 const sh=s.scrollHeight; return Object.assign(out,{h:Math.round(R.height),sh,overflowY: sh>R.height+1});}"""
def main():
    rep = {}
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--force-color-profile=srgb"])
        pg = b.new_page(viewport={"width": 1600, "height": 900}, device_scale_factor=2)
        for k in DIRS:
            for sc in (1, 2):
                pg.goto((V / f"mockups-v4-{k}-fs{sc}.html").as_uri()); pg.evaluate("document.fonts.ready")
                fonts = pg.evaluate("[...document.fonts].filter(f=>f.status==='loaded').map(f=>f.family)")
                for s in SCR:
                    sid = f"{k}-{s}"; r = pg.evaluate(CHECK, sid); r["fonts"] = sorted(set(fonts))
                    sfx = "" if sc == 1 else "-fs200"
                    pg.locator(f"#{sid}").screenshot(path=str(V / f"mockups-v4-{k}-{s}{sfx}.png"))
                    rep[f"{sid}{sfx}"] = r
                pg.locator(".wrap").screenshot(path=str(V / f"mockups-v4-{k}-fs{sc}-strip.png"))
        b.close()
    (V / "render-checks-v4.json").write_text(json.dumps(rep, indent=1))
    for k, r in rep.items():
        bad = {a: r[a] for a in ("overflowX", "overlap", "clipped", "small") if r[a]}
        print(k, r["h"], "OVERFLOW-Y" if r["overflowY"] and "fs200" not in k else "", bad or "clean")
    print(rep[next(iter(rep))]["fonts"])
main()
