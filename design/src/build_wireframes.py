"""Builds wireframes-v1.html (self-contained). Run: python3 build_wireframes.py"""
import math, random, pathlib
random.seed(7)

def wave(w=312, h=64, n=78, seed=1, played=0.0, color="#49454F", pcolor="#6750A4"):
    r = random.Random(seed)
    bw = w / n
    out = []
    for i in range(n):
        env = 0.25 + 0.75 * abs(math.sin(i / 9.0)) * (0.6 + 0.4 * r.random())
        bh = max(3, env * (h - 6))
        x = i * bw + 1
        c = pcolor if i / n < played else color
        out.append(f'<rect x="{x:.1f}" y="{(h-bh)/2:.1f}" width="{bw-2:.1f}" height="{bh:.1f}" rx="1.5" fill="{c}"/>')
    ph = ""
    if played:
        px = played * w
        ph = f'<line x1="{px:.1f}" y1="0" x2="{px:.1f}" y2="{h}" stroke="#1D1B20" stroke-width="2"/><circle cx="{px:.1f}" cy="4" r="5" fill="#1D1B20"/>'
    return f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="waveform">{"".join(out)}{ph}</svg>'

def statusbar():
    return '<div class="sb"><span>9:41</span><span>▾ ▴ ▮</span></div>'

def appbar(title, back=True, action="⋮"):
    b = '<span class="ic">←</span>' if back else '<span class="ic" style="visibility:hidden">←</span>'
    return f'<div class="appbar">{b}<span class="t">{title}</span><span class="ic">{action}</span></div>'

def frame(fid, name, state, body, notes):
    li = "".join(f"<li>{n}</li>" for n in notes)
    return f'''<section class="col"><div class="lab"><b>{fid}</b> {name}<br><span class="st">{state}</span></div>
<div class="phone"><div class="screen">{statusbar()}{body}</div><div class="nav"></div></div>
<ol class="notes">{li}</ol></section>'''

chips = lambda sel: '<div class="chips">' + "".join(
    f'<span class="chip{" on" if c==sel else ""}">{"✓ " if c==sel else ""}{c}</span>' for c in ["Clean","Crunch","Ambient"]) + '</div>'

# ---------- frames ----------
F = []

F.append(frame("S1", "Takes", "Empty state (first run)",
appbar("Riffinery", back=False) + '''
<div class="empty">
  <svg width="96" height="96" viewBox="0 0 96 96" aria-hidden="true"><circle cx="48" cy="48" r="44" fill="#E8DEF8"/><path d="M40 28v30a8 8 0 1 1-4-7V32l20-6v26a8 8 0 1 1-4-7V30z" fill="#6750A4"/></svg>
  <h2>No takes yet</h2>
  <p>Play something on your acoustic.<br>Then try it through an amp.</p>
</div>
<div class="stack">
  <button class="btn filled big"><span class="dot"></span> Record a take</button>
  <button class="btn outlined">⤓ Import audio (WAV, M4A)</button>
</div>
<div class="tiny">Recent takes appear here.</div>
''', ["Empty state <i>is</i> the onboarding: no carousel, no account.",
      "Two entry points only: Record or Import (system file picker, so it needs no import screen).",
      "Once takes exist, this becomes a simple recent list (name, length, sound, date)."]))

F.append(frame("S2", "Record", "Recording",
appbar("New take", action="") + f'''
<div class="pad">
  <div class="rec-badge"><span class="dot red"></span> Recording</div>
  <div class="timer">0:42</div>
  <div class="card wavecard">{wave(seed=3, played=0)}</div>
  <div class="meter-l">Input level</div>
  <div class="meter"><div class="mfill" style="width:62%"></div><div class="mhot">too loud</div></div>
  <div class="tiny left">Tip: hold the phone ~30 cm from the soundhole. <i class="sug">[suggestion]</i></div>
</div>
<div class="bottom-c">
  <button class="recbtn stop" aria-label="Stop recording"><span class="sq"></span></button>
  <div class="tiny">Stop</div>
</div>
''', ["Red dot <b>plus</b> the word “Recording” plus timer: never colour alone.",
      "Hatched “too loud” zone on the meter warns of clipping <i>before</i> it happens.",
      "Stop button is 72dp: easy to hit with a guitar in your lap.",
      "Call or headset unplug: recording stops and the take so far is kept (see Errors)."]))

