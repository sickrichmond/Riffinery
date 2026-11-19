"""Riffinery visual language v3 mockups ("gear, not template"). Copied from build_mockups_v2.py, v3 overrides at the bottom.
Layout order + copy = wireframes v1.2 (unchanged). Key screens only (Record, Sound, Tone).
Run: python3 build_mockups_v3.py  -> ../mockups-v3.html (fonts base64-embedded)"""
import math, random, pathlib, base64, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import palette_v3 as P

D = pathlib.Path(__file__).resolve().parent.parent

PAIRINGS = {
 "A": {"slug": "bricolage-atkinson", "name": "A · Bricolage Grotesque + Atkinson Hyperlegible Next + Atkinson Hyperlegible Mono",
       "faces": [("Bricolage Grotesque", "fonts/bricolagegrotesque/BricolageGrotesque[opsz,wdth,wght].ttf", "200 800", "75% 100%"),
                 ("Atkinson Hyperlegible Next", "fonts/atkinsonhyperlegiblenext/AtkinsonHyperlegibleNext[wght].ttf", "200 800", None),
                 ("Atkinson Hyperlegible Mono", "fonts/atkinsonhyperlegiblemono/AtkinsonHyperlegibleMono[wght].ttf", "200 800", None)],
       "fd": "'Bricolage Grotesque'", "ft": "'Atkinson Hyperlegible Next'", "fn": "'Atkinson Hyperlegible Mono'",
       "vd": "normal", "vt": "normal", "vn": "normal"},
 "B": {"slug": "familjen-instrument", "name": "B · Familjen Grotesk + Instrument Sans + Spline Sans Mono",
       "faces": [("Familjen Grotesk", "fonts/familjengrotesk/FamiljenGrotesk[wght].ttf", "400 700", None),
                 ("Instrument Sans", "fonts/instrumentsans/InstrumentSans[wdth,wght].ttf", "400 700", "75% 100%"),
                 ("Spline Sans Mono", "fonts/splinesansmono/SplineSansMono[wght].ttf", "300 700", None)],
       "fd": "'Familjen Grotesk'", "ft": "'Instrument Sans'", "fn": "'Spline Sans Mono'",
       "vd": "normal", "vt": "normal", "vn": "normal"},
 "C": {"slug": "recursive", "name": "C · Recursive (Casual display · Linear text · Mono numbers), one variable file",
       "faces": [("Recursive", "fonts/recursive/Recursive[CASL,CRSV,MONO,slnt,wght].ttf", "300 1000", None)],
       "fd": "'Recursive'", "ft": "'Recursive'", "fn": "'Recursive'",
       "vd": "'CASL' 1, 'MONO' 0", "vt": "'CASL' 0, 'MONO' 0", "vn": "'CASL' 0, 'MONO' 1"},
}

def font_faces(keys, embed):
    out, seen = [], set()
    for k in keys:
        for fam, path, wght, wdth in PAIRINGS[k]["faces"]:
            if fam in seen: continue
            seen.add(fam)
            src = f"url(data:font/ttf;base64,{base64.b64encode((D/path).read_bytes()).decode()}) format('truetype')" if embed else f"url('{path}') format('truetype')"
            out.append(f"@font-face{{font-family:'{fam}';src:{src};font-weight:{wght};{f'font-stretch:{wdth};' if wdth else ''}font-display:block}}")
    return "\n".join(out)

def kebab(k): return "".join("-" + c.lower() if c.isupper() else c for c in k)
def theme_vars(base, ext): return ";".join(f"--{kebab(k)}:{v}" for k, v in {**base, **ext}.items())
def pairing_vars(k):
    p = PAIRINGS[k]; return f"--fd:{p['fd']};--ft:{p['ft']};--fn:{p['fn']};--vd:{p['vd']};--vt:{p['vt']};--vn:{p['vn']}"

# ---------- authored icons (24dp grid, 2px rounded stroke) ----------
def ic(name, size=24, cls="ico"):
    p = {
     "back": '<path d="M19 12H5M11 6l-6 6 6 6"/>',
     "more": '<circle cx="12" cy="5" r="1.4" class="f"/><circle cx="12" cy="12" r="1.4" class="f"/><circle cx="12" cy="19" r="1.4" class="f"/>',
     "close": '<path d="M6 6l12 12M18 6L6 18"/>',
     "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7.5v.01"/>',
     "warn": '<path d="M12 3.5l9.5 16.5h-19z"/><path d="M12 10v4.5M12 17.5v.01"/>',
     "mic": '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21"/>',
     "import": '<path d="M12 4v11M7 10l5 5 5-5M4.5 19.5h15"/>',
     "save": '<path d="M12 4v11M7 10l5 5 5-5M4.5 19.5h15"/>',
     "share": '<path d="M12 15V4M7 9l5-5 5 5M5 14v5.5h14V14"/>',
     "play": '<path d="M8 5.5v13l11-6.5z" class="f"/>',
     "pause": '<rect x="6.5" y="5" width="4" height="14" rx="1.2" class="f"/><rect x="13.5" y="5" width="4" height="14" rx="1.2" class="f"/>',
     "check": '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
     "wave": '<path d="M2.5 12c2-5 3.5-5 5 0s3 5 4.5 0 3-5 4.5 0 3 5 5 0"/>',
     "bolt": '<path d="M13.5 2.5L5 13.5h6l-1 8 8.5-11h-6z" class="f"/>',
     "chev": '<path d="M9.5 6l6 6-6 6"/>',
     "sliders": '<path d="M5 4v16M12 4v16M19 4v16"/><rect x="3" y="13" width="4" height="3" rx="1" class="f"/><rect x="10" y="6.5" width="4" height="3" rx="1" class="f"/><rect x="17" y="11" width="4" height="3" rx="1" class="f"/>',
     "fork": '<path d="M9 3v7a3 3 0 0 0 6 0V3M12 13v8"/>',
     "lock": '<rect x="5" y="10.5" width="14" height="10" rx="2.5"/><path d="M8.5 10.5V8a3.5 3.5 0 0 1 7 0v2.5"/>',
     "phone": '<path d="M6.5 3.5h3l1.5 4.5-2 1.5a11 11 0 0 0 5.5 5.5l1.5-2 4.5 1.5v3a2 2 0 0 1-2 2A16.5 16.5 0 0 1 4.5 5.5a2 2 0 0 1 2-2z"/>',
     "ear": '<path d="M7 9a5 5 0 0 1 10 0c0 3-3 4-3 7a3 3 0 0 1-5.5 1.5"/><path d="M10 9.5a2 2 0 0 1 4 0"/>',
     "file": '<path d="M7 3h7l4 4v14H7z"/><path d="M14 3v4h4"/>',
     "music": '<path d="M9 18V6l10-2.5v12"/><circle cx="6.5" cy="18" r="2.5"/><circle cx="16.5" cy="15.5" r="2.5"/>',
    }[name]
    return f'<svg class="{cls}" width="{size}" height="{size}" viewBox="0 0 24 24" aria-hidden="true">{p}</svg>'

