"""Render v5.1 screens (1x and 200 % font) to ../v5/mockups-v5-<screen>[-fs200].png and run the checks:
v4 layout checks, chain-label spacing (fails under 8 dp), knob sweep room, Tone transport visibility, fonts actually used (Chrome DevTools
CSS.getPlatformFontsForNode on every element), the rendered contrast audit and the decorative-exception list.
Writes ../v5/render-checks-v5.json, ../v5/fonts-rendered-v5.json and ../contrast-v5-rendered.md."""
import json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from palette_v2 import ratio
import palette_v5 as P5
from playwright.sync_api import sync_playwright
D = pathlib.Path(__file__).resolve().parent.parent; V = D / "v5"
src4 = (pathlib.Path(__file__).resolve().parent / "render_mockups_v4.py").read_text()
CHECK = re.search(r'CHECK = r"""(.*?)"""', src4, re.S).group(1)
# v5.1: text fully scrolled out of view inside the Tone scroll area is clipped by it, not overlapping anything; skip it. Partly visible text is still checked.
_k = "if(el.closest('[aria-hidden=true]')) continue;"; assert _k in CHECK
CHECK = CHECK.replace(_k, _k + " {const sc=el.closest('.tscroll'); if(sc){const c=sc.getBoundingClientRect(),rr=el.getBoundingClientRect(); if(rr.bottom<=c.top+0.5||rr.top>=c.bottom-0.5) continue;}}")
# v5 / A4c: clip each text rect to the Tone scrollport (and the screen). getClientRects is unclipped, so a line that is only partly in view used to report a false overlap with the status bar.
_loop = "for(const q of r.getClientRects()){ if(q.width<1) continue; rects.push({q,t:n.textContent.trim().slice(0,30),el});\n     if(q.right>R.right+0.5||q.left<R.left-0.5) out.overflowX.push(n.textContent.trim().slice(0,30)); }"
assert _loop in CHECK
CHECK = CHECK.replace(_loop, "for(const q0 of r.getClientRects()){ if(q0.width<1) continue; const sc=el.closest('.tscroll'); const C=sc?sc.getBoundingClientRect():R; const L=Math.max(q0.left,C.left,R.left),T=Math.max(q0.top,C.top,R.top),Ri=Math.min(q0.right,C.right,R.right),B=Math.min(q0.bottom,C.bottom,R.bottom); if(Ri-L<1||B-T<0.5) continue; const q={left:L,top:T,right:Ri,bottom:B,width:Ri-L,height:B-T}; rects.push({q,t:n.textContent.trim().slice(0,30),el});\n     if(q.right>R.right+0.5||q.left<R.left-0.5) out.overflowX.push(n.textContent.trim().slice(0,30)); }")
src_a = (pathlib.Path(__file__).resolve().parent / "audit_contrast_v4.py").read_text()
TXT = re.search(r'JS = r"""(.*?)"""', src_a, re.S).group(1)
MIN_LABEL_GAP = 8
# knob room: scroll the knob into view first (200 % Tone scrolls), measure against the whole screen (a drag that starts on a knob is captured
# by the knob, so the finger may travel over the pinned transport too), then scroll back
KNOBS = r"""(id)=>{const s=document.getElementById(id),R=s.getBoundingClientRect(),sc=s.querySelector('.tscroll');const out=[...s.querySelectorAll('.kc')].map(k=>{
 k.scrollIntoView({block:'nearest'});const r=k.querySelector('svg').getBoundingClientRect(),cy=(r.top+r.bottom)/2;
 return {name:k.getAttribute('aria-label'),above:cy-R.top,below:R.bottom-cy,scrolled:sc?sc.scrollTop:0}});if(sc)sc.scrollTop=0;return out}"""
CHAIN = r"""(id)=>{const s=document.getElementById(id);const L=[...s.querySelectorAll('.flow em')].map(e=>{const r=document.createRange();r.selectNodeContents(e);
 const q=[...r.getClientRects()];return {t:e.textContent,l:Math.min(...q.map(x=>x.left)),r:Math.max(...q.map(x=>x.right)),t0:Math.min(...q.map(x=>x.top)),b:Math.max(...q.map(x=>x.bottom))}});
 const pairs=[];for(let i=0;i<L.length;i++)for(let j=i+1;j<L.length;j++){const a=L[i],b=L[j];const dx=Math.max(0,b.l-a.r,a.l-b.r),dy=Math.max(0,b.t0-a.b,a.t0-b.b);
 pairs.push({a:a.t,b:b.t,gap:+(dx>0&&dy>0?Math.hypot(dx,dy):Math.max(dx,dy)).toFixed(1)})}return pairs}"""