F.append(frame("S2", "Record", "Review: hear the untouched take",
appbar("Take 3", action="⋮") + f'''
<div class="pad">
  <div class="tag">Original · untouched</div>
  <div class="card wavecard">{wave(seed=3, played=0.35)}</div>
  <div class="trow"><span>0:15</span><button class="play" aria-label="Play">▶</button><span>0:42</span></div>
  <div class="warn"><b>⚠ Too loud in places</b><br>Some parts may crackle. Try again a bit further away?<div class="wact"><span>Use anyway</span><span>Re-record</span></div></div>
  <div class="sec">Sound</div>
  {chips("Crunch")}
</div>
<div class="bottom">
  <button class="btn text">Re-record</button>
  <button class="btn filled">Apply tone</button>
</div>
''', ["Plan step 2: listen to the original before anything is applied.",
      "Clipping is <b>warned</b>, never silently fixed (audio contract).",
      "Pick one of the plan’s 3 presets here (step 3). Default Crunch.",
      "<b>Demo v0 label: “Apply tone”.</b> “Convert” only after the Phase 4 gate."]))

F.append(frame("S3", "Applying tone", "Processing (indeterminate until real progress exists)",
appbar("Applying tone", action="") + '''
<div class="pad center">
  <svg width="88" height="88" viewBox="0 0 88 88" aria-hidden="true"><circle cx="44" cy="44" r="36" fill="none" stroke="#E8DEF8" stroke-width="8"/><path d="M44 8a36 36 0 0 1 36 36" fill="none" stroke="#6750A4" stroke-width="8" stroke-linecap="round"/></svg>
  <h3>Applying Crunch to Take 3</h3>
  <ul class="steps">
    <li class="done">✓ Preparing your take</li>
    <li class="now">● Applying amp and effects</li>
  </ul>
  <div class="card soft">Your original is kept as is.</div>
  <div class="ghost">
    <div class="glab">Only if the renderer reports real progress (Task 6.1 / 8.1):</div>
    <div class="bar"><div style="width:58%"></div></div>
    <div class="tiny left">58% · about 20 s left</div>
  </div>
</div>
<div class="bottom-c"><button class="btn outlined">Cancel</button></div>
''', ["<b>No fake percentages.</b> Indeterminate spinner + the real step names by default.",
      "Determinate bar (dashed box) only when the pipeline reports real progress.",
      "Post-gate build adds a “Converting to electric” step and the title becomes “Converting”.",
      "Cancel is always available; the original is never touched."]))

F.append(frame("S4", "Sound", "Main screen · playing the processed version",
appbar("Take 3", action="⋮") + f'''
<div class="pad">
  <div class="card wavecard rel">{wave(seed=3, played=0.48, pcolor="#6750A4")}<span class="corner">Playing: With tone</span></div>
  <div class="seg" role="radiogroup">
    <span class="sg">〰 Original</span><span class="sg on">✓ ϟ With tone</span>
  </div>
  <div class="cap">Amp-style tone applied to your acoustic recording</div>
  <div class="trow"><span>0:20</span><button class="play" aria-label="Pause">❚❚</button><span>0:42</span></div>
  <div class="sec">Sound</div>
  {chips("Crunch")}
  <div class="sec">Shape it <i class="sug">Phase 9: only once mappings are validated</i></div>
  <div class="sl"><span>Clean</span><div class="track"><div class="thumb" style="left:62%"></div></div><span>Driven</span></div>
  <div class="sl"><span>Bright</span><div class="track"><div class="thumb" style="left:40%"></div></div><span>Warm</span></div>
  <div class="sl"><span>Dry</span><div class="track"><div class="thumb" style="left:30%"></div></div><span>Spacious</span></div>
  <div class="listrow">⛓ Signal chain<span class="sub">Drive · Amp · Speaker · Tone · Echo · Room</span><span class="chev">›</span></div>
</div>
<div class="bottom"><button class="btn filled wide">Export</button></div>
''', ["<b>A/B is a toggle, not a screen.</b> Switching keeps the playhead, so it's a true same-spot comparison.",
      "A/B cues: text + icon + checkmark + “Playing:” label + haptic. Colour is never the only cue.",
      "Honesty caption says what made version B. Post-gate it reads “Converted to electric, then through the amp”.",
      "Changing tone re-renders only the DSP chain (conversion result cached, Task 8.1)."]))