def wave(w=320, h=72, n=64, seed=3, played=0.0, mode="solid", head=False):
    """mode: solid (Toned: filled bars) | outline (Original: hollow bars) | live (on the dark meter panel)."""
    r = random.Random(seed); bw = w / n; out = []
    for i in range(n):
        env = 0.22 + 0.78 * abs(math.sin(i / 7.0)) * (0.55 + 0.45 * r.random())
        bh = max(4, env * (h - 8)); x = i * bw + 1.0; y = (h - bh) / 2
        st = "p" if i / n < played else "u"
        cls = {"solid": f"wt {st}", "outline": f"wo {st}", "live": "wl"}[mode]
        if mode == "outline":
            out.append(f'<rect class="{cls}" x="{x+0.6:.1f}" y="{y+0.6:.1f}" width="{bw-3.2:.1f}" height="{bh-1.2:.1f}" rx="1.6"/>')
        else:
            out.append(f'<rect class="{cls}" x="{x:.1f}" y="{y:.1f}" width="{bw-2:.1f}" height="{bh:.1f}" rx="1.8"/>')
    ph = ""
    if head:
        px = played * w
        ph = (f'<line class="ph" x1="{px:.1f}" y1="6" x2="{px:.1f}" y2="{h}" />'
              f'<path class="phk" d="M{px-7:.1f} 0h14l-7 9z"/>')
    return f'<svg class="wave" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="waveform">{"".join(out)}{ph}</svg>'

def statusbar(): return '<div class="sb n"><span>9:41</span><span class="sbi"><i></i><i></i><b></b></span></div>'
def appbar(title, back=True, action=True):
    b = f'<span class="icb">{ic("back")}</span>' if back else '<span class="icb hide"></span>'
    a = f'<span class="icb">{ic("more")}</span>' if action else '<span class="icb hide"></span>'
    return f'<div class="appbar">{b}<span class="t d">{title}</span>{a}</div>'

def frame(fid, name, state, body, slug):
    return (f'<section class="col" data-slug="{slug}"><div class="lab d"><b>{fid}</b> {name}<br><span class="st">{state}</span></div>'
            f'<div class="phone"><div class="screen">{statusbar()}{body}</div><div class="nav"></div></div></section>')

# ---------------- screens (copy identical to v1.2) ----------------
def s1():
    return frame("S1", "Takes", "Empty state (first run)", appbar("Riffinery", back=False) + f'''
<div class="empty">
  <div class="hero">{ic("music", 48)}</div>
  <h2 class="d">No takes yet</h2>
  <p>Play something on your acoustic.<br>Then hear it in an amp-sim preview.</p>
</div>
<div class="stack">
  <button class="btn rec big"><span class="dot"></span> Record a take</button>
  <button class="btn outlined">{ic("import", 20)} Import audio (WAV, M4A)</button>
</div>
<div class="tiny">Recent takes appear here.</div>''', "s1-takes")

def s2_record():
    return frame("S2", "Record", "Recording · phone may be processing the mic", appbar("New take", action=False) + f'''
<div class="pad">
  <div class="info">{ic("info", 20)}<div><b>This phone may be processing your mic</b><br>Auto-level or noise reduction may still be on, so your take can sound flatter than in the room.</div></div>
  <div class="hint" role="note">{ic("fork", 20)}<span>Tune up first, drive exaggerates sour notes</span><button class="x" aria-label="Dismiss hint">{ic("close", 20)}</button></div>
  <div class="stage">
    <div class="rec-badge"><span class="dot red"></span> Recording</div>
    <div class="timer n">0:42</div>
    {wave(w=292, h=52, n=58, seed=3, mode="live")}
    <div class="meter-l"><span>Input level</span><span class="hot-l">too loud zone ▾</span></div>
    <div class="meter"><div class="mfill" style="width:62%"></div><div class="mhot" aria-hidden="true"></div></div>
  </div>
</div>
<div class="bottom-c">
  <button class="recbtn" aria-label="Stop recording"><span class="sq"></span></button>
  <div class="tiny strong">Stop</div>
</div>''', "s2-record")

def s2_review():
    return frame("S2", "Record", "Review: hear the untouched take", appbar("Take 3") + f'''
<div class="pad">
  <div class="tag">{ic("wave", 16)} Original · untouched</div>
  <div class="card wavecard orig">{wave(w=300, seed=3, played=0.35, mode="outline", head=True)}</div>
  <div class="trow n"><span>0:15</span><button class="play" aria-label="Play">{ic("play", 26)}</button><span>0:42</span></div>
  <div class="warn">{ic("warn", 20)}<div><b>Too loud in places</b><br>Some parts may crackle. Try again a bit further away?<div class="wact"><span>Use anyway</span><span>Re-record</span></div></div></div>
  <div class="card soft left">Next: an <b>amp-style preset</b> (input gain, drive, speaker, EQ, output guard). You can tweak it after.</div>
</div>
<div class="bottom"><button class="btn text">Re-record</button><button class="btn filled">Apply tone</button></div>''', "s2-review")

def s3():
    return frame("S3", "Applying tone", "Processing (indeterminate until real progress exists)", appbar("Applying tone", action=False) + f'''
<div class="pad center">
  <svg class="spin" width="96" height="96" viewBox="0 0 96 96" aria-hidden="true"><circle cx="48" cy="48" r="38" fill="none" stroke-width="10" class="spt"/><path d="M48 10a38 38 0 0 1 38 38" fill="none" stroke-width="10" stroke-linecap="round" class="spa"/></svg>
  <h3 class="d">Applying the amp-style preset</h3>
  <ul class="steps"><li class="done">{ic("check",18)} Preparing your take</li><li class="now"><span class="sdot"></span> Applying gain, drive, speaker, EQ, guard</li></ul>
  <div class="card soft">Your original is kept as is.</div>
  <div class="ghost"><div class="glab">Only if the renderer reports real progress (Task 6.1 / 8.1):</div>
    <div class="bar"><div style="width:58%"></div></div><div class="tiny left n">58% · about 20 s left</div></div>
</div>
<div class="bottom-c"><button class="btn outlined">Cancel</button></div>''', "s3-applying-tone")

