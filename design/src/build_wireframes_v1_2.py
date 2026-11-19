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

def frame(fid, name, state, body, notes, slug=""):
    li = "".join(f"<li>{n}</li>" for n in notes)
    return f'''<section class="col" data-slug="{slug}"><div class="lab"><b>{fid}</b> {name}<br><span class="st">{state}</span></div>
<div class="phone"><div class="screen">{statusbar()}{body}</div><div class="nav"></div></div>
<ol class="notes">{li}</ol></section>'''

chips = lambda sel: '<div class="chips">' + "".join(
    f'<span class="chip{" on" if c==sel else ""}">{"✓ " if c==sel else ""}{c}</span>' for c in ["Clean","Crunch","Ambient"]) + '</div>'

# ---------- frames (v1.2: Demo v0 = amp-sim preview, speaker in) ----------
F = []

F.append(frame("S1", "Takes", "Empty state (first run)",
appbar("Riffinery", back=False) + '''
<div class="empty">
  <svg width="96" height="96" viewBox="0 0 96 96" aria-hidden="true"><circle cx="48" cy="48" r="44" fill="#E8DEF8"/><path d="M40 28v30a8 8 0 1 1-4-7V32l20-6v26a8 8 0 1 1-4-7V30z" fill="#6750A4"/></svg>
  <h2>No takes yet</h2>
  <p>Play something on your acoustic.<br>Then hear it in an amp-sim preview.</p>
</div>
<div class="stack">
  <button class="btn filled big"><span class="dot"></span> Record a take</button>
  <button class="btn outlined">⤓ Import audio (WAV, M4A)</button>
</div>
<div class="tiny">Recent takes appear here.</div>
''', ["Empty state <i>is</i> the onboarding: no carousel, no account.",
      "Demo v0 entry points: Record (unprocessed mic) or Import WAV/M4A via the system picker.",
      "Once takes exist, this becomes a simple recent list (name, length, date)."], "s1-takes"))

F.append(frame("S2", "Record", "Recording · phone may be processing the mic",
appbar("New take", action="") + f'''
<div class="pad">
  <div class="info"><b>ⓘ This phone may be processing your mic</b><br>Auto-level or noise reduction may still be on, so your take can sound flatter than in the room.</div>
  <div class="hint" role="note"><span>🎸 Tune up first, drive exaggerates sour notes</span><button class="x" aria-label="Dismiss hint">✕</button></div>
  <div class="rec-badge"><span class="dot red"></span> Recording</div>
  <div class="timer">0:42</div>
  <div class="card wavecard">{wave(seed=3, played=0)}</div>
  <div class="meter-l" style="display:flex;justify-content:space-between"><span>Input level</span><span style="color:#B3261E;font-weight:600">too loud zone ▾</span></div>
  <div class="meter"><div class="mfill" style="width:62%"></div><div class="mhot" aria-hidden="true"></div></div>
</div>
<div class="bottom-c">
  <button class="recbtn stop" aria-label="Stop recording"><span class="sq"></span></button>
  <div class="tiny">Stop</div>
</div>
''', ["Records with the <b>unprocessed</b> mic source when the phone offers it.",
      "The banner appears if the unprocessed source is unsupported <b>or</b> AGC/noise suppression can’t be disabled. Copy: “This phone may be processing your mic”.",
      "We never claim processing is definitely off. When the phone reports all clear, we show <i>no</i> banner, not a “processing off” badge.",
      "One-line, dismissible hint: “Tune up first, drive exaggerates sour notes”. ✕ is a 48dp target, and once dismissed it stays hidden. No in-app tuner.",
      "Red dot + the word “Recording” + timer: never colour alone. Stop is 72dp."], "s2-record"))