def block(name, on, rows, sub=""):
    sw = f'<span class="sw{" on" if on else ""}"><span></span></span><span class="swl">{"On" if on else "Off"}</span>'
    rr = "".join(f'<div class="sl sm{"" if on else " off"}"><span class="pn">{a}</span><div class="track"><div class="thumb" style="left:{v}%"></div></div><span class="pv">{t}</span></div>' for a, v, t in rows)
    return f'<div class="blk{"" if on else " dim"}"><div class="bh"><b>{name}</b><span class="bs">{sub}</span>{sw}</div>{rr}</div>'

F.append(frame("S5", "Signal chain", "Bottom sheet over Sound",
'<div class="scrim">' + appbar("Take 3") + '</div>' + '''
<div class="sheet">
  <div class="handle"></div>
  <div class="shead"><b>Signal chain</b><span class="link">Reset to Crunch</span></div>
  <div class="flowline">Drive/Amp → Speaker → Tone → Effects</div>''' +
  block("Drive / Amp", True, [("Drive", 60, "6"), ("Level", 50, "5")], "how hard the amp is pushed") +
  block("Speaker", True, [("Size", 50, "2x12 test cab")]) +
  block("Tone", True, [("Bass", 50, "0"), ("Mid", 55, "+1"), ("Treble", 45, "−1")]) +
  block("Echo", True, [("Time", 40, "320 ms"), ("Mix", 25, "25%")]) +
  block("Chorus", False, [("Depth", 30, "30%")]) +
  block("Room", True, [("Mix", 20, "20%")]) + '''
</div>''', ["Plan’s fixed chain order, shown in musician words (no “IR”, “convolution”, “HPF”).",
            "Each block: on/off switch with the word “On/Off” + 1–3 sliders with value text.",
            "No reordering, no adding pedals: cut as scope creep.",
            "Speaker cabs are the plan’s locally generated test IRs, named descriptively, never after real brands."]))

F.append(frame("S6", "Export", "Bottom sheet over Sound",
'<div class="scrim">' + appbar("Take 3") + '<div style="height:120px"></div></div>' + '''
<div class="sheet">
  <div class="handle"></div>
  <div class="shead"><b>Export</b></div>
  <div class="cb on">☑ <span>With tone (WAV)</span></div>
  <div class="cb">☐ <span>Original (WAV)</span></div>
  <div class="cb on">☑ <span>Production recipe <i>(readable + JSON)</i></span></div>
  <div class="recipe">
    <b>Take 3 · Crunch</b><br>
    Drive 6/10 → Speaker: 2x12 test cab → Tone: Mid +1, Treble −1 → Echo 320 ms, 25% → Room 20%<br>
    <span class="muted">Rebuild in your DAW with a stock amp, cab, EQ, delay, reverb.</span>
  </div>
  <div class="cap left">Settings are approximations to help you rebuild the sound, not the exact gear.</div>
  <div class="fmt">WAV · 48 kHz · 24-bit · mono <i>(real values from pipeline)</i></div>
  <div class="bottom in">
    <button class="btn outlined">⤓ Save to device</button>
    <button class="btn filled">⇪ Share</button>
  </div>
</div>''', ["Two outputs from the plan: the processed WAV + an understandable recipe.",
            "Recipe preview in plain words; JSON travels alongside for DAW users.",
            "Format line shows the <b>real</b> export rate. It may be 32 kHz; no silent upsampling.",
            "Android Sharesheet + system “Save as” replace the plan’s iOS share."]))

