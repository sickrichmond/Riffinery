"""Knob interaction spec sheet (v5, blue palette, EQ +-12 and Drive 0-10 / 0.5 / default 3 placeholders) -> ../v5/knob-spec-v5.png. Drawn in Stompbox tokens; the same rules apply to Sleeve rulers and Grid step rows (horizontal drag)."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build_mockups_v5 as B5, palette_v5 as P5
B = B5.B
from playwright.sync_api import sync_playwright
D = pathlib.Path(__file__).resolve().parent.parent; V = D / "v5"
S = P5.SCHEME; K = B.knob; F = B.frac; PR = B.PARAMS
B.SCALE = 1
def big(name, val=None, size=150): return K(F(name, val), size, name, F(name, PR[name][3]))
def finger(x, y, w=46, h=58):  # drawn fingertip: outline only
    return f'<svg class="fg" style="left:{x}px;top:{y}px" width="{w}" height="{h + 30}" viewBox="0 0 {w} {h + 30}"><path d="M3 {h*0.45} Q3 3 {w/2} 3 Q{w-3} 3 {w-3} {h*0.45} L{w-3} {h+28} M3 {h*0.45} L3 {h+28}" fill="{S["surface"]}" stroke="{S["onSurface"]}" stroke-width="2.5"/><path d="M{w*0.28} {h*0.32} Q{w/2} {h*0.18} {w*0.72} {h*0.32}" fill="none" stroke="{S["onSurface"]}" stroke-width="1.5"/></svg>'
ARW = '<svg width="24" height="120" viewBox="0 0 24 120"><path d="M12 6 V114 M4 16 L12 6 L20 16 M4 104 L12 114 L20 104" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/></svg>'
rows = "".join(f"<tr><td>{n}</td><td>{('+' if lo > 0 else '') + str(lo).replace('-', '−')} to {('+' if hi > 0 and lo < 0 else '') + str(hi)}{u}</td><td>{st}{u}</td><td>{B.fmt(n, d)}</td><td>{int((hi-lo)/st)}</td><td>{dp} dp</td><td>{dp*4} dp</td><td>{int((hi-lo)/st)*dp} dp</td></tr>"
               for n, dp in B5.DP_STEP.items() for lo, hi, st, d, u in [PR[n]])
html = f"""<!doctype html><html><head><meta charset="utf-8"><style>{B.faces()}
*{{box-sizing:border-box}}body{{margin:0;width:1500px;background:{S['surface']};color:{S['onSurface']};font-family:'Archivo'}}
.pg{{padding:36px 40px}}h1{{font:800 56px/0.9 'Archivo';font-stretch:72%;margin:0}}.lead{{font-size:17px;line-height:1.4;max-width:1300px;margin:10px 0 0}}
.grid{{display:grid;grid-template-columns:repeat(3,1fr);border-top:2px solid {S['onSurface']};margin-top:22px}}
.p{{border-bottom:1.5px solid {S['onSurface']};border-right:1.5px solid {S['onSurface']};padding:16px 18px 18px;position:relative;min-height:420px}}.p:nth-child(3n){{border-right:none}}
.n{{font:800 13px/1 'Archivo';letter-spacing:1.6px;text-transform:uppercase}}h2{{font:800 26px/1 'Archivo';font-stretch:80%;margin:6px 0 10px}}
.p p,.p li{{font-size:14px;line-height:1.4;margin:0 0 6px}}.p ul{{padding-left:18px;margin:6px 0 0}}
.stage{{position:relative;height:230px}}.fg{{position:absolute}}
.knob .tick{{stroke:{S['tick']};stroke-width:2}}.knob .kb{{fill:{S['knob']}}}.knob .kp{{stroke:{S['knobPointer']};stroke-width:5;stroke-linecap:round}}.knob .notch{{fill:{S['onSurface']}}}
.tt{{position:absolute;border:2px dashed {S['onSurface']}}}.call{{position:absolute;font:700 12px/1.25 'Archivo';max-width:150px}}.call::before{{content:"";position:absolute;background:{S['onSurface']}}}
.bub{{position:absolute;background:{S['display']};color:{S['onDisplay']};padding:8px 12px 9px;font:700 12px/1 'Archivo';letter-spacing:1.4px;text-transform:uppercase;white-space:nowrap}}
.bub b{{display:block;font:400 30px/1 'DSEG7';letter-spacing:1px;margin-top:6px}}
.fld{{position:absolute;border:2.5px solid {S['onSurface']};background:#fff;padding:6px 10px;font:700 26px/1 'Archivo';min-width:120px}}.fld i{{display:inline-block;width:2px;height:26px;background:{S['onSurface']};vertical-align:-4px;margin-left:2px}}
table{{border-collapse:collapse;font-size:12px;width:100%}}td{{white-space:nowrap}}td,th{{border-bottom:1px solid {S['outline']};padding:5px 6px 5px 0;text-align:left}}th{{font-size:11px;letter-spacing:1px;text-transform:uppercase}}
.tl{{position:relative;height:90px;margin:18px 6px 0}}.tl .ln{{position:absolute;top:40px;left:0;right:0;height:3px;background:{S['onSurface']}}}
.tl .m{{position:absolute;top:22px;width:3px;height:40px;background:{S['onSurface']}}}.tl .l{{position:absolute;top:66px;font:700 12px/1.2 'Archivo';transform:translateX(-50%);white-space:nowrap}}
.hz{{position:absolute;top:0;font:800 11px/1 'Archivo';letter-spacing:1px;transform:translateX(-50%);white-space:nowrap}}
.say{{border-left:4px solid {S['onSurface']};padding:6px 10px;margin:8px 0;font-size:14px;line-height:1.35;background:{S['surfaceContainerLow']}}}.say b{{font-size:11px;letter-spacing:1.2px;text-transform:uppercase;display:block}}
.kbd{{position:absolute;left:0;right:0;bottom:0;display:grid;grid-template-columns:repeat(4,1fr);gap:4px}}.kbd span{{border:1.5px solid {S['onSurface']};text-align:center;padding:7px 0;font:700 15px/1 'Archivo'}}
code{{font-family:'Archivo';font-weight:600;font-stretch:87%;background:{S['surfaceContainerHigh']};padding:0 3px}}.foot{{font-size:13px;line-height:1.4;margin-top:16px;max-width:1400px;color:{S['onSurfaceVariant']}}}
</style></head><body><div class="pg">
<h1>Knob interaction spec · v5.1</h1>
<p class="lead">This sheet applies to every Tone knob in v5.1 (Stompbox on blue). At 200 % the Tone controls scroll above a pinned transport; a drag that starts on a knob is captured by the knob and may travel over the transport. The Sound screen has no knobs: its preset row is one “Edit tone” button that opens Tone. <b>Ranges, steps and the Drive default are placeholders until the A4 brief</b> (gain ±12 dB, drive 0–10 in 0.5 steps with default 3, EQ ±12 dB per band). Every knob is 8 dp per step: Gain and EQ sweep 192 dp, Drive (20 steps) 160 dp.</p>
<div class="grid">

<div class="p"><span class="n">1 · Anatomy and target</span><h2>48 dp minimum, notch at the default</h2>
<div class="stage">{big("Drive", 3.5)}
 <div class="tt" style="left:-6px;top:-6px;width:162px;height:200px"></div>
 <div class="call" style="left:180px;top:6px">Touch target is the whole cell: knob + name + value. It is never smaller than 48 × 48 dp, with 8 dp between neighbouring cells.</div>
 <div class="call" style="left:180px;top:92px">The notch (filled wedge) marks the <b>preset default</b> (Drive 3, placeholder), not the middle of the range.</div>
 <div class="call" style="left:180px;top:160px">The pointer sweeps 270°, from −135° at the minimum to +135° at the maximum.</div>
 <div style="position:absolute;left:44px;top:156px;font:700 13px/1.2 'Archivo';text-align:center;width:64px">DRIVE<br><span style="font-size:18px">3.5</span></div>
</div>
<ul><li>The visible knob is at least 40 dp; on the Tone screen it is 64 dp.</li><li>The value under the knob is its own tap target for typing a value (see 4).</li></ul></div>

<div class="p"><span class="n">2 · Vertical drag</span><h2>Up = more. Fixed dp per step</h2>
<table><tr><th>Param</th><th>Range</th><th>Step</th><th>Default</th><th>Steps</th><th>Coarse</th><th>Fine</th><th>Full sweep</th></tr>{rows}</table>
<ul><li><b>Start:</b> the drag begins after the system touch slop (about 8 dp, <code>ViewConfiguration.scaledTouchSlop</code>) in the vertical direction. Mostly horizontal moves are ignored, and the knob consumes the vertical drag so the screen does not scroll under the finger.</li>
<li><b>Relative, not absolute:</b> the value moves by distance travelled from the touch point and never jumps to where the finger lands. Values snap to steps. At the ends the value stops; the remaining travel is ignored.</li>
<li><b>Fine mode = 4× the distance per step</b> (32 dp for every knob). It only slows the drag: the step stays the same (Drive still moves in 0.5). Turn it on by putting a second finger down anywhere while dragging, or by long-pressing the knob for 400 ms before moving. The readout shows FINE. It ends when the finger lifts.</li></ul></div>

<div class="p"><span class="n">3 · Readout above the thumb</span><h2>The finger never covers the value</h2>
<div class="stage" style="height:250px">
 <div style="position:absolute;left:150px;top:118px">{big("Drive", 3.5, 110)}</div>
 {finger(182, 150)}
 <div class="bub" style="left:160px;top:6px">Drive<b>3.5</b></div>
 <div style="position:absolute;left:250px;top:62px;width:2px;height:96px;background:repeating-linear-gradient({S['onSurface']} 0 4px,transparent 4px 8px)"></div>
 <div class="call" style="left:258px;top:96px">72 dp</div>
 <div class="call" style="left:0;top:20px;max-width:140px">Bubble: name + value, set in the display colours.</div>
</div>
<ul><li>The bubble's bottom edge sits <b>72 dp above the touch point</b>, centred on the finger's x and clamped 8 dp from the screen edges. It follows the finger while dragging.</li>
<li>If there is less than 120 dp above the touch point, the bubble moves beside the finger instead: to the left, or to the right near the left edge. It is never under the finger.</li>
<li>The bubble disappears 600 ms after lift. The value under the knob updates live.</li></ul></div>

<div class="p"><span class="n">4 · Tap to type</span><h2>Exact value in a numeric field</h2>
<div class="stage" style="height:96px">
 <div style="position:absolute;left:0;top:0">{K(F('Mid'), 80, 'Mid', F('Mid', 1))}</div>
 <div class="fld" style="left:100px;top:18px">+1<i></i> <span style="font-size:15px">dB</span></div>
</div>
<div class="kbd" style="position:static;margin-bottom:12px"><span>1</span><span>2</span><span>3</span><span aria-label="Backspace"><svg width="22" height="15" viewBox="0 0 22 15" style="vertical-align:-2px"><path d="M7 1.5 H20.5 V13.5 H7 L1.5 7.5 Z M10.5 4.5 L16 10.5 M16 4.5 L10.5 10.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round"/></svg></span><span>4</span><span>5</span><span>6</span><span>±</span><span>7</span><span>8</span><span>9</span><span>Done</span><span></span><span>0</span><span>.</span><span></span></div>
<ul><li>A tap on the value opens the field at once. A tap on the knob opens it after the double-tap window (300 ms), so it doesn't fire when you double-tap to reset. The whole value is pre-selected.</li>
<li>Numeric keyboard. For signed values (Gain, EQ) there is a ± key next to the field, because many number pads lack a minus sign.</li><li><b>Done</b> commits, rounding to the step and clamping to the range. A value out of range shows the limit (“Max +12 dB”) for 2 s. Back or a tap outside cancels.</li></ul></div>

<div class="p"><span class="n">5 · Default, ends and haptics</span><h2>Double-tap resets. Ticks only where they mean something</h2>
<div class="tl"><div class="ln"></div>
 <div class="m" style="left:0"></div><div class="m" style="left:30%"></div><div class="m" style="left:calc(100% - 3px)"></div>
 <div class="hz" style="left:0;transform:none">END TICK</div><div class="hz" style="left:30%">DEFAULT TICK</div><div class="hz" style="left:100%;transform:translateX(-100%)">END TICK</div>
 <div class="l" style="left:0;transform:none">Drive 0</div><div class="l" style="left:30%">3 (notch, placeholder)</div><div class="l" style="left:100%;transform:translateX(-100%)">10</div></div>
<ul><li><b>Double-tap</b> the knob to reset to the preset default. You feel a default tick and the value flashes once.</li>
<li><b>Default tick:</b> fires each time the value lands on or crosses the default while dragging (<code>HapticFeedbackConstants.SEGMENT_TICK</code> on API 34+, <code>CLOCK_TICK</code> below).</li>
<li><b>End tick:</b> fires once when the value reaches the minimum or maximum, and does not repeat while you keep pushing past it (<code>GESTURE_THRESHOLD_ACTIVATE</code> on API 34+, <code>CONFIRM</code> on API 30–33, <code>LONG_PRESS</code> below).</li>
<li>No haptic on other steps. All haptics go through <code>performHapticFeedback</code>, so the system “Touch feedback” setting is respected.</li></ul></div>

<div class="p"><span class="n">6 · TalkBack</span><h2>One adjustable node per knob</h2>
<div class="say"><b>On focus</b>“Drive, 3, slider. Swipe up or down to adjust.”</div>
<div class="say"><b>After one step up</b>“3.5”</div>
<div class="say"><b>dB values</b>“Mid, plus 1 decibel, slider”</div>
<div class="say"><b>Reset action</b>“Drive reset to 3”</div>
<ul><li>Compose: <code>Modifier.semantics {{ contentDescription = "Drive"; stateDescription = "3"; progressBarRangeInfo = ProgressBarRangeInfo(3f, 0f..10f, steps = 19); setProgress {{ … }} }}</code>. TalkBack treats this as an adjustable range.</li>
<li>Swipe up/down, or the volume keys while the knob is focused, moves exactly <b>one step</b>.</li>
<li>Double-tap is reserved by TalkBack for activate, which opens the type-a-value field. Reset is a <b>custom action</b> in the actions menu: “Reset to 3”.</li>
<li>Each knob's name, value and custom actions are merged into one node; the tick marks and the notch are hidden from accessibility services.</li></ul></div>
</div>
<p class="foot">Numbers to tune on a device: dp per step, the 400 ms long-press, the 72 dp bubble offset and the haptic constants. The API levels and TalkBack's swipe and volume-key behaviour for custom ranges are written from documentation knowledge and are not yet checked on a phone.</p>
</div></body></html>"""
(V / "knob-spec-v5.html").write_text(html, encoding="utf-8")
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"]); pg = b.new_page(viewport={"width": 1500, "height": 900}, device_scale_factor=2)
    pg.goto((V / "knob-spec-v5.html").as_uri()); pg.evaluate("document.fonts.ready"); pg.screenshot(path=str(V / "knob-spec-v5.png"), full_page=True); b.close()
print(V / "knob-spec-v5.png")