F.append(frame("S2", "Record", "Review: hear the untouched take",
appbar("Take 3", action="⋮") + f'''
<div class="pad">
  <div class="tag">Original · untouched</div>
  <div class="card wavecard">{wave(seed=3, played=0.35)}</div>
  <div class="trow"><span>0:15</span><button class="play" aria-label="Play">▶</button><span>0:42</span></div>
  <div class="warn"><b>⚠ Too loud in places</b><br>Some parts may crackle. Try again a bit further away?<div class="wact"><span>Use anyway</span><span>Re-record</span></div></div>
  <div class="card soft left">Next: an <b>amp-style preset</b> (input gain, drive, speaker, EQ, output guard). You can tweak it after.</div>
</div>
<div class="bottom">
  <button class="btn text">Re-record</button>
  <button class="btn filled">Apply tone</button>
</div>
''', ["Plan step 2: listen to the original before anything is applied.",
      "Clipping is <b>warned</b>, never silently fixed (audio contract).",
      "Demo v0 has one amp-style preset, so there's no preset picker. Clean/Crunch/Ambient chips come later.",
      "<b>Label: “Apply tone”.</b> “Convert” only in the later MVP, after the Phase 4 gate."], "s2-review"))

F.append(frame("S3", "Applying tone", "Processing (indeterminate until real progress exists)",
appbar("Applying tone", action="") + '''
<div class="pad center">
  <svg width="88" height="88" viewBox="0 0 88 88" aria-hidden="true"><circle cx="44" cy="44" r="36" fill="none" stroke="#E8DEF8" stroke-width="8"/><path d="M44 8a36 36 0 0 1 36 36" fill="none" stroke="#6750A4" stroke-width="8" stroke-linecap="round"/></svg>
  <h3>Applying the amp-style preset</h3>
  <ul class="steps">
    <li class="done">✓ Preparing your take</li>
    <li class="now">● Applying gain, drive, speaker, EQ, guard</li>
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
      "Later MVP adds a “Converting to electric” step, but only after a model passes the Phase 4 gate.",
      "Cancel is always available; the original is never touched."], "s3-applying-tone"))

F.append(frame("S4", "Sound", "Main screen · playing the toned version",
appbar("Take 3", action="⋮") + f'''
<div class="pad">
  <div class="preview-badge">AMP-SIM PREVIEW</div>
  <div class="card wavecard rel">{wave(seed=3, played=0.48, pcolor="#6750A4")}<span class="corner">Playing: Toned</span></div>
  <div class="seg" role="radiogroup">
    <span class="sg">〰 Original</span><span class="sg on">✓ ϟ Toned</span>
  </div>
  <div class="cap">Amp-style preset on your acoustic recording</div>
  <div class="trow"><span>0:20</span><button class="play" aria-label="Pause">❚❚</button><span>0:42</span></div>
  <div class="sec">Tone</div>
  <div class="listrow">🎚 Amp-style preset<span class="sub">Gain 0 dB · Drive 6 · Speaker · EQ Mid +1 · Guard</span><span class="chev">›</span></div>
  <div class="later-box"><b>Later</b> (not in Demo v0): Clean / Crunch / Ambient presets · Clean↔Driven, Bright↔Warm, Dry↔Spacious sliders (Phase 9)</div>
</div>
<div class="bottom"><button class="btn filled wide">Export</button></div>
''', ["<b>A/B is a toggle, not a screen.</b> Original vs Toned. Switching keeps the playhead position.",
      "A/B cues: text + icon + checkmark + “Playing:” label + haptic. Colour is never the only cue.",
      "Persistent “Amp-sim preview” badge + caption: Demo v0 never implies conversion.",
      "Tapping the preset row opens the Tone sheet (S5)."], "s4-sound"))

def block(name, on, rows, sub="", locked=False):
    if locked:
        sw = '<span class="lock">Always on</span>'
    else:
        sw = f'<span class="sw{" on" if on else ""}"><span></span></span><span class="swl">{"On" if on else "Off"}</span>'
    rr = "".join(f'<div class="sl sm"><span class="pn">{a}</span><div class="track"><div class="thumb" style="left:{v}%"></div></div><span class="pv">{t}</span></div>' for a, v, t in rows)
    return f'<div class="blk"><div class="bh"><b>{name}</b><span class="bs">{sub}</span>{sw}</div>{rr}</div>'

def later(name, sub):
    return f'<div class="blk later" aria-disabled="true"><div class="bh"><b>{name}</b><span class="bs">{sub}</span><span class="ltag">Later</span></div></div>'

F.append(frame("S5", "Tone", "Bottom sheet over Sound · Demo v0 chain",
'<div class="scrim">' + appbar("Take 3") + '</div>' + '''
<div class="sheet">
  <div class="handle"></div>
  <div class="shead"><b>Amp-style preset</b><span class="link">Reset</span></div>
  <div class="flowline">Input gain → Drive → Speaker → EQ → Output guard</div>''' +
  block("Input gain", True, [("Gain", 50, "0 dB")], "level going into the amp") +
  block("Drive", True, [("Drive", 60, "6")], "how hard the amp is pushed") +
  block("Speaker", True, [], "the amp’s speaker cabinet", locked=True) +
  block("EQ", True, [("Bass", 50, "0"), ("Mid", 55, "+1"), ("Treble", 45, "−1")]) +
  block("Output guard", True, [], "stops the export from clipping", locked=True) +
  '<div class="sec mt">Coming later</div>' +
  later("Echo", "delay") + later("Chorus", "") + later("Room", "reverb") + '''
</div>''', ["<b>Demo v0 chain:</b> Input gain → Drive → Speaker → EQ → Output guard, in the plan’s fixed order (amp/drive → cab → EQ).",
            "<b>Speaker</b> is a fixed in-house cabinet, shown as “Always on” with no controls, like Output guard. No third-party sounds, and no file or IR wording in the UI.",
            "Output guard (the limiter) is “Always on”: a safety stage, not a tone choice.",
            "Echo, Chorus and Room are <b>marked “Later”</b>: greyed, no controls, not focusable as controls (TalkBack reads “Echo, coming later”).",
            "Musician words only: no “IR”, “limiter ceiling”, “HPF”."], "s5-tone"))

F.append(frame("S6", "Export", "Bottom sheet over Sound · toned + dry WAV",
'<div class="scrim">' + appbar("Take 3") + '<div style="height:120px"></div></div>' + '''
<div class="sheet">
  <div class="handle"></div>
  <div class="shead"><b>Export</b></div>
  <div class="cb on">☑ <span>Toned (WAV) <i>· amp-sim preview</i></span></div>
  <div class="cb on dry">☑ <span>Dry original (WAV)<br><i>Exactly as recorded, at its own sample rate</i></span></div>
  <div class="cb later"><span>☐</span> <span>Production recipe</span><span class="ltag">Later (Phase 9)</span></div>
  <div class="files">
    take-3_toned_amp-sim-preview.wav<br>take-3_dry.wav
  </div>
  <div class="fmt"><b>Toned:</b> WAV · <i>rate/bit depth set in Audio ML task A4</i><br><b>Dry:</b> your original take, unchanged · e.g. 48 kHz, as recorded</div>
  <div class="bottom in">
    <button class="btn outlined">⤓ Save to device</button>
    <button class="btn filled">⇪ Share</button>
  </div>
</div>''', ["<b>Demo v0 export = toned WAV + dry WAV.</b> Both are on by default, so the musician can A/B anywhere.",
            "Production recipe is shown but disabled and tagged “Later (Phase 9)”.",
            "File names carry “amp-sim-preview”, so the label travels with the audio.",
            "<b>Dry = the original take exactly as recorded</b>, at its own sample rate: no resampling, mono mix or gain change.", "Toned export rate is deferred to the Audio ML Engineer’s A4 task. The UI shows the real value, with no silent upsampling. Android Sharesheet + system “Save as”."], "s6-export"))

F.append(frame("—", "Errors & permission", "Reference states (shown as cards)",
appbar("States", back=False, action="") + '''
<div class="pad">
  <div class="ecard"><b>🎙 Riffinery needs the mic to record</b><p>Only used while you record. You can still import a file.</p><div class="wact"><span>Import instead</span><span class="pri">Allow</span></div></div>
  <div class="ecard"><b>Recording stopped: a call came in</b><p>Your take up to 0:42 is saved.</p><div class="wact"><span>Discard</span><span class="pri">Keep</span></div></div>
  <div class="ecard"><b>We didn’t hear any guitar</b><p>Check the mic isn’t covered and try again.</p><div class="wact"><span class="pri">Try again</span></div></div>
  <div class="ecard"><b>Couldn’t finish applying tone</b><p>Your original is untouched.</p><div class="wact"><span>Back</span><span class="pri">Try again</span></div></div>
  <div class="ecard"><b>This take is too long for this phone</b><p>Try a take under N s <i>(N from device benchmark)</i>.</p></div>
  <div class="snack">Couldn’t open that file. Riffinery reads WAV and M4A.</div>
</div>
''', ["Every error says what happened, that the original is safe, and one next step.",
      "Mic permission is asked in context, with import as a fallback.",
      "Interruptions (calls, unplugging, backgrounding) come from Task 7.1’s test list."], "states-errors"))

# ---------- flow diagram ----------
nodes = [("S1","Takes","Record / Import"),("S2","Record","+ review original"),("S3","Apply tone","processing"),
         ("S4","Sound","listen · A/B Original/Toned"),("S6","Export","toned + dry WAV")]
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
           f'<text x="{x4+100}" y="194" text-anchor="middle" class="fn">S5 · Tone</text><text x="{x4+100}" y="214" text-anchor="middle" class="fs">bottom sheet</text>'
           f'<line x1="{x4+90}" y1="124" x2="{x4+90}" y2="164" stroke="#49454F" stroke-width="2" marker-end="url(#ar)"/>'
           f'<line x1="{x4+110}" y1="166" x2="{x4+110}" y2="128" stroke="#49454F" stroke-width="2" marker-end="url(#ar)"/>')
# loop back S4 -> S3 when changing preset? (DSP re-render inline). Show S1 resume -> S4
x1=xs[0]
svg.append(f'<path d="M{x1+100} 40 C {x1+100} 22, {x4+100} 22, {x4+100} 36" fill="none" stroke="#6750A4" stroke-width="2" stroke-dasharray="5 4" marker-end="url(#ar)"/>'
           f'<text x="{(x1+x4)/2+100}" y="13" text-anchor="middle" class="fs pur">reopen a recent take → straight to Sound</text>')
x6=xs[4]
svg.append(f'<text x="{x6+100}" y="150" text-anchor="middle" class="fs">recipe: later (Phase 9)</text>')
x3=xs[2]
svg.append(f'<text x="{x3+100}" y="150" text-anchor="middle" class="fs">Demo v0: “Apply tone”</text><text x="{x3+100}" y="168" text-anchor="middle" class="fs">later MVP, post-Phase 4 only: “Convert”</text>')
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
.info{background:#E8F0FE;border:1px solid #7BA3E0;border-radius:12px;padding:10px 12px;font-size:12.5px;line-height:1.4;color:#0B2A55}
.preview-badge{align-self:flex-start;font-size:11px;font-weight:700;letter-spacing:.8px;border:1.5px solid #7D5700;color:#7D5700;border-radius:6px;padding:2px 8px}
.later-box{border:1.5px dashed #B0A7C0;border-radius:12px;padding:8px 10px;font-size:11.5px;color:#625B71;line-height:1.4}
.blk.later{background:#EFEDF1;border:1px dashed #B0A7C0}.blk.later b{color:#79747E}
.ltag{font-size:11px;font-weight:700;color:#625B71;background:#E6E0E9;border-radius:6px;padding:2px 8px;margin-left:auto}
.lock{font-size:11px;font-weight:600;color:#1D1B20;background:#E8DEF8;border-radius:6px;padding:2px 8px}
.cb.later{color:#79747E;font-weight:400}.cb.later .ltag{margin-left:auto}
.files{background:#fff;border:1px solid #E6E0E9;border-radius:12px;padding:10px 12px;font:12px "DejaVu Sans Mono",monospace;line-height:1.7}
.sec.mt{margin-top:6px}.soft.left{text-align:left;line-height:1.45}
.hint{display:flex;align-items:center;justify-content:space-between;background:#F3EDF7;border-radius:12px;padding:0 0 0 12px;font-size:12.5px;min-height:48px;white-space:nowrap}
.x{width:48px;height:48px;border:none;background:transparent;font-size:16px;color:#49454F}
.cb.dry{align-items:flex-start;padding-top:8px;line-height:1.35}
.fmt{line-height:1.5}
.version{display:inline-block;background:#6750A4;color:#fff;border-radius:8px;padding:2px 10px;font-size:14px;vertical-align:middle}
'''

html = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Riffinery — Demo v0 wireframes v1.2 (Android)</title><style>{CSS}</style></head><body>
<header><h1>Riffinery · Demo v0 wireframes <span class="version">v1.2</span> <span style="font-weight:400;color:#625B71">(Android, Material 3, low/mid-fi)</span></h1>
<p class="lead"><b>Demo v0 = amp-sim preview:</b> import WAV/M4A or record with the unprocessed mic → hear the original → <b>“Apply tone”</b> (one amp-style preset: input gain, drive, speaker, EQ, output guard) → A/B <b>Original vs Toned</b> → export <b>toned WAV + dry WAV</b> (dry = original take exactly as recorded). 4 screens + 2 bottom sheets, 360×776dp content. “Convert” appears only in the later MVP, after a model passes the Phase 4 gate. Echo/Chorus/Room and the production recipe are shown as <b>Later</b>.
<br><span class="pill">yellow notes = design decisions</span><span class="pill">dashed / grey “Later” = not in Demo v0</span>v1.2 changes: fixed in-house Speaker added to the chain (always on); “Tune up first” hint on Record; dry WAV = original exactly as recorded. Brief: <code>mvp-ux-v1.md</code>. 2026-11-19.</p></header>
<div class="flow"><h2>Flow</h2>{flow}</div>
<div class="grid">{"".join(F)}</div>
<div class="legend"><h2>Key decisions (v1.2)</h2>
<p><b>One working screen.</b> Listening and A/B (Original vs Toned) live on <i>Sound</i>. The Tone sheet and Export are bottom sheets, so the musician never loses their place.</p>
<p><b>Honest naming.</b> “Apply tone”, “Toned” and a persistent “Amp-sim preview” badge. The words “convert” and “electric conversion” are absent from Demo v0.</p>
<p><b>Honest mic copy.</b> “This phone may be processing your mic” whenever the unprocessed source or AGC/NS disabling isn’t confirmed. We never say processing is off.</p>
<p><b>Honest progress.</b> An indeterminate spinner and the real step names, until the renderer reports genuine progress.</p>
<p><b>Demo v0 chain.</b> Input gain → Drive → Speaker (fixed, always on) → EQ → Output guard (always on). Echo, Chorus and Room are visible as “Later”, with no controls.</p>
<p><b>Export.</b> Toned WAV + dry WAV (the original exactly as recorded, at its own sample rate), both on by default. Production recipe is disabled, “Later (Phase 9)”.</p>
<p><b>Accessible A/B.</b> Text, icon, checkmark, a “Playing:” label and a haptic tick. Targets ≥48dp; Record/Stop is 72dp.</p>
<p><b>Cut.</b> Separate A/B screen, settings, accounts, preset library, pedalboard reordering, analysis screen, trimming, artist presets, live monitoring.</p>
</div></body></html>'''
out = pathlib.Path(__file__).resolve().parent.parent / "wireframes-v1.2.html"
out.write_text(html, encoding="utf-8")
print(out)