TPORT = r"""(id)=>{const s=document.getElementById(id),R=s.getBoundingClientRect(),t=s.querySelector('.tport');if(!t)return null;const r=t.getBoundingClientRect(),sc=s.querySelector('.tscroll');
 const vis=x=>{const q=x.getBoundingClientRect();return q.top>=R.top-0.5&&q.bottom<=R.bottom+0.5};
 const parts={playPause:t.querySelector('button.fsw'),position:t.querySelector('.pos'),repeat:t.querySelector('.rpt'),ampSim:t.querySelector('.stamp')};
 const res={top:r.top-R.top,bottom:r.bottom-R.top,height:r.height,scrollArea:sc?{client:sc.clientHeight,content:sc.scrollHeight,scrolls:sc.scrollHeight>sc.clientHeight+1}:null,
  playSize:[parts.playPause.offsetWidth,parts.playPause.offsetHeight],visibleAtTop:Object.fromEntries(Object.entries(parts).map(([k,v])=>[k,vis(v)]))};
 if(sc){sc.scrollTop=sc.scrollHeight;res.visibleAtEnd=Object.fromEntries(Object.entries(parts).map(([k,v])=>[k,vis(v)]));sc.scrollTop=0}return res}"""
GHOST = r"""(id)=>[...document.getElementById(id).querySelectorAll('.seg .g')].map(g=>({t:g.textContent,hidden:!!g.closest('[aria-hidden=true]'),fg:getComputedStyle(g).color}))"""
SCR = ["record-ready", "record", "review", "sound", "sound-matching", "sound-original", "sound-original-down", "sound-silent", "sound-export-run", "sound-export-done", "sound-export-cancel", "sound-export-full", "tone", "record-clipped"]
def hx(c): v = [int(float(x)) for x in re.findall(r"[\d.]+", c)[:3]]; return "#%02X%02X%02X" % tuple(v)
def platform_fonts(pg):
    """Every element under .wrap -> the platform fonts Chrome actually used to draw its text (CDP), summed by family."""
    cdp = pg.context.new_cdp_session(pg); cdp.send("DOM.enable"); cdp.send("CSS.enable")
    root = cdp.send("DOM.getDocument", {"depth": -1})["root"]["nodeId"]
    ids = cdp.send("DOM.querySelectorAll", {"nodeId": root, "selector": ".wrap, .wrap *"})["nodeIds"]
    used = {}
    for n in ids:
        for f in cdp.send("CSS.getPlatformFontsForNode", {"nodeId": n})["fonts"]:
            used[f["familyName"]] = used.get(f["familyName"], 0) + f["glyphCount"]
    cdp.detach(); return used