def s4():
    return frame("S4", "Sound", "Main screen · playing the toned version", appbar("Take 3") + f'''
<div class="pad">
  <div class="preview-badge">{ic("bolt", 14)} AMP-SIM PREVIEW</div>
  <div class="card wavecard toned rel">{wave(w=300, seed=3, played=0.48, mode="solid", head=True)}<span class="corner">Playing: Toned</span></div>
  <div class="seg" role="radiogroup">
    <span class="sg o">{ic("wave", 20)} Original</span><span class="sg t on">{ic("check", 18)}{ic("bolt", 18)} Toned</span>
  </div>
  <div class="cap">Amp-style preset on your acoustic recording</div>
  <div class="trow n"><span>0:20</span><button class="play on" aria-label="Pause">{ic("pause", 26)}</button><span>0:42</span></div>
  <div class="sec">Tone</div>
  <div class="listrow">{ic("sliders", 22)}<span class="lcol"><span class="lt">Amp-style preset</span><span class="sub">Gain 0 dB · Drive 6 · Speaker · EQ Mid +1 · Guard</span></span>{ic("chev", 22)}</div>
  <div class="later-box"><b>Later</b> (not in Demo v0): Clean / Crunch / Ambient presets · Clean↔Driven, Bright↔Warm, Dry↔Spacious sliders (Phase 9)</div>
</div>
<div class="bottom"><button class="btn filled wide">Export</button></div>''', "s4-sound")

def block(name, rows, sub="", locked=False):
    sw = f'<span class="lock">{ic("lock", 13)} Always on</span>' if locked else '<span class="sw on"><span></span></span><span class="swl">On</span>'
    rr = "".join(f'<div class="sl"><span class="pn">{a}</span><div class="track"><div class="tfill" style="width:{v}%"></div><div class="thumb" style="left:{v}%"></div></div><span class="pv n">{t}</span></div>' for a, v, t in rows)
    return f'<div class="blk"><div class="bh"><b>{name}</b><span class="bs">{sub}</span>{sw}</div>{rr}</div>'
def later(name, sub): return f'<div class="blk later" aria-disabled="true"><div class="bh"><b>{name}</b><span class="bs">{sub}</span><span class="ltag">Later</span></div></div>'

def s5():
    return frame("S5", "Tone", "Bottom sheet over Sound · Demo v0 chain", '<div class="scrim">' + appbar("Take 3") + '</div>' + '''
<div class="sheet"><div class="handle"></div>
  <div class="shead"><b class="d">Amp-style preset</b><span class="link">Reset</span></div>
  <div class="flowline">Input gain → Drive → Speaker → EQ → Output guard</div>''' +
  block("Input gain", [("Gain", 50, "0 dB")], "level going into the amp") +
  block("Drive", [("Drive", 60, "6")], "how hard the amp is pushed") +
  block("Speaker", [], "the amp’s speaker cabinet", locked=True) +
  block("EQ", [("Bass", 50, "0"), ("Mid", 55, "+1"), ("Treble", 45, "−1")]) +
  block("Output guard", [], "stops the export from clipping", locked=True) +
  '<div class="sec mt">Coming later</div>' + later("Echo", "delay") + later("Chorus", "") + later("Room", "reverb") + '</div>', "s5-tone")

def s6():
    return frame("S6", "Export", "Bottom sheet over Sound · toned + dry WAV", '<div class="scrim">' + appbar("Take 3") + '<div style="height:120px"></div></div>' + f'''
<div class="sheet"><div class="handle"></div>
  <div class="shead"><b class="d">Export</b></div>
  <div class="cb on"><span class="box">{ic("check", 16)}</span><span>Toned (WAV) <i>· amp-sim preview</i></span></div>
  <div class="cb on dry"><span class="box">{ic("check", 16)}</span><span>Dry original (WAV)<br><i>Exactly as recorded, at its own sample rate</i></span></div>
  <div class="cb later"><span class="box off"></span><span>Production recipe</span><span class="ltag">Later (Phase 9)</span></div>
  <div class="files n">take-3_toned_amp-sim-preview.wav<br>take-3_dry.wav</div>
  <div class="fmt"><b>Toned:</b> WAV · <i>rate/bit depth set in Audio ML task A4</i><br><b>Dry:</b> your original take, unchanged · e.g. 48 kHz, as recorded</div>
  <div class="bottom in"><button class="btn outlined">{ic("save", 20)} Save to device</button><button class="btn filled">{ic("share", 20)} Share</button></div>
</div>''', "s6-export")

def states():
    return frame("—", "Errors & permission", "Reference states (shown as cards)", appbar("States", back=False, action=False) + f'''
<div class="pad">
  <div class="ecard"><b>{ic("mic", 18)} Riffinery needs the mic to record</b><p>Only used while you record. You can still import a file.</p><div class="wact"><span>Import instead</span><span class="pri">Allow</span></div></div>
  <div class="ecard"><b>Recording stopped: a call came in</b><p>Your take up to 0:42 is saved.</p><div class="wact"><span>Discard</span><span class="pri">Keep</span></div></div>
  <div class="ecard"><b>We didn’t hear any guitar</b><p>Check the mic isn’t covered and try again.</p><div class="wact"><span class="pri">Try again</span></div></div>
  <div class="ecard"><b>Couldn’t finish applying tone</b><p>Your original is untouched.</p><div class="wact"><span>Back</span><span class="pri">Try again</span></div></div>
  <div class="ecard"><b>This take is too long for this phone</b><p>Try a take under N s <i>(N from device benchmark)</i>.</p></div>
  <div class="snack">Couldn’t open that file. Riffinery reads WAV and M4A.</div>
</div>''', "states-errors")

ALL = [s1, s2_record, s2_review, s3, s4, s5, s6, states]
KEY = [s2_record, s4, s5]