F.append(frame("—", "Errors & permission", "Reference states (shown as cards)",
appbar("States", back=False, action="") + '''
<div class="pad">
  <div class="ecard"><b>🎙 Riffinery needs the mic to record</b><p>Only used while you record. You can still import a file.</p><div class="wact"><span>Import instead</span><span class="pri">Allow</span></div></div>
  <div class="ecard"><b>Recording stopped: a call came in</b><p>Your take up to 0:42 is saved.</p><div class="wact"><span>Discard</span><span class="pri">Keep</span></div></div>
  <div class="ecard"><b>We didn’t hear any guitar</b><p>Check the mic isn’t covered and try again.</p><div class="wact"><span class="pri">Try again</span></div></div>
  <div class="ecard"><b>Couldn’t finish applying tone</b><p>Your original is untouched.</p><div class="wact"><span>Back</span><span class="pri">Try again</span></div></div>
  <div class="ecard"><b>This take is too long for this phone</b><p>Try a take under N s <i>(N from Phase 5 benchmark)</i>.</p></div>
  <div class="snack">Couldn’t open that file. Riffinery reads WAV and M4A.</div>
</div>
''', ["Every error says what happened, that the original is safe, and one next step.",
      "Mic permission is asked in context, with import as a fallback.",
      "Interruptions (calls, unplugging, backgrounding) come from Task 7.1’s test list."]))

# ---------- flow diagram ----------
nodes = [("S1","Takes","Record / Import"),("S2","Record","+ review original"),("S3","Apply tone","processing"),
         ("S4","Sound","listen · A/B · shape"),("S6","Export","WAV + recipe")]
W=1500; H=250; bx=40; gap=(W-80-5*200)/4
svg=[f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="flow diagram">',
     '<defs><marker id="ar" markerWidth="10" markerHeight="10" refX="9" refY="5" orient="auto"><path d="M0 0L10 5L0 10z" fill="#49454F"/></marker></defs>']
xs=[]
for i,(a,b,c) in enumerate(nodes):
    x=bx+i*(200+gap); xs.append(x)
    fill = "#E8DEF8" if a!="S3" else "#FFF8E1"
    svg.append(f'<rect x="{x}" y="40" width="200" height="84" rx="16" fill="{fill}" stroke="#79747E"/>'
               f'<text x="{x+100}" y="72" text-anchor="middle" class="fn">{a} · {b}</text>'
               f'<text x="{x+100}" y="98" text-anchor="middle" class="fs">{c}</text>')
    if i:
        svg.append(f'<line x1="{xs[i-1]+200}" y1="82" x2="{x-4}" y2="82" stroke="#49454F" stroke-width="2" marker-end="url(#ar)"/>')
# import shortcut S1 -> S2 review, S5 sheet below S4
x4=xs[3]
svg.append(f'<rect x="{x4}" y="168" width="200" height="60" rx="16" fill="#fff" stroke="#79747E" stroke-dasharray="6 4"/>'
           f'<text x="{x4+100}" y="194" text-anchor="middle" class="fn">S5 · Signal chain</text><text x="{x4+100}" y="214" text-anchor="middle" class="fs">bottom sheet</text>'
           f'<line x1="{x4+90}" y1="124" x2="{x4+90}" y2="164" stroke="#49454F" stroke-width="2" marker-end="url(#ar)"/>'
           f'<line x1="{x4+110}" y1="166" x2="{x4+110}" y2="128" stroke="#49454F" stroke-width="2" marker-end="url(#ar)"/>')
# loop back S4 -> S3 when changing preset? (DSP re-render inline). Show S1 resume -> S4
x1=xs[0]
svg.append(f'<path d="M{x1+100} 40 C {x1+100} 22, {x4+100} 22, {x4+100} 36" fill="none" stroke="#6750A4" stroke-width="2" stroke-dasharray="5 4" marker-end="url(#ar)"/>'
           f'<text x="{(x1+x4)/2+100}" y="13" text-anchor="middle" class="fs pur">reopen a recent take → straight to Sound</text>')
x6=xs[4]
svg.append(f'<text x="{x6+100}" y="150" text-anchor="middle" class="fs">bottom sheet → Android Sharesheet / Save as</text>')
x3=xs[2]
svg.append(f'<text x="{x3+100}" y="150" text-anchor="middle" class="fs">Demo v0: “Apply tone”</text><text x="{x3+100}" y="168" text-anchor="middle" class="fs">post-Phase 4 gate only: “Convert”</text>')
x2=xs[1]
svg.append(f'<text x="{x2+100}" y="150" text-anchor="middle" class="fs">Import skips recording,</text><text x="{x2+100}" y="168" text-anchor="middle" class="fs">lands on the review state</text>')
svg.append('</svg>')
flow="".join(svg)