def main():
    import build_mockups_v5 as B5
    rep, rows, ghosts, fontproof = {}, [], [], {}
    wave = {P5.SCHEME[k].upper(): k for k in ("waveOriginal", "waveToned", "secondary", "tertiary", "meterSafe")}
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--force-color-profile=srgb"])
        pg = b.new_page(viewport={"width": 1600, "height": 900}, device_scale_factor=2)
        for sc in (1, 2):
            f = f"mockups-v5-fs{sc}.html"; pg.goto((V / f).as_uri()); pg.evaluate("document.fonts.ready")
            fontproof[f] = {"declared": sorted(set(pg.evaluate("[...document.fonts].map(f=>f.family)"))),
                            "loaded": sorted(set(pg.evaluate("[...document.fonts].filter(f=>f.status==='loaded').map(f=>f.family)"))),
                            "css_font_family_values": sorted(set(pg.evaluate("[...document.querySelectorAll('.wrap, .wrap *')].map(e=>getComputedStyle(e).fontFamily)"))),
                            "platform_fonts_glyphs": platform_fonts(pg)}
            for s in SCR:
                sid = f"v5-{s}"; r = pg.evaluate(CHECK, sid); r["fonts"] = fontproof[f]["loaded"]; sfx = "" if sc == 1 else "-fs200"
                r["chain_gaps"] = pg.evaluate(CHAIN, sid) if s == "tone" else []
                if s.startswith("sound"): r["scroll"] = pg.evaluate("(id)=>{const sc=document.querySelector('#'+id+' .tscroll');return sc?{client:sc.clientHeight,content:sc.scrollHeight,scrolls:sc.scrollHeight>sc.clientHeight+1}:null}", sid)
                r["speaker_text"] = pg.evaluate("(id)=>/speaker/i.test(document.getElementById(id).innerText)", sid)
                r["pickup_text"] = pg.evaluate("(id)=>/pickup/i.test(document.getElementById(id).innerText)", sid)
                if s == "tone":
                    r["transport"] = pg.evaluate(TPORT, sid)
                    r["knob_room"] = []
                    for k in pg.evaluate(KNOBS, sid):
                        lo, hi, st, d, u = B5.B.PARAMS[k["name"]]; cur = B5.B.CUR[k["name"]]; dp = B5.DP_STEP[k["name"]]
                        up, down = (hi - cur) / st * dp, (cur - lo) / st * dp
                        r["knob_room"].append({**k, "need_up_dp": up, "need_down_dp": down, "full_sweep_dp": (hi - lo) / st * dp,
                                               "fits": k["above"] - 28 >= up and k["below"] - 22 >= down})
                pg.locator(f"#{sid}").screenshot(path=str(V / f"mockups-v5-{s}{sfx}.png")); rep[sid + sfx] = r
                if s == "tone" and sc == 2:   # the same 776 dp screen with the controls scrolled to the end: transport still there
                    pg.evaluate("document.querySelector('#v5-tone .tscroll').scrollTop=1e5")
                    pg.locator(f"#{sid}").screenshot(path=str(V / "mockups-v5-tone-fs200-scrolled.png")); rep[sid + sfx + "-scrolled"] = {**pg.evaluate(CHECK, sid), "chain_gaps": []}
                    pg.evaluate("document.querySelector('#v5-tone .tscroll').scrollTop=0")
                if s.startswith("sound") and sc == 2 and r["scroll"] and r["scroll"]["scrolls"]:
                    pg.evaluate(f"document.querySelector('#{sid} .tscroll').scrollTop=1e5")
                    pg.locator(f"#{sid}").screenshot(path=str(V / f"mockups-v5-{s}-fs200-scrolled.png")); rep[sid + sfx + "-scrolled"] = {**pg.evaluate(CHECK, sid), "chain_gaps": []}
                    if s in ("sound", "sound-matching", "sound-original", "sound-original-down", "sound-silent"):
                        pg.evaluate(f"(()=>{{const sc=document.querySelector('#{sid} .tscroll'),c=sc.querySelector('.chain');sc.scrollTop=c.getBoundingClientRect().top-sc.getBoundingClientRect().top+sc.scrollTop-16}})()")
                        pg.locator(f"#{sid}").screenshot(path=str(V / f"mockups-v5-{s}-fs200-scrolled-chain.png")); rep[sid + sfx + "-scrolled-chain"] = {**pg.evaluate(CHECK, sid), "chain_gaps": []}
                    pg.evaluate(f"document.querySelector('#{sid} .tscroll').scrollTop=0")
                for g in pg.evaluate(GHOST, sid): ghosts.append((s, sc, g["t"], hx(g["fg"]), g["hidden"]))
                for t in pg.evaluate(TXT, sid):
                    fg, bg = hx(t["fg"]), hx(t["bg"]); cr = ratio(fg, bg)
                    large = t["size"] >= 24 or (t["size"] >= 18.66 and t["w"] >= 700)
                    rows.append((s, sc, t["t"], fg, bg, round(cr, 2), 3.0 if large else 4.5, fg in wave))
            pg.locator(".wrap").screenshot(path=str(V / f"mockups-v5-fs{sc}-strip.png"))
        b.close()
    (V / "render-checks-v5.json").write_text(json.dumps(rep, indent=1))
    (V / "fonts-rendered-v5.json").write_text(json.dumps(fontproof, indent=1))
    fails = [r for r in rows if r[5] < r[6]]; wv = [r for r in rows if r[7]]
    uniq = {}
    for r in rows: uniq.setdefault((r[3], r[4]), r)
    lm = [r for r in rows if r[2].startswith("Level-matched") or r[2].startswith("Matching level") or r[2].startswith("Level can't")]
    gh_pairs = sorted({(g[3], P5.SCHEME["display"].upper()) for g in ghosts})
    md = ["# v5.1 rendered contrast audit (src/render_mockups_v5.py)", "",
          f"Text nodes checked: {len(rows)} ({len(SCR)} frames × 1x/200 %: " + ", ".join(SCR) + f"). Distinct fg/bg pairs: {len(uniq)}. Failing among checked text: {len(fails)}. Text in teal/tangerine/meter colours: {len(wv)}.",
          f"Level tag (Level-matched / Matching level… / Level can't be measured): {', '.join(f'{r[3]} on {r[4]} = {r[5]}:1 ({'1x' if r[1]==1 else '200 %'}, {r[0]})' for r in lm) or 'NOT FOUND'}.", "",
          "## Exception: decorative ghost segments (not counted above)", "",
          f"The unlit \"8\" segments behind every DSEG7 readout are drawn in {', '.join(f'{a} on {b} = {ratio(a, b):.2f}:1' for a, b in gh_pairs)}. "
          f"That is **below 3:1 on purpose**: they imitate unlit LCD segments and carry no information. {len(ghosts)} instances in the renders, "
          f"all `aria-hidden=\"true\"`: {'yes' if all(g[4] for g in ghosts) else 'NO'}. They are excluded from the text audit because they are hidden from assistive tech, "
          "not because they pass. In Compose they are drawn in a `Canvas` (or `drawBehind`) with no semantics, so TalkBack never reaches them; the readable value is the lit text on top (16.94:1).", "",
          "## Checked text, lowest first", "", "| screen | sample | fg | bg | ratio | need |", "|---|---|---|---|---|---|"]
    md += [f"| {r[0]} | {r[2].replace('|','/')} | {r[3]} | {r[4]} | {r[5]} | {r[6]} |" for r in sorted(uniq.values(), key=lambda r: r[5])]
    (D / "contrast-v5-rendered.md").write_text("\n".join(md) + "\n")
    bad_gap = False
    for k, r in rep.items():
        bad = {a: r[a] for a in ("overflowX", "overlap", "clipped", "small") if r[a]}
        print(k, r["h"], "OVERFLOW-Y" if r["overflowY"] and "fs200" not in k else "", bad or "clean")
        if r["chain_gaps"]:
            m = min(r["chain_gaps"], key=lambda x: x["gap"]); print("   chain min label gap", m); bad_gap |= m["gap"] < MIN_LABEL_GAP
        if r.get("transport"): print("   transport", json.dumps(r["transport"]))
        for kr in r.get("knob_room", []): print("   knob", kr["name"], "up", kr["need_up_dp"], "/", round(kr["above"]), "down", kr["need_down_dp"], "/", round(kr["below"]), "fits" if kr["fits"] else "NO ROOM")
        if k.startswith("v5-sound"): print("   scroll", k, json.dumps(r.get("scroll")))
    spk = [k for k, r in rep.items() if r.get("speaker_text")]
    for k in spk: print("SPEAKER TEXT in", k)
    if spk: sys.exit("FAIL: speaker text found in " + ", ".join(spk))
    pkp = [k for k, r in rep.items() if r.get("pickup_text")]
    for k in pkp: print("PICKUP TEXT in", k)
    if pkp: sys.exit("FAIL: pickup text found in " + ", ".join(pkp))
    lo = min(uniq.values(), key=lambda r: r[5])
    print("nodes", len(rows), "fails", len(fails), "wave-text", len(wv), "lowest", lo, "LM", [(r[3], r[4], r[5]) for r in lm])
    print("ghosts", len(ghosts), gh_pairs, "all hidden", all(g[4] for g in ghosts))
    print("fonts", json.dumps(fontproof))
    if bad_gap: sys.exit(f"FAIL: chain labels closer than {MIN_LABEL_GAP} dp")
main()