CSS = r'''
*{box-sizing:border-box}
body{margin:0;background:#E7E3EF;color:#221A1F;font-family:'Atkinson Hyperlegible Next',sans-serif}
.d{font-family:var(--fd);font-variation-settings:var(--vd)}
.n{font-family:var(--fn);font-variation-settings:var(--vn);font-variant-numeric:tabular-nums}
header{padding:32px 48px 8px;max-width:1700px} h1{margin:0;font:700 34px/1.15 'Bricolage Grotesque';letter-spacing:-.5px}
h2.sect{font:700 22px/1.2 'Bricolage Grotesque';margin:28px 48px 12px}
.lead{font-size:15px;line-height:1.5;max-width:1100px;color:#3E3036}
.grid{display:flex;flex-wrap:wrap;gap:36px 32px;padding:0 48px 24px}
.col{width:384px;font-family:var(--ft);font-variation-settings:var(--vt)}
.lab{font-size:16px;margin:0 0 8px 4px;min-height:42px;color:#221A1F}.lab .st{font-family:var(--ft);font-variation-settings:var(--vt);font-size:13px;color:#54434A}
.phone{width:384px;height:824px;border-radius:40px;background:#221A1F;padding:12px}
.screen{width:360px;height:776px;background:var(--surface);color:var(--on-surface);border-radius:30px;overflow:hidden;position:relative;display:flex;flex-direction:column;font-size:14px;line-height:20px}
.nav{width:120px;height:5px;border-radius:3px;background:#857A7E;margin:8px auto 0}
.sb{height:28px;display:flex;justify-content:space-between;align-items:center;padding:4px 22px 0;font-size:12px;color:var(--on-surface-variant)}
.sbi{display:flex;gap:4px;align-items:center}.sbi i{width:12px;height:9px;border-radius:2px;background:var(--on-surface-variant);opacity:.8}.sbi b{width:18px;height:9px;border-radius:2px;border:1.5px solid var(--on-surface-variant)}
.ico{fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round;flex:none}.ico .f{fill:currentColor;stroke:none}
.appbar{height:60px;display:flex;align-items:center;padding:0 4px;gap:2px}.appbar .t{flex:1;font-size:22px;line-height:28px;font-weight:650;padding-left:6px}
.icb{width:48px;height:48px;display:flex;align-items:center;justify-content:center;color:var(--on-surface-variant)}.icb.hide{visibility:hidden}
.pad{padding:6px 20px 8px;flex:1;display:flex;flex-direction:column;gap:12px}.center{align-items:center;text-align:center}
.empty{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:0 32px}
.hero{width:120px;height:120px;border-radius:40px 40px 40px 12px;background:var(--pastel-lilac);display:flex;align-items:center;justify-content:center;color:var(--primary);box-shadow:18px 14px 0 -6px var(--pastel-mint),-14px -10px 0 -4px var(--tertiary-container)}
.empty h2{margin:28px 0 6px;font-size:28px;line-height:36px;font-weight:700}.empty p{margin:0;color:var(--on-surface-variant);font-size:16px;line-height:24px}
.stack{display:flex;flex-direction:column;gap:12px;padding:0 24px 16px}
.btn{height:48px;border-radius:999px;border:none;font:700 14px/20px var(--ft);font-variation-settings:var(--vt);letter-spacing:.1px;padding:0 22px;display:inline-flex;align-items:center;justify-content:center;gap:8px;white-space:nowrap}
.btn.filled{background:var(--primary);color:var(--on-primary)}.btn.outlined{background:transparent;border:1.5px solid var(--outline);color:var(--primary)}.btn.text{background:transparent;color:var(--primary)}
.btn.rec{background:var(--record);color:var(--on-record)}
.btn.big{height:64px;border-radius:24px;font-size:17px}.btn.wide{width:100%;height:56px;border-radius:20px;font-size:16px}
.dot{width:14px;height:14px;border-radius:50%;background:currentColor;display:inline-block}.dot.red{background:var(--meter-hot)}
.tiny{font-size:12px;line-height:16px;color:var(--on-surface-variant);text-align:center;padding:0 20px 14px}.tiny.left{text-align:left;padding:0}.tiny.strong{font-weight:700;font-size:14px;color:var(--on-surface);padding:0}
.info,.warn,.hint{display:flex;gap:10px;align-items:flex-start;border-radius:16px;padding:10px 12px;font-size:13px;line-height:18px}
.info{background:var(--info-container);color:var(--on-info-container)}.info .ico{color:var(--info-accent);margin-top:1px}
.warn{background:var(--warn-container);color:var(--on-warn-container)}.warn .ico{color:var(--warn-accent);margin-top:1px}.warn>div{flex:1}
.hint{background:var(--hint-container);color:var(--on-hint-container);align-items:center;padding:4px 4px 4px 12px;min-height:48px;font-weight:700}
.hint span{flex:1}.x{width:48px;height:48px;border:none;background:transparent;color:inherit;display:flex;align-items:center;justify-content:center}
.stage{background:var(--meter-panel);border:2px solid var(--meter-panel-border);border-radius:28px;padding:14px 16px 16px;display:flex;flex-direction:column;align-items:center;gap:6px;color:var(--on-meter-panel)}
.rec-badge{display:flex;gap:8px;align-items:center;font-weight:700;font-size:16px;color:var(--meter-hot)}
.timer{font-size:56px;line-height:64px;font-weight:500;color:var(--on-meter-panel)}
.wl{fill:var(--on-meter-panel);opacity:.85}
.meter-l{width:100%;display:flex;justify-content:space-between;font-size:14px;font-weight:700;margin-top:4px}.hot-l{color:var(--meter-hot)}
.meter{width:100%;height:24px;border-radius:8px;background:var(--meter-track);position:relative;overflow:hidden}
.mfill{position:absolute;left:0;top:0;bottom:0;background:var(--meter-safe);border-radius:8px 0 0 8px}
.mhot{position:absolute;right:0;top:0;bottom:0;width:22%;background:repeating-linear-gradient(-45deg,var(--meter-hot) 0 5px,var(--meter-track) 5px 9px);border-left:3px solid var(--meter-hot)}
.bottom-c{display:flex;flex-direction:column;align-items:center;gap:16px;padding:10px 0 22px}
.recbtn{width:72px;height:72px;border-radius:50%;border:none;background:var(--record);box-shadow:0 0 0 4px var(--surface),0 0 0 8px var(--record);display:flex;align-items:center;justify-content:center}
.sq{width:26px;height:26px;background:var(--on-record);border-radius:6px}
.tag{align-self:flex-start;display:inline-flex;gap:6px;align-items:center;font-size:12px;font-weight:700;background:var(--secondary-container);color:var(--on-secondary-container);border-radius:999px;padding:4px 12px 4px 10px}
.card{background:var(--surface-container);border-radius:20px;padding:12px}.wavecard{display:flex;justify-content:center}.rel{position:relative;padding-top:32px}
.wavecard.orig{background:var(--surface-container-low);border:1.5px solid var(--outline-variant)}.wavecard.toned{background:var(--surface-container)}
.wt{fill:var(--wave-toned)}.wt.u{opacity:.42}.wo{fill:none;stroke:var(--wave-original);stroke-width:1.6}.wo.p{fill:var(--wave-original);fill-opacity:.22}.wo.u{opacity:.55}
.ph{stroke:var(--playhead);stroke-width:2}.phk{fill:var(--playhead)}
.corner{position:absolute;right:10px;top:8px;font-size:12px;line-height:16px;font-weight:700;background:var(--tertiary-container);color:var(--on-tertiary-container);border-radius:999px;padding:2px 10px}
.trow{display:flex;align-items:center;justify-content:space-between;font-size:13px;color:var(--on-surface-variant);padding:0 4px}
.play{width:64px;height:64px;border-radius:22px;border:none;background:var(--primary-container);color:var(--on-primary-container);display:flex;align-items:center;justify-content:center}.play.on{background:var(--primary);color:var(--on-primary)}
.wact{display:flex;justify-content:flex-end;gap:18px;margin-top:8px;font-weight:700;color:var(--primary);font-size:13px;align-items:center}.warn .wact{color:var(--on-warn-container)}
.wact .pri{color:var(--on-primary);background:var(--primary);border-radius:999px;padding:4px 14px}
.sec{font-size:14px;line-height:20px;font-weight:700;color:var(--on-surface)}
.bottom{display:flex;justify-content:space-between;gap:12px;padding:12px 20px 20px}.bottom.in{padding:10px 0 0;margin-top:auto}
.steps{list-style:none;padding:0;margin:4px 0;text-align:left;font-size:14px;line-height:32px}.steps li{display:flex;align-items:center;gap:8px}.sdot{width:10px;height:10px;border-radius:50%;background:var(--primary);margin:0 4px}.steps .done .ico{color:var(--secondary)}.steps .done{color:var(--on-surface-variant)}.steps .now{font-weight:700;color:var(--on-surface)}
.spt{stroke:var(--primary-container)}.spa{stroke:var(--primary)}
h3{font-size:22px;line-height:28px;margin:8px 0 0;font-weight:650}
.soft{font-size:13px;line-height:18px;color:var(--on-surface-variant)}.soft.left{text-align:left}.soft b{color:var(--on-surface)}
.ghost{border:2px dashed var(--outline);border-radius:16px;padding:12px;width:100%;text-align:left;margin-top:auto}
.glab{font-size:12px;line-height:16px;color:var(--on-surface-variant);margin-bottom:8px}.bar{height:8px;border-radius:4px;background:var(--primary-container);overflow:hidden;margin-bottom:6px}.bar div{height:100%;background:var(--primary)}
.preview-badge{align-self:flex-start;display:inline-flex;gap:6px;align-items:center;font-size:12px;line-height:16px;font-weight:700;letter-spacing:1px;background:var(--on-surface);color:var(--surface);border-radius:999px;padding:3px 12px 3px 9px}
.seg{display:flex;gap:8px;height:52px}
.sg{flex:1;display:flex;align-items:center;justify-content:center;gap:6px;font-size:16px;border-radius:16px;border:1.5px solid var(--outline);background:var(--surface-container-lowest);color:var(--on-surface)}
.sg.o .ico{color:var(--wave-original)}
.sg.on{border:2.5px solid var(--tertiary);background:var(--tertiary-container);color:var(--on-tertiary-container);font-weight:700}.sg.t.on .ico{color:var(--on-tertiary-container)}
.cap{font-size:12px;line-height:16px;color:var(--on-surface-variant);text-align:center;margin-top:-4px}
.listrow{display:flex;align-items:center;gap:10px;background:var(--surface-container);border-radius:16px;padding:10px 8px 10px 14px;min-height:64px;flex-wrap:wrap;color:var(--on-surface)}
.listrow{flex-wrap:nowrap}.lcol{flex:1;display:flex;flex-direction:column;gap:2px}.listrow .lt{font-weight:700;font-size:15px;line-height:20px}.listrow .sub{font-size:12px;line-height:16px;color:var(--on-surface-variant);font-variant-numeric:tabular-nums}.listrow>.ico:first-child{color:var(--primary)}.listrow>.ico:last-child{color:var(--on-surface-variant)}
.later-box{border:1.5px dashed var(--outline);border-radius:16px;padding:8px 12px;font-size:12px;line-height:16px;color:var(--on-surface-variant)}
.scrim{background:var(--scrim);opacity:.32}
.sheet{position:absolute;left:0;right:0;bottom:0;top:100px;background:var(--surface-container-low);border-radius:32px 32px 0 0;padding:6px 18px 14px;display:flex;flex-direction:column;gap:7px;box-shadow:0 -6px 24px rgba(34,26,31,.22)}
.handle{width:36px;height:4px;border-radius:2px;background:var(--outline);align-self:center;margin:6px 0 4px}
.shead{display:flex;justify-content:space-between;align-items:center}.shead b{font-size:22px;line-height:28px;font-weight:700}.link{font-size:14px;color:var(--primary);font-weight:700}
.flowline{font-size:12px;line-height:16px;color:var(--on-surface-variant)}
.blk{background:var(--surface-container-lowest);border-radius:16px;padding:5px 12px 3px;border:1px solid var(--outline-variant)}
.bh{display:flex;align-items:center;gap:6px;font-size:14px;min-height:28px}.bh b{font-weight:700}.bs{flex:1;font-size:12px;line-height:14px;color:var(--on-surface-variant)}
.sw{width:40px;height:22px;border-radius:11px;position:relative;background:var(--primary)}.sw span{position:absolute;top:3px;left:21px;width:16px;height:16px;border-radius:50%;background:var(--on-primary)}.swl{font-size:12px;font-weight:700;width:20px;color:var(--on-surface-variant)}
.sl{display:flex;align-items:center;gap:10px;font-size:12px;color:var(--on-surface-variant);min-height:28px}.pn{width:46px}.pv{width:44px;text-align:right;color:var(--on-surface);font-weight:600}
.track{flex:1;height:6px;background:var(--surface-container-highest);border-radius:3px;position:relative}.tfill{position:absolute;left:0;top:0;bottom:0;background:var(--primary);border-radius:3px}
.thumb{position:absolute;top:-7px;width:20px;height:20px;border-radius:50%;background:var(--primary);margin-left:-10px;border:3px solid var(--surface-container-lowest)}
.lock{display:inline-flex;gap:4px;align-items:center;font-size:12px;font-weight:700;color:var(--on-secondary-container);background:var(--secondary-container);border-radius:999px;padding:2px 9px}
.blk.later{background:transparent;border:1.5px dashed var(--outline)}.blk.later b{color:var(--on-surface-variant)}
.ltag{font-size:12px;font-weight:700;color:var(--on-surface-variant);background:var(--surface-container-highest);border-radius:999px;padding:2px 9px;margin-left:auto;white-space:nowrap}
.sec.mt{margin-top:4px}
.cb{display:flex;align-items:center;gap:12px;min-height:52px;font-size:15px;font-weight:700;padding:0 4px}.cb i{font-weight:400;font-style:normal;color:var(--on-surface-variant)}
.box{width:22px;height:22px;border-radius:6px;background:var(--primary);color:var(--on-primary);display:flex;align-items:center;justify-content:center;flex:none}.box.off{background:transparent;border:2px solid var(--outline)}
.cb.dry{align-items:flex-start;padding-top:6px;line-height:20px}.cb.dry .box{margin-top:0}.cb.later{color:var(--on-surface-variant);font-weight:400}
.files{background:var(--surface-container-lowest);border:1px solid var(--outline-variant);border-radius:14px;padding:10px 12px;font-size:12px;line-height:20px}
.fmt{font-size:12px;line-height:18px;color:var(--on-surface-variant)}.fmt b{color:var(--on-surface)}
.ecard{background:var(--surface-container);border-radius:18px;padding:10px 14px;font-size:13px;line-height:18px}.ecard b{display:flex;gap:6px;align-items:center;font-size:14px}.ecard b .ico{color:var(--primary)}.ecard p{margin:4px 0 0;color:var(--on-surface-variant)}
.snack{background:var(--inverse-surface);color:var(--inverse-on-surface);border-radius:8px;padding:14px 16px;font-size:13px}
.board{display:flex;gap:28px;background:var(--surface-container-low);border-radius:28px;padding:24px;color:var(--on-surface)}.bt{width:300px}.bn{font:700 13px/18px 'Atkinson Hyperlegible Next';color:var(--on-surface-variant);margin-top:18px}
.legend{margin:8px 48px 40px;background:#FFF7FA;border-radius:24px;padding:18px 26px;font-size:14px;line-height:1.55;max-width:1640px}
.sw-grid{display:flex;flex-wrap:wrap;gap:10px;padding:0 48px}.swatch{width:150px;border-radius:16px;overflow:hidden;background:#fff;font-size:12px;line-height:16px}.swatch div{height:56px}.swatch p{margin:6px 10px 8px}.swatch code{font-family:'Atkinson Hyperlegible Mono'}
.spec{margin:0 48px;background:#FFF7FA;border-radius:24px;padding:18px 26px;display:grid;grid-template-columns:repeat(3,1fr);gap:8px 32px}
.spec .r{display:flex;align-items:baseline;gap:12px;border-bottom:1px solid #ECDBE4;padding:4px 0}.spec .r span:first-child{width:120px;font:12px 'Atkinson Hyperlegible Mono';color:#54434A;flex:none}
'''