CSS = '''
*{box-sizing:border-box} body{margin:0;background:#F4F2F7;font-family:Roboto,"Noto Sans","DejaVu Sans",Arial,sans-serif;color:#1D1B20}
header{padding:32px 48px 8px} h1{margin:0;font-size:30px} .lead{color:#49454F;max-width:1400px;font-size:15px;line-height:1.5}
.pill{display:inline-block;background:#FFF8E1;border:1px solid #E0B000;border-radius:8px;padding:2px 8px;font-size:13px;margin-right:6px}
.flow{margin:8px 48px 24px;background:#fff;border-radius:20px;padding:16px 20px;border:1px solid #E0DDE5}
.flow h2,.legend h2{margin:4px 0 8px;font-size:18px}
.fn{font:600 16px Roboto,"DejaVu Sans",sans-serif;fill:#1D1B20}.fs{font:13px Roboto,"DejaVu Sans",sans-serif;fill:#49454F}.pur{fill:#6750A4}
.grid{display:grid;grid-template-columns:repeat(4,384px);gap:40px 36px;padding:0 48px 40px;justify-content:start}
.col{width:384px}.lab{font-size:15px;margin:0 0 8px 4px;min-height:40px}.st{color:#625B71;font-size:13px}
.phone{width:384px;height:824px;border-radius:36px;background:#1D1B20;padding:12px;position:relative}
.screen{width:360px;height:776px;background:#FEF7FF;border-radius:26px;overflow:hidden;position:relative;display:flex;flex-direction:column}
.nav{width:120px;height:5px;border-radius:3px;background:#79747E;margin:9px auto 0}
.sb{height:28px;display:flex;justify-content:space-between;padding:6px 20px 0;font-size:12px;color:#49454F}
.appbar{height:56px;display:flex;align-items:center;padding:0 8px;gap:4px}.appbar .t{flex:1;font-size:20px;padding-left:8px}
.ic{width:48px;height:48px;display:flex;align-items:center;justify-content:center;font-size:20px;color:#49454F}
.pad{padding:8px 20px;flex:1;display:flex;flex-direction:column;gap:10px}.center{align-items:center;text-align:center}
.empty{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:0 32px}
.empty h2{margin:16px 0 4px;font-size:22px;font-weight:500}.empty p{margin:0;color:#49454F;line-height:1.45}
.stack{display:flex;flex-direction:column;gap:12px;padding:0 24px 16px}
.btn{height:48px;border-radius:24px;border:none;font:500 15px Roboto,"DejaVu Sans",sans-serif;padding:0 22px;display:inline-flex;align-items:center;justify-content:center;gap:8px}
.btn.filled{background:#6750A4;color:#fff}.btn.outlined{background:transparent;border:1px solid #79747E;color:#6750A4}.btn.text{background:transparent;color:#6750A4}
.btn.big{height:64px;border-radius:20px;font-size:17px}.btn.wide{width:100%}
.dot{width:12px;height:12px;border-radius:50%;background:#fff;display:inline-block}.dot.red{background:#B3261E}
.tiny{font-size:12px;color:#625B71;text-align:center;padding:0 20px 14px}.tiny.left{text-align:left;padding:0}
.sug{color:#7D5700;font-style:italic;font-size:11px;font-weight:400}
.rec-badge{align-self:center;display:flex;gap:8px;align-items:center;font-weight:600;color:#B3261E;border:2px solid #B3261E;border-radius:16px;padding:4px 14px;margin-top:8px}
.timer{font-size:56px;text-align:center;font-weight:300;letter-spacing:1px}
.card{background:#F3EDF7;border-radius:16px;padding:10px}.wavecard{display:flex;justify-content:center}.rel{position:relative;padding-top:26px}
.corner{position:absolute;right:10px;top:6px;font-size:11px;background:#fff;border-radius:8px;padding:1px 6px;color:#1D1B20}
.meter-l{font-size:12px;color:#49454F;margin-top:6px}
.meter{height:16px;border-radius:8px;background:#E6E0E9;position:relative;overflow:hidden}
.mfill{position:absolute;left:0;top:0;bottom:0;background:#6750A4;border-radius:8px}
.mhot{position:absolute;right:0;top:0;bottom:0;width:22%;background:repeating-linear-gradient(45deg,#F9DEDC 0 4px,#B3261E 4px 6px);font-size:10px;color:#fff;font-weight:700;text-align:center;line-height:16px;text-shadow:0 0 2px #000}
.bottom-c{display:flex;flex-direction:column;align-items:center;gap:6px;padding:12px 0 24px}
.recbtn{width:72px;height:72px;border-radius:50%;border:4px solid #B3261E;background:#fff;display:flex;align-items:center;justify-content:center}
.sq{width:26px;height:26px;background:#B3261E;border-radius:5px}
.tag{align-self:flex-start;font-size:12px;background:#E8DEF8;border-radius:8px;padding:4px 10px}
.trow{display:flex;align-items:center;justify-content:space-between;font-size:12px;color:#49454F;padding:0 4px}
.play{width:56px;height:56px;border-radius:18px;border:none;background:#EADDFF;font-size:20px;color:#21005D}
.warn{background:#FFF8E1;border:1px solid #E0B000;border-radius:12px;padding:10px 12px;font-size:13px;line-height:1.4}
.wact{display:flex;justify-content:flex-end;gap:16px;margin-top:6px;font-weight:600;color:#6750A4;font-size:13px}.wact .pri{color:#fff;background:#6750A4;border-radius:14px;padding:2px 12px}
.sec{font-size:13px;font-weight:600;color:#49454F;margin-top:2px}
.chips{display:flex;gap:8px;flex-wrap:wrap}.chip{height:36px;padding:0 14px;border:1px solid #79747E;border-radius:8px;display:inline-flex;align-items:center;font-size:14px}
.chip.on{background:#E8DEF8;border-color:#E8DEF8;font-weight:600}
.bottom{display:flex;justify-content:space-between;gap:12px;padding:12px 20px 20px;border-top:1px solid #E6E0E9}.bottom.in{border:none;padding:10px 0 0}
.steps{list-style:none;padding:0;margin:4px 0;text-align:left;font-size:14px;line-height:2}.steps .done{color:#49454F}.steps .now{font-weight:600}
.soft{font-size:13px;color:#49454F}
.ghost{border:2px dashed #B0A7C0;border-radius:12px;padding:10px;width:100%;text-align:left;margin-top:auto}
.glab{font-size:11px;color:#7D5700;margin-bottom:6px}.bar{height:8px;border-radius:4px;background:#E8DEF8;overflow:hidden}.bar div{height:100%;background:#6750A4}
.seg{display:flex;border:1px solid #79747E;border-radius:24px;overflow:hidden;height:48px}
.sg{flex:1;display:flex;align-items:center;justify-content:center;font-size:15px}.sg+.sg{border-left:1px solid #79747E}.sg.on{background:#E8DEF8;font-weight:700}
.cap{font-size:12px;color:#625B71;text-align:center;margin-top:-4px}.cap.left{text-align:left}
.sl{display:flex;align-items:center;gap:10px;font-size:12px;color:#49454F;min-height:32px}.sl>span:first-child,.sl>span:last-child{width:54px}.sl>span:last-child{text-align:right}
.track{flex:1;height:4px;background:#E6E0E9;border-radius:2px;position:relative}.thumb{position:absolute;top:-8px;width:20px;height:20px;border-radius:50%;background:#6750A4;margin-left:-10px}
.listrow{display:flex;align-items:center;gap:8px;background:#F3EDF7;border-radius:12px;padding:0 12px;min-height:56px;font-weight:600;font-size:14px;flex-wrap:wrap}
.listrow .sub{font-weight:400;font-size:11px;color:#625B71;flex:1}.chev{font-size:22px;color:#49454F}
.scrim{background:#CAC4D0;opacity:.6}
.sheet{position:absolute;left:0;right:0;bottom:0;top:96px;background:#F7F2FA;border-radius:28px 28px 0 0;padding:8px 18px 14px;display:flex;flex-direction:column;gap:7px;box-shadow:0 -2px 12px rgba(0,0,0,.18)}
.handle{width:32px;height:4px;border-radius:2px;background:#79747E;align-self:center;margin:4px 0 6px}
.shead{display:flex;justify-content:space-between;align-items:center;font-size:18px}.link{font-size:13px;color:#6750A4;font-weight:600}
.flowline{font-size:11px;color:#625B71}
.blk{background:#fff;border-radius:12px;padding:6px 10px 4px}.blk.dim{background:#EFEDF1}
.bh{display:flex;align-items:center;gap:6px;font-size:14px;min-height:30px}.bs{flex:1;font-size:10.5px;color:#625B71}
.sw{width:36px;height:20px;border-radius:10px;background:#E6E0E9;border:2px solid #79747E;position:relative}.sw span{position:absolute;top:2px;left:2px;width:12px;height:12px;border-radius:50%;background:#79747E}
.sw.on{background:#6750A4;border-color:#6750A4}.sw.on span{left:18px;background:#fff}.swl{font-size:11px;width:22px;color:#49454F}
.sl.sm{min-height:24px}.sl.sm .pn{width:46px}.sl.sm .pv{width:84px;font-size:11px}.sl.off .thumb{background:#AEA9B4}
.cb{display:flex;gap:10px;align-items:center;min-height:44px;font-size:15px}.cb.on{font-weight:600}.cb i{font-weight:400;font-size:12px;color:#625B71}
.recipe{background:#fff;border-radius:12px;padding:10px 12px;font-size:12.5px;line-height:1.5;border:1px solid #E6E0E9}.muted{color:#625B71}
.fmt{font-size:12px;color:#49454F}.fmt i{color:#7D5700}
.sheet .bottom{margin-top:auto}
.ecard{background:#fff;border:1px solid #E6E0E9;border-radius:12px;padding:10px 12px;font-size:13px}.ecard p{margin:4px 0 0;color:#49454F}
.snack{background:#322F35;color:#F5EFF7;border-radius:6px;padding:12px 14px;font-size:13px}
.notes{margin:12px 0 0;padding:12px 16px 12px 32px;background:#FFF8E1;border:1px solid #EBD38A;border-radius:12px;font-size:13px;line-height:1.45;color:#3B3000}
.notes li{margin-bottom:4px}
.legend{margin:0 48px 40px;background:#fff;border-radius:20px;padding:16px 24px;border:1px solid #E0DDE5;font-size:14px;line-height:1.55;columns:2;column-gap:48px}
.legend h2{column-span:all}
'''

html = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Riffinery — MVP wireframes v1 (Android)</title><style>{CSS}</style></head><body>
<header><h1>Riffinery · MVP wireframes v1 <span style="font-weight:400;color:#625B71">(Android, Material 3, low/mid-fi)</span></h1>
<p class="lead">Core journey from the plan: record/import → hear the original → apply a tone → listen &amp; A/B → shape the tone → export WAV + recipe. 4 screens + 2 bottom sheets. Phone frames are 360×776dp of content. Labels are for <b>Demo v0</b> (DSP presets over the acoustic): the processing step is <b>“Apply tone”</b>, and <b>“Convert”</b> appears only in the later MVP after a model passes the Phase 4 gate.
<br><span class="pill">yellow notes = design decisions</span><span class="pill">[suggestion] = not in plan</span>Companion brief: <code>mvp-ux-v1.md</code>. 2026-11-19.</p></header>
<div class="flow"><h2>Flow</h2>{flow}</div>
<div class="grid">{"".join(F)}</div>
<div class="legend"><h2>Key decisions</h2>
<p><b>One working screen.</b> Listening, A/B, preset choice and simple shaping all live on <i>Sound</i>. The detailed chain and export are bottom sheets, so the musician never loses their place.</p>
<p><b>Honest naming.</b> Demo v0 says “Apply tone” / “With tone” and captions it as amp-style tone on the acoustic recording. “Convert” / “Electric” copy switches on only after the Phase 4 gate.</p>
<p><b>Honest progress.</b> An indeterminate spinner and the real step names, until the chunked renderer (Task 6.1/8.1) reports genuine progress.</p>
<p><b>Accessible A/B.</b> Text, icon, checkmark, a “Playing:” label and a haptic tick. The playhead is kept on switch. All targets are ≥48dp; Record/Stop is 72dp.</p>
<p><b>Musician language.</b> Drive, Amp, Speaker, Tone, Echo, Chorus, Room. Never IR, convolution, bypass or sample rate (those are only in export details).</p>
<p><b>Cut.</b> Separate A/B screen, settings, accounts, preset library, pedalboard reordering, analysis screen, trimming, artist presets, live monitoring.</p>
</div></body></html>'''
out = pathlib.Path(__file__).resolve().parent.parent / "wireframes-v1.html"
out.write_text(html, encoding="utf-8")
print(out)