def page(title, sections, keys, embed):
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{title}</title>'
            f'<style>{font_faces(keys, embed)}\n{CSS}</style></head><body>{sections}</body></html>')

def row(k, theme, frames, sid):
    base, ext = (P.LIGHT, {**P.LIGHT_EXT, **P.LIGHT_V3}) if theme == "light" else (P.DARK, {**P.DARK_EXT, **P.DARK_V3})
    p = PAIRINGS[k]
    inner = "".join(f().replace('class="col"', f'class="col" data-pair="{p["slug"]}" data-theme="{theme}"', 1) for f in frames)
    return f'<div class="grid" id="{sid}" style="{theme_vars(base, ext)};{pairing_vars(k)}">{inner}</div>'

def swatches():
    names = ["primary","primaryContainer","secondary","secondaryContainer","tertiary","tertiaryContainer","surface","surfaceContainer","surfaceContainerHighest","error","errorContainer"]
    ext = ["waveOriginal","waveToned","record","meterPanel","meterSafe","meterHot","hintContainer","infoContainer","warnContainer","pastelLilac","pastelMint"]
    def sw(n, src): return f'<div class="swatch"><div style="background:{src[n]}"></div><p><b>{n}</b><br><code>{src[n]}</code></p></div>'
    return ('<h2 class="sect">Palette · light</h2><div class="sw-grid">' + "".join(sw(n, P.LIGHT) for n in names) + "".join(sw(n, P.LIGHT_EXT) for n in ext) + '</div>'
            '<h2 class="sect">Palette · dark</h2><div class="sw-grid">' + "".join(sw(n, P.DARK) for n in names) + "".join(sw(n, P.DARK_EXT) for n in ext) + '</div>')

def specimen():
    fam = {"display": "'Bricolage Grotesque'", "text": "'Atkinson Hyperlegible Next'", "numeric": "'Atkinson Hyperlegible Mono'"}
    rows = []
    for k, (f, s, lh, w, ls) in {**P.TYPE, **P.TYPE_EXT}.items():
        sample = {"numeric": "0:42 · −12 dB" if s < 30 else "0:42"}.get(f, "Città più però")
        sz = min(s, 44)
        rows.append(f'<div class="r"><span>{k}<br>{s}/{lh} sp · {w}</span><span style="font:{w} {sz}px/{min(lh,52)}px {fam[f]};white-space:nowrap">{sample}</span></div>')
    return '<h2 class="sect">Type scale (pairing A) · sp sizes, Italian accents shown</h2><div class="spec">' + "".join(rows) + '</div>'


# =====================================================================================
# v3 overrides
# =====================================================================================
PAIRINGS["A"]["vd"] = "'wdth' 75"   # Bricolage Grotesque condensed: gear-panel lettering

V3_ICONS = {
 # signal-chain connector (replaces the arrow glyph): a short cable run ending in a jack plug
 "chain": '<path d="M2 12h12"/><path d="M14 8.5h4v7h-4z" class="f"/><path d="M18 12h4"/>',
 # range ends (replaces the double-arrow glyph): two opposed carets on a bar
 "range": '<path d="M3.5 12h17"/><path d="M7.5 8l-4 4 4 4M16.5 8l4 4-4 4"/>',
 # Toned: a 1x12 speaker cab (square + cone); replaces the v2 bolt
 "cab": '<rect x="3.5" y="3.5" width="17" height="17" rx="1"/><circle cx="12" cy="12" r="5.2"/><circle cx="12" cy="12" r="1.6" class="f"/>',
 # Original: a hand-drawn squiggle (the raw take)
 "raw": '<path d="M2.5 13c1.6-4.5 3-5.2 4.3-1.2 1.2 3.8 2.6 4.6 4-.3 1.3-4.6 2.8-5.4 4.2-.8 1.2 3.6 2.6 4.2 3.8 1.5L21.5 11"/>',
 "down": '<path d="M6 9l6 6 6-6"/>',
 # chicken-head pointer knob
 "knob": '<circle cx="12" cy="13" r="7.5"/><path d="M12 13V3.5"/><path d="M4.2 20.8l1.5-1.5M19.8 20.8l-1.5-1.5"/>',
}
_ic_v2 = ic
def ic(name, size=24, cls="ico"):
    if name in V3_ICONS:
        return f'<svg class="{cls}" width="{size}" height="{size}" viewBox="0 0 24 24" aria-hidden="true">{V3_ICONS[name]}</svg>'
    return _ic_v2(name, size, cls)

def wave(w=320, h=72, n=64, seed=3, played=0.0, mode="solid", head=False):
    """v3: square-ended bars, playhead with a flat tape-head cap."""
    r = random.Random(seed); bw = w / n; out = []
    for i in range(n):
        env = 0.22 + 0.78 * abs(math.sin(i / 7.0)) * (0.55 + 0.45 * r.random())
        bh = max(4, env * (h - 8)); x = i * bw + 1.0; y = (h - bh) / 2
        st = "p" if i / n < played else "u"
        cls = {"solid": f"wt {st}", "outline": f"wo {st}", "live": "wl"}[mode]
        out.append(f'<rect class="{cls}" x="{x:.1f}" y="{y:.1f}" width="{bw-2:.1f}" height="{bh:.1f}"/>')
    ph = ""
    if head:
        px = played * w
        ph = f'<rect class="phk" x="{px-5:.1f}" y="0" width="10" height="5"/><line class="ph" x1="{px:.1f}" y1="5" x2="{px:.1f}" y2="{h}"/>'
    return f'<svg class="wave" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="waveform">{"".join(out)}{ph}</svg>'

def appbar(title, back=True, action=True):
    b = f'<span class="icb">{ic("back")}</span>' if back else '<span class="icb hide"></span>'
    a = f'<span class="icb">{ic("more")}</span>' if action else '<span class="icb hide"></span>'
    return f'<div class="appbar v3">{b}<span class="icb sp"></span>{a}</div><h1 class="ttl d">{title}</h1>'

def meter(fill=0.62, segs=24, hot_from=0.78):
    cells = []
    for i in range(segs):
        f = (i + 0.5) / segs
        c = "hot" if f >= hot_from else ("on" if f <= fill else "off")
        cells.append(f'<i class="{c}"></i>')
    return f'<div class="ladder" role="meter" aria-label="Input level">{"".join(cells)}</div>'

def s2_record():
    return frame("S2", "Record", "Recording · phone may be processing the mic", appbar("New take", action=False) + f'''
<div class="pad">
  <div class="info v3">{ic("info", 20)}<div><b>This phone may be processing your mic</b><br>Auto-level or noise reduction may still be on, so your take can sound flatter than in the room.</div></div>
  <div class="hint tape" role="note">{ic("fork", 20)}<span>Tune up first, drive exaggerates sour notes</span><button class="x" aria-label="Dismiss hint">{ic("close", 20)}</button></div>
  <div class="stage v3"><i class="screw a"></i><i class="screw b"></i><i class="screw c"></i><i class="screw d"></i>
    <div class="rec-badge"><span class="led rec"></span> Recording</div>
    <div class="timer n">0:42</div>
    <div class="grille">{wave(w=276, h=52, n=56, seed=3, mode="live")}</div>
    <div class="meter-l"><span>Input level</span><span class="hot-l">too loud zone {ic("down", 16)}</span></div>
    {meter()}
  </div>
</div>
<div class="bottom-c v3">
  <button class="recbtn" aria-label="Stop recording"><span class="sq"></span></button>
  <div class="tiny strong">Stop</div>
</div>''', "s2-record")

def s4():
    return frame("S4", "Sound", "Main screen · playing the toned version", appbar("Take 3") + f'''
<div class="pad">
  <div class="stampwrap"><span class="stamp">AMP-SIM PREVIEW</span></div>
  <div class="track3">{wave(w=320, seed=3, played=0.48, mode="solid", head=True)}<span class="corner v3">Playing: Toned</span></div>
  <div class="ab" role="radiogroup">
    <span class="sg o">{ic("raw", 20)} Original</span><span class="sg t on"><span class="led toned"></span>{ic("cab", 18)} Toned</span>
  </div>
  <div class="cap v3">Amp-style preset on your acoustic recording</div>
  <div class="trow v3 n"><button class="play on" aria-label="Pause">{ic("pause", 26)}</button><span class="tnow">0:20</span><span class="tsep"></span><span>0:42</span></div>
  <div class="sec v3"><span>Tone</span></div>
  <div class="listrow v3">{ic("knob", 24)}<span class="lcol"><span class="lt">Amp-style preset</span><span class="sub">Gain 0 dB · Drive 6 · Speaker · EQ Mid +1 · Guard</span></span>{ic("chev", 22)}</div>
  <div class="later-box v3"><b>Later</b> (not in Demo v0): Clean / Crunch / Ambient presets · Clean{ic("range",14,"ico rg")}Driven, Bright{ic("range",14,"ico rg")}Warm, Dry{ic("range",14,"ico rg")}Spacious sliders (Phase 9)</div>
</div>
<div class="bottom"><button class="btn filled wide">Export</button></div>''', "s4-sound")

def block(name, rows, sub="", locked=False):
    sw = (f'<span class="lock v3">{ic("lock", 13)} Always on</span>' if locked
          else '<span class="foot"><span class="led on"></span><span class="sw v3 on"><span></span></span><span class="swl">On</span></span>')
    rr = "".join(f'<div class="sl"><span class="pn">{a}</span><div class="track v3"><div class="ticks"></div><div class="tfill" style="width:{v}%"></div><div class="thumb" style="left:{v}%"></div></div><span class="pv n">{t}</span></div>' for a, v, t in rows)
    return f'<div class="blk v3"><div class="bh"><b>{name}</b><span class="bs">{sub}</span>{sw}</div>{rr}</div>'
def later(name, sub): return f'<div class="blk v3 later" aria-disabled="true"><div class="bh"><b>{name}</b><span class="bs">{sub}</span><span class="ltag v3">Later</span></div></div>'

def s5():
    flow = ic("chain", 16, "ico ch").join(f"<span>{x}</span>" for x in ["Input gain", "Drive", "Speaker", "EQ", "Output guard"])
    return frame("S5", "Tone", "Bottom sheet over Sound · Demo v0 chain", '<div class="scrim">' + appbar("Take 3") + '</div>' + f'''
<div class="sheet v3"><div class="handle"></div>
  <div class="shead"><b class="d">Amp-style preset</b><span class="link">Reset</span></div>
  <div class="flowline v3" aria-label="Input gain, then Drive, then Speaker, then EQ, then Output guard">{flow}</div>''' +
  block("Input gain", [("Gain", 50, "0 dB")], "level going into the amp") +
  block("Drive", [("Drive", 60, "6")], "how hard the amp is pushed") +
  block("Speaker", [], "the amp’s speaker cabinet", locked=True) +
  block("EQ", [("Bass", 50, "0"), ("Mid", 55, "+1"), ("Treble", 45, "−1")]) +
  block("Output guard", [], "stops the export from clipping", locked=True) +
  '<div class="sec v3 mt"><span>Coming later</span></div>' + later("Echo", "delay") + later("Chorus", "") + later("Room", "reverb") + '</div>', "s5-tone")

KEY = [s2_record, s4, s5]

CSS += r"""
/* ---------------- v3: gear, not template ---------------- */
.appbar.v3{height:48px}.icb.sp{flex:1;visibility:hidden}
.ttl{margin:0 20px;font-size:34px;line-height:36px;font-weight:800;letter-spacing:-.5px;color:var(--on-surface);padding-bottom:8px;border-bottom:2px solid var(--rule-strong)}
.pad{gap:12px;padding-top:12px}
.info.v3{background:transparent;color:var(--on-surface);border-radius:0;padding:0 0 10px;border-bottom:1px solid var(--rule)}
.info.v3 .ico{color:var(--info-accent)}
.hint.tape{background:var(--tape);color:var(--on-tape);border-radius:0;transform:rotate(-0.8deg);margin:0 2px;
  clip-path:polygon(0 6%,2% 0,4% 5%,6% 0,96% 0,98% 6%,100% 0,99% 35%,100% 62%,98.8% 100%,6% 100%,4% 94%,2% 100%,0 96%,1% 50%);
  box-shadow:inset 0 -2px 0 var(--tape-edge)}
.stage.v3{border-radius:6px;align-items:stretch;position:relative;padding:14px 18px 18px;gap:4px}
.screw{position:absolute;width:7px;height:7px;border-radius:50%;background:var(--grille-weave);box-shadow:inset 0 0 0 1.5px var(--grille-weave-alt)}
.screw::after{content:"";position:absolute;left:1px;right:1px;top:3px;height:1px;background:var(--meter-panel)}
.screw.a{left:7px;top:7px}.screw.b{right:7px;top:7px}.screw.c{left:7px;bottom:7px}.screw.d{right:7px;bottom:7px}
.stage.v3 .rec-badge{font-size:14px;letter-spacing:1.4px;text-transform:uppercase}
.led{width:9px;height:9px;border-radius:50%;display:inline-block;flex:none}
.led.rec{background:var(--meter-hot)}
.led.on{background:var(--led-on)}.led.toned{background:var(--led-toned)}.led.off{background:var(--led-off)}
.stage.v3 .timer{font-size:72px;line-height:72px;font-weight:600;letter-spacing:-2px;margin:2px 0 6px}
.grille{border-radius:2px;padding:6px 0;display:flex;justify-content:center;background-color:var(--grille-weave-alt);
  background-image:repeating-linear-gradient(45deg,var(--grille-weave) 0 1.5px,transparent 1.5px 4px),repeating-linear-gradient(-45deg,var(--grille-weave) 0 1.5px,transparent 1.5px 4px)}
.wl{fill:var(--on-meter-panel);opacity:1}
.meter-l{font-size:13px;letter-spacing:.6px;margin-top:8px}.hot-l{display:inline-flex;align-items:center;gap:2px}
.ladder{display:grid;grid-template-columns:repeat(24,1fr);gap:2px;height:20px}
.ladder i{background:var(--meter-track)}.ladder i.on{background:var(--meter-safe)}
.ladder i.hot{background:repeating-linear-gradient(-45deg,var(--meter-hot) 0 3px,var(--meter-track) 3px 5px)}
.bottom-c.v3{flex-direction:row;justify-content:center;gap:14px}
.stampwrap{display:flex}
.stamp{font:800 12px/16px var(--ft);letter-spacing:2px;color:var(--stamp);border:2px solid var(--stamp);padding:3px 8px 2px;transform:rotate(-2deg);margin:2px 0 0 2px}
.track3{position:relative;border-top:2px solid var(--rule-strong);border-bottom:1px solid var(--rule);padding:28px 0 8px;display:flex;justify-content:center}
.corner.v3{left:0;right:auto;top:6px;background:transparent;color:var(--on-surface);border-radius:0;padding:0;font-size:12px;letter-spacing:.4px}
.wt.u{opacity:.42}
.ab{display:flex;height:52px;border:2px solid var(--rule-strong)}
.ab .sg{border:none;border-radius:0;background:var(--surface-container-lowest)}
.ab .sg.on{border:none;border-left:2px solid var(--rule-strong);background:var(--tertiary-container)}
.ab .led{margin-right:4px}
.cap.v3{text-align:left;margin-top:-6px}
.trow.v3{justify-content:flex-start;gap:12px;padding:0}.trow.v3 .tnow{color:var(--on-surface);font-weight:600;font-size:16px}
.tsep{flex:1;height:1px;background:var(--rule)}
.play{border-radius:4px}
.sec.v3{display:flex;align-items:center;gap:10px;font-size:12px;line-height:16px;letter-spacing:1.2px;text-transform:uppercase;color:var(--on-surface-variant)}
.sec.v3::after{content:"";flex:1;height:1px;background:var(--rule)}
.listrow.v3{background:transparent;border-radius:0;padding:4px 0;border-bottom:1px solid var(--rule)}
.later-box.v3{border:none;border-radius:0;padding:0;background:transparent}
.ico.rg{vertical-align:-3px;margin:0 2px;color:var(--on-surface-variant)}
.btn{border-radius:4px}.btn.wide{border-radius:4px;letter-spacing:1.2px;text-transform:uppercase;font-size:15px}
.sheet.v3{border-radius:8px 8px 0 0;gap:0;padding-top:4px}
.sheet.v3 .shead b{font-size:28px;line-height:30px;font-weight:800;letter-spacing:-.3px}
.flowline.v3{display:flex;flex-wrap:wrap;align-items:center;gap:2px 3px;padding:6px 0 8px;border-bottom:2px solid var(--rule-strong);margin-bottom:2px}
.ico.ch{color:var(--on-surface-variant)}
.blk.v3{background:transparent;border:none;border-radius:0;border-bottom:1px solid var(--rule);padding:5px 0 4px}
.foot{display:inline-flex;align-items:center;gap:6px}
.sw.v3{width:34px;height:20px;border-radius:3px;background:var(--on-surface)}.sw.v3 span{top:3px;left:17px;width:14px;height:14px;border-radius:2px;background:var(--surface)}
.swl{color:var(--on-surface)}
.track.v3{height:4px;border-radius:0;background:var(--surface-container-highest);margin:0 6px}
.track.v3::after{content:"";position:absolute;right:-1px;top:-6px;width:1px;height:16px;background:var(--fader-tick)}
.track.v3 .ticks{position:absolute;left:0;right:-1px;top:-6px;height:16px;background:repeating-linear-gradient(90deg,var(--fader-tick) 0 1px,transparent 1px 10%)}
.track.v3 .tfill{border-radius:0}
.track.v3 .thumb{top:-9px;width:12px;height:22px;border-radius:2px;margin-left:-6px;background:var(--fader-cap);border:none}
.track.v3 .thumb::after{content:"";position:absolute;left:2px;right:2px;top:10px;height:2px;background:var(--fader-cap-line)}
.lock.v3{border-radius:2px;background:transparent;border:1.5px solid var(--on-surface-variant);color:var(--on-surface);padding:1px 7px}
.blk.v3.later{border-bottom:1px dashed var(--rule)}
.ltag.v3{background:transparent;border-radius:0;letter-spacing:1.2px;text-transform:uppercase;padding:0}
.sec.v3.mt{margin-top:12px;margin-bottom:2px}
"""

if __name__ == "__main__":
    head = ('<header><h1>Riffinery · Visual language v3 · Record, Sound, Tone (pairing A, condensed display)</h1><p class="lead">'
            'Layouts and copy are wireframes v1.2, unchanged. v3 swaps the template look for hardware cues: ink rules instead of rounded tinted cards, '
            'a faceplate with grille cloth for the live take, a segmented LED meter, a joined A/B selector, faders with a scale, tape and stamp labels. '
            'Colours generated by src/palette_v3.py. Fonts SIL OFL 1.1, embedded. 2026-11-19.</p></header>')
    body = (head + '<h2 class="sect">Light</h2>' + row("A", "light", KEY, "v3-light")
            + '<h2 class="sect">Dark</h2>' + row("A", "dark", KEY, "v3-dark"))
    (D / "mockups-v3.html").write_text(page("Riffinery — visual language v3", body, ["A"], embed=True), encoding="utf-8")
    print("ok")
