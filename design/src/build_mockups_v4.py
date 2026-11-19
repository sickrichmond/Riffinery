"""Riffinery v4: three composition directions (Stompbox, Sleeve, Grid) for Record, Review, Sound and Tone.
Copy, flow and states = v1.2 + the A2 latched clip light. Waveform peaks come from a real A2 take file (see take_data_v4.py).
Run: python3 build_mockups_v4.py -> ../v4/mockups-v4-<dir>-fs1.html and -fs2.html (200 % font scale, Android 14 non-linear table)."""
import json, math, pathlib, base64, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import palette_v4 as P
import build_mockups_v3 as M  # icon set (ic) only
ic = M.ic
D = pathlib.Path(__file__).resolve().parent.parent; OUT = D / "v4"
TK = json.loads((D / "take-v4.json").read_text())
DUR = TK["duration_s"]
# illustrative clip state: the A2 take has 0 clip events under the 3-sample rule; the 2 regions with isolated samples >= 0.99 are used to place the markers
REG = [r[0] for r in TK["hot_regions_s"]]
def mss(t): return f"{int(t // 60)}:{int(t % 60):02d}"
CLIP_T = mss(REG[0])                  # "0:04"
REC_T, POS_REV, POS_SND = "0:07", 0.31, 0.52

# ---------------------------------------------------------------- font scale (Android 14 non-linear, scale 2.0, AOSP FontScaleConverterFactory table)
FS_FROM = [8, 10, 12, 14, 18, 20, 24, 30, 100]
FS_TO2 = [16, 20, 24, 26, 30, 34, 36, 38, 100]
SCALE = 1
def S(sp):
    if SCALE == 1: return f"{sp}px"
    if sp >= 100: return f"{sp}px"
    for i in range(len(FS_FROM) - 1):
        a, b = FS_FROM[i], FS_FROM[i + 1]
        if a <= sp <= b:
            v = FS_TO2[i] + (sp - a) * (FS_TO2[i + 1] - FS_TO2[i]) / (b - a); return f"{v:.1f}px"
    return f"{sp * 2}px"

FONTS = [("Archivo", "fonts/archivo/Archivo[wdth,wght].ttf", "100 900", "62% 125%"), ("DSEG7", "fonts/dseg/DSEG7Classic-Bold.ttf", "700", None),
         ("Big Shoulders Display", "fonts/bigshouldersdisplay/BigShouldersDisplay[wght].ttf", "100 900", None),
         ("Atkinson Hyperlegible Next", "fonts/atkinsonhyperlegiblenext/AtkinsonHyperlegibleNext[wght].ttf", "200 800", None),
         ("Chivo", "fonts/chivo/Chivo[wght].ttf", "100 900", None), ("Chivo Mono", "fonts/chivomono/ChivoMono[wght].ttf", "100 900", None)]
def faces():
    return "".join(f"@font-face{{font-family:'{n}';src:url(data:font/ttf;base64,{base64.b64encode((D / p).read_bytes()).decode()});font-weight:{w};{f'font-stretch:{s};' if s else ''}font-display:block}}" for n, p, w, s in FONTS)

def kebab(k): return "".join("-" + c.lower() if c.isupper() else c for c in k)
def vars_(k): return ";".join(f"--{kebab(a)}:{v}" for a, v in P.SCHEMES[k].items())

# ---------------------------------------------------------------- drawing helpers
def norm(p):  # peak -> 0..1 on a 48 dB display scale (DAW-style log display)
    db = 20 * math.log10(max(p, 1e-5)); return max(0.06, min(1.0, (db + 48) / 48))

def bars(peaks, w, h, mode, played=0.0, gap=1.2, sw=1.5, marks=True, cls=""):
    n = len(peaks); bw = w / n; o = []
    for i, p in enumerate(peaks):
        bh = norm(p) * (h - 4); x = i * bw + gap / 2; y = (h - bh) / 2; on = (i + 0.5) / n <= played
        if mode == "hollow":
            o.append(f'<rect class="wo{" p" if on else ""}" x="{x + sw/2:.2f}" y="{y + sw/2:.2f}" width="{max(0.6, bw - gap - sw):.2f}" height="{max(1, bh - sw):.2f}" stroke-width="{sw}"/>')
        else:
            o.append(f'<rect class="{"wt" if on else "wd"}" x="{x:.2f}" y="{y:.2f}" width="{bw - gap:.2f}" height="{bh:.2f}"/>')
    mk = ""
    if marks:
        for t in REG:
            x = t / DUR * w
            mk += f'<rect class="clipm" x="{x - 2:.1f}" y="0" width="4" height="{h}"/>'
    ph = ""
    if played:
        x = played * w; ph = f'<rect class="phk" x="{x - 6:.1f}" y="0" width="12" height="6"/><rect class="ph" x="{x - 1:.1f}" y="0" width="2" height="{h}"/>'
    return f'<svg class="wave {cls}" viewBox="0 0 {w} {h}" width="{w}" height="{h}" preserveAspectRatio="none" role="img" aria-label="Waveform of the take">{"".join(o)}{mk}{ph}</svg>'

def matrix(peaks, cols, rows_half, cell, gap, mode, played=0.0):
    pk = [max(peaks[int(i * len(peaks) / cols):int((i + 1) * len(peaks) / cols)] or [0]) for i in range(cols)]
    W = cols * (cell + gap) - gap; H = 2 * rows_half * (cell + gap) - gap; o = []
    clipcols = {int(t / DUR * cols) for t in REG}
    for c, p in enumerate(pk):
        lv = max(1, round(norm(p) * rows_half)); on = (c + 0.5) / cols <= played
        for r in range(rows_half):
            lit = r < lv
            for sgn in (-1, 1):
                y = (rows_half + (r if sgn > 0 else -r - 1)) * (cell + gap); x = c * (cell + gap)
                if not lit: k = "mo"
                elif c in clipcols and r >= rows_half - 2: k = "mc"
                elif mode == "hollow": k = "mh p" if on else "mh"
                else: k = "mt" if on else "md"
                o.append(f'<rect class="{k}" x="{x}" y="{y}" width="{cell}" height="{cell}"/>')
    if played:
        x = played * W; o.append(f'<rect class="ph" x="{x - 1:.1f}" y="-6" width="2" height="{H + 12}"/>')
    return f'<svg class="matrix" viewBox="0 -6 {W} {H + 12}" width="{W}" height="{H + 12}" role="img" aria-label="Waveform of the take">{"".join(o)}</svg>'

# Tone parameter ranges: design proposal for the knob spec (not yet defined in app code). name: (min, max, step, preset default, unit)
PARAMS = {"Gain": (-12, 12, 1, 0, " dB"), "Drive": (0, 10, 1, 6, ""), "Bass": (-6, 6, 1, 0, " dB"), "Mid": (-6, 6, 1, 1, " dB"), "Treble": (-6, 6, 1, 0, " dB")}
CUR = {"Gain": 0, "Drive": 6, "Bass": 0, "Mid": 1, "Treble": -1}   # Treble -1 = a user edit, so it sits off its default notch
def frac(name, val=None):
    lo, hi, st, d, u = PARAMS[name]; val = CUR[name] if val is None else val; return (val - lo) / (hi - lo)
def fmt(name, val=None):
    lo, hi, st, d, u = PARAMS[name]; val = CUR[name] if val is None else val
    return (("+" if val > 0 and lo < 0 else ("\u2212" if val < 0 else "")) + str(abs(val)) + u)
def knob(v, size=64, label="", dflt=None):
    a0, a1 = -135, 135; a = a0 + (a1 - a0) * v; c = size / 2; r = size * 0.30; tk = ""
    for i in range(11):
        t = math.radians(a0 + 27 * i - 90); r1, r2 = size * 0.40, size * (0.47 if i in (0, 5, 10) else 0.44)
        tk += f'<line x1="{c + r1*math.cos(t):.1f}" y1="{c + r1*math.sin(t):.1f}" x2="{c + r2*math.cos(t):.1f}" y2="{c + r2*math.sin(t):.1f}" class="tick"/>'
    if dflt is not None:   # default notch: a filled wedge just outside the tick ring
        td = math.radians(a0 + (a1 - a0) * dflt - 90); rr = size * 0.485; w = math.radians(7)
        pts = [(c + size*0.405*math.cos(td), c + size*0.405*math.sin(td)), (c + rr*math.cos(td - w), c + rr*math.sin(td - w)), (c + rr*math.cos(td + w), c + rr*math.sin(td + w))]
        tk += '<path class="notch" d="M' + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + ' Z"/>'
    t = math.radians(a - 90)
    return (f'<svg class="knob" width="{size}" height="{size}" viewBox="0 0 {size} {size}" role="img" aria-label="{label}">{tk}'
            f'<circle cx="{c}" cy="{c}" r="{r}" class="kb"/><line x1="{c + r*0.15*math.cos(t):.1f}" y1="{c + r*0.15*math.sin(t):.1f}" x2="{c + r*0.95*math.cos(t):.1f}" y2="{c + r*0.95*math.sin(t):.1f}" class="kp"/></svg>')

METER_FLOOR, TOO_LOUD, NSEG = -60.0, -3.0, 40     # 40 segments x 1.5 dB; -3 dBFS falls exactly on a segment edge
REC_LEVEL = TK["meter_20ms_dbfs"][int(7.0 * 50)]  # the take's 20 ms peak at 0:07 (-17.83 dBFS)
def seg_classes(level=None, latched=True):
    level = REC_LEVEL if level is None else level; out = []
    for k in range(NSEG):
        lo = METER_FLOOR + k * 60 / NSEG
        if lo >= TOO_LOUD: out.append("hl" if latched else ("h on" if level > lo else "h"))
        else: out.append("s" if level > lo else "o")
    return out
METER_TICKS = [-60, -48, -36, -24, -12, -6, 0]
def mpos(db): return (db - METER_FLOOR) / -METER_FLOOR * 100
def mscale(cls="scale", vertical=False):
    prop = "bottom" if vertical else "left"
    return f'<div class="{cls}" aria-hidden="true">' + "".join(f'<span data-db="{d}" style="{prop}:{mpos(d):.2f}%">{"0" if d == 0 else "\u2212" + str(-d)}</span>' for d in METER_TICKS) + "</div>"
METER_ARIA = f"Input level {int(REC_LEVEL)} dB, too loud zone lit"
def sl_attrs(name):
    lo, hi, st, d, u = PARAMS[name]
    return f'role="slider" aria-label="{name}" aria-valuemin="{lo}" aria-valuemax="{hi}" aria-valuenow="{CUR[name]}" aria-valuetext="{fmt(name)}"'
def status(cls=""): return f'<div class="sb {cls}"><span>9:41</span><span class="sbi"><i></i><i></i><b></b></span></div>'
def gesture(): return '<div class="gest"><span></span></div>'
def seg7(txt, ghost=True):
    g = "".join("8" if ch.isdigit() else ch for ch in txt)
    return f'<span class="seg"><span class="g" aria-hidden="true">{g}</span><span class="v">{txt}</span></span>'
def digits(txt, cls="dg"):  # fixed-width digit boxes (Big Shoulders has no tnum)
    return f'<span class="{cls}" aria-label="{txt}">' + "".join(f'<i class="{"c" if ch == ":" else "d"}">{ch}</i>' for ch in txt) + "</span>"
def toggle(on=True): return f'<span class="tg{" on" if on else ""}" role="switch" aria-checked="{"true" if on else "false"}"><i></i></span>'
CHAIN = ["Input gain", "Drive", "Speaker", "EQ", "Output guard"]
CHAIN_ARIA = "Input gain, then Drive, then Speaker, then EQ, then Output guard"
COPY = dict(
 banner_b="This phone may be processing your mic", banner="Auto-level or noise reduction may still be on, so your take can sound flatter than in the room.",
 hint="Tune up first, drive exaggerates sour notes", warn_b="Too loud in places", warn="Some parts may crackle. Try again a bit further away?",
 nxt='Next: an <b>amp-style preset</b> (input gain, drive, speaker, EQ, output guard). You can tweak it after.',
 cap="Amp-style preset on your acoustic recording", sub="Gain 0 dB · Drive 6 · Speaker · EQ Mid +1 · Guard",
)
def later_line(): return ('<b>Later</b> (not in Demo v0): Clean / Crunch / Ambient presets · Clean' + ic("range", 13, "ico rg") + 'Driven, Bright' + ic("range", 13, "ico rg")
                          + 'Warm, Dry' + ic("range", 13, "ico rg") + 'Spacious sliders (Phase 9)')

# ================================================================ 1 · STOMPBOX
def st_record():
    return f'''{status("on-label")}
<div class="lbl strip">{ic("info", 18)}<div><b>{COPY["banner_b"]}</b> {COPY["banner"]}</div></div>
<div class="body">
 <div class="row hd"><span class="caps">New take</span><span class="caps r">Riffinery · R-1</span></div>
 <div class="disp rec">
   <div class="row"><span class="ledw"><i class="led on"></i>Recording</span><button class="latch" aria-label="Clipped at {CLIP_T}, tap to clear"><i class="led on"></i>Clipped at {CLIP_T}</button></div>
   <div class="timer">{seg7(REC_T)}</div>
   <div class="ml"><span>Input level</span><span class="hot">too loud zone, lit {ic("down", 14)}</span></div>
   <div class="ladder" role="img" aria-label="{METER_ARIA}">{"".join(f'<i class="{c}"></i>' for c in seg_classes())}</div>
   {mscale()}
 </div>
 <div class="hint">{ic("fork", 18)}<span>{COPY["hint"]}</span><button class="x" aria-label="Dismiss hint">{ic("close", 18)}</button></div>
 <div class="foot">
   <div class="fl"><span class="caps">Footswitch</span><span class="big">Stop</span></div>
   <button class="fsw rec" aria-label="Stop recording"><span class="sq"></span></button>
 </div>
</div>{gesture()}'''

def st_review():
    return f'''{status()}
<div class="body">
 <div class="row hd2"><h1 class="t1">Take 3</h1><span class="caps tag">{ic("raw", 16)} Original · untouched</span></div>
 <div class="disp wv">{bars(TK["peaks_96"], 360, 200, "hollow", POS_REV)}
   <div class="row tm"><span class="pos">{seg7(mss(POS_REV * DUR))}</span><span class="clips">{"".join(f'<i>{mss(t)}</i>' for t in REG)}</span><span class="dur">{mss(DUR)}</span></div></div>
 <div class="row tr"><button class="fsw sm" aria-label="Play">{ic("play", 26)}</button>
   <div class="lbl warn"><div><b>{COPY["warn_b"]}</b><br>{COPY["warn"]}</div><div class="acts"><button>Use anyway</button><button>Re-record</button></div></div></div>
 <p class="nxt">{COPY["nxt"]}</p>
 <div class="foot2"><button class="tb">Re-record</button><button class="blk pri">Apply tone{ic("chain", 22)}</button></div>
</div>{gesture()}'''

def st_sound():
    return f'''{status()}
<div class="body">
 <div class="row hd2"><h1 class="t1">Take 3</h1><span class="stamp">AMP-SIM PREVIEW</span></div>
 <div class="disp wv">{bars(TK["peaks_96"], 360, 200, "solid", POS_SND)}
   <div class="row tm"><span class="pos">{seg7(mss(POS_SND * DUR))}</span><span class="pl"><i class="led tn"></i>Playing: Toned</span><span class="dur">{mss(DUR)}</span></div></div>
 <div class="ab" role="radiogroup" aria-label="Original or Toned">
   <span class="abl">{ic("raw", 20)} Original</span>
   <svg class="bat" width="64" height="40" viewBox="0 0 64 40" aria-hidden="true"><rect x="2" y="12" width="60" height="16" rx="8" class="bt"/><circle cx="32" cy="20" r="5" class="bp"/><line x1="32" y1="20" x2="52" y2="6" class="bl"/><circle cx="52" cy="6" r="5" class="bk"/></svg>
   <span class="abl on">{ic("check", 18)}{ic("cab", 18)} Toned</span></div>
 <p class="cap">{COPY["cap"]}</p>
 <div class="row tone">
   <button class="fsw sm on" aria-label="Pause">{ic("pause", 26)}</button>
   <div class="tp"><span class="caps">Tone</span><b>Amp-style preset</b><span class="sub">{COPY["sub"]}</span><span class="minis">{"".join(knob(v, 26) for v in (0.5, 0.6, 0.5, 0.55, 0.45))}</span></div>
   {ic("chev", 22)}</div>
 <div class="foot2 r"><button class="blk pri">Export</button></div>
</div>{gesture()}'''

def st_tone():
    def kb(name): return f'<div class="kc" {sl_attrs(name)}>{knob(frac(name), 64, name, frac(name, PARAMS[name][3]))}<span class="caps">{name}</span><span class="kv">{fmt(name)}</span></div>'
    def hdr(name, sub, sw):
        r = (f'<span class="aon">{ic("lock", 13)}<i class="led on"></i>Always on</span>' if sw == "lock" else f'<span class="sw"><i class="led on"></i>{toggle()}<b>On</b></span>')
        return f'<div class="mh"><div><b>{name}</b><span class="sub">{sub}</span></div>{r}</div>'
    flow = "".join(f'<span class="fb"><i></i><em>{n}</em></span>' for n in CHAIN)
    return f'''{status()}
<div class="body tone">
 <div class="row hd2"><h1 class="t1 s">Amp-style preset</h1><span class="rr"><button class="tb sm">Reset</button><button class="x" aria-label="Close">{ic("close", 20)}</button></span></div>
 <div class="flow" role="img" aria-label="{CHAIN_ARIA}">{flow}</div>
 <div class="panel">
  <div class="mod">{hdr("Input gain", "level going into the amp", "sw")}<div class="ks">{kb("Gain")}</div></div>
  <div class="mod">{hdr("Drive", "how hard the amp is pushed", "sw")}<div class="ks">{kb("Drive")}</div></div>
  <div class="mod w">{hdr("Speaker", "the amp’s speaker cabinet", "lock")}</div>
  <div class="mod w">{hdr("EQ", "", "sw")}<div class="ks">{kb("Bass")}{kb("Mid")}{kb("Treble")}</div></div>
  <div class="mod w">{hdr("Output guard", "stops the export from clipping", "lock")}</div>
 </div>
</div>{gesture()}'''

CSS_ST = lambda: f"""
.d-stompbox .screen{{background:var(--surface);color:var(--on-surface);font-family:'Archivo';font-stretch:100%}}
.d-stompbox .caps{{font:700 {S(11)}/1.2 'Archivo';font-stretch:87%;letter-spacing:1.6px;text-transform:uppercase;color:var(--on-surface-variant)}}
.d-stompbox .lbl.strip{{background:var(--label);color:var(--on-label);display:flex;gap:10px;padding:10px 16px 12px;font-size:{S(12)};line-height:1.35}}
.d-stompbox .lbl.strip .ico{{flex:none;margin-top:1px}}
.d-stompbox .sb.on-label{{background:var(--label);color:var(--on-label)}}
.d-stompbox .body{{flex:1;display:flex;flex-direction:column}}
.d-stompbox .row{{display:flex;align-items:center;justify-content:space-between;gap:8px}}
.d-stompbox .hd{{padding:12px 16px 8px}}.d-stompbox .caps.r{{font-weight:600}}
.d-stompbox .disp{{background:var(--display);color:var(--on-display);padding:14px 16px 14px}}
.d-stompbox .ledw{{display:inline-flex;gap:8px;align-items:center;font:800 {S(13)}/1 'Archivo';letter-spacing:1.4px;text-transform:uppercase;color:var(--led)}}
.d-stompbox .led{{width:10px;height:10px;border-radius:50%;background:var(--led-off);display:inline-block;flex:none}}.d-stompbox .led.on{{background:var(--led)}}.d-stompbox .led.tn{{background:var(--wave-toned)}}
.d-stompbox .latch{{display:inline-flex;gap:8px;align-items:center;min-height:48px;margin:-6px 0;padding:0 10px;border:1.5px solid var(--led);background:transparent;color:var(--on-display);font:700 {S(13)}/1 'Archivo'}}
.d-stompbox .timer{{margin:10px 0 4px}}
.d-stompbox .seg{{position:relative;display:inline-block;font-family:'DSEG7';font-weight:700;line-height:1}}
.d-stompbox .seg .g{{color:var(--display-line);position:absolute;left:0;top:0}}.d-stompbox .seg .v{{position:relative}}
.d-stompbox .timer .seg{{font-size:{S(104)};letter-spacing:2px}}
.d-stompbox .ml{{display:flex;justify-content:space-between;font:700 {S(12)}/1.2 'Archivo';letter-spacing:.6px;margin-top:10px}}.d-stompbox .hot{{color:var(--led);display:inline-flex;align-items:center;gap:2px}}
.d-stompbox .ladder{{display:grid;grid-template-columns:repeat(40,1fr);gap:2px;height:72px;margin-top:6px}}
.d-stompbox .ladder i{{background:var(--meter-track)}}.d-stompbox .ladder i.s{{background:var(--meter-safe)}}
.d-stompbox .ladder i.h{{background:repeating-linear-gradient(-45deg,var(--meter-hot) 0 3px,var(--meter-track) 3px 6px)}}
.d-stompbox .scale{{position:relative;height:{S(14)};font:600 {S(11)}/1 'Archivo';color:var(--on-display-variant);margin:5px 6px 0 4px}}
.d-stompbox .scale span{{position:absolute;top:0;transform:translateX(-50%);white-space:nowrap}}.d-stompbox .scale span:first-child{{transform:none}}.d-stompbox .scale span:last-child{{transform:translateX(-100%)}}
.d-stompbox .ladder i.hl{{background:var(--meter-hot)}}
.d-stompbox .hint{{display:flex;align-items:center;gap:10px;padding:2px 4px 2px 16px;border-bottom:1.5px solid var(--on-surface);font:600 {S(13)}/1.3 'Archivo';min-height:52px}}.d-stompbox .hint span{{flex:1}}
.d-stompbox .x{{width:48px;height:48px;border:none;background:none;color:inherit;display:flex;align-items:center;justify-content:center;flex:none}}
.d-stompbox .foot{{margin-top:auto;display:flex;align-items:flex-end;justify-content:space-between;padding:12px 24px 18px 16px}}
.d-stompbox .fl{{display:flex;flex-direction:column;gap:2px}}.d-stompbox .big{{font:800 {S(44)}/1 'Archivo';font-stretch:75%;letter-spacing:-.5px}}
.d-stompbox .fsw{{border:none;border-radius:50%;display:flex;align-items:center;justify-content:center;flex:none;background:var(--display);color:var(--on-display);box-shadow:0 0 0 6px var(--surface),0 0 0 8px var(--on-surface)}}
.d-stompbox .fsw.rec{{width:112px;height:112px;background:var(--record)}}.d-stompbox .fsw.rec .sq{{width:34px;height:34px;background:var(--on-record)}}
.d-stompbox .fsw.sm{{width:64px;height:64px;box-shadow:0 0 0 4px var(--surface),0 0 0 6px var(--on-surface)}}
.d-stompbox .hd2{{padding:10px 16px 10px;align-items:flex-end}}
.d-stompbox .t1{{margin:0;font:800 {S(48)}/0.9 'Archivo';font-stretch:72%;letter-spacing:-1px}}.d-stompbox .t1.s{{font-size:{S(34)}}}
.d-stompbox .tag{{display:inline-flex;align-items:center;gap:4px;color:var(--on-surface)}}.d-stompbox .tag .ico{{flex:none}}
.d-stompbox .disp.wv{{padding:12px 0 10px}}.d-stompbox .disp.wv .wave{{display:block;width:100%;height:200px}}
.d-stompbox .wo{{fill:none;stroke:var(--wave-original)}}.d-stompbox .wo.p{{fill:var(--wave-original)}}.d-stompbox .wt{{fill:var(--wave-toned)}}.d-stompbox .wd{{fill:var(--wave-dim)}}
.d-stompbox .clipm{{fill:var(--led);opacity:.9}}.d-stompbox .ph{{fill:var(--on-display)}}.d-stompbox .phk{{fill:var(--on-display)}}
.d-stompbox .tm{{padding:8px 16px 0;font:700 {S(13)}/1 'Archivo'}}.d-stompbox .tm .seg{{font-size:{S(22)}}}.d-stompbox .dur{{color:var(--on-display-variant);font-family:'DSEG7';font-size:{S(14)}}}
.d-stompbox .clips{{display:flex;gap:10px;color:var(--on-display)}}.d-stompbox .clips i{{font-style:normal;display:inline-flex;align-items:center;gap:4px}}.d-stompbox .clips i::before{{content:"";width:4px;height:12px;background:var(--led)}}
.d-stompbox .pl{{display:inline-flex;gap:6px;align-items:center;color:var(--on-display)}}
.d-stompbox .tr{{padding:16px 16px 0 22px;align-items:flex-start;gap:20px}}
.d-stompbox .lbl.warn{{flex:1;background:var(--label);color:var(--on-label);padding:10px 12px 8px;font-size:{S(13)};line-height:1.3;
  background-image:repeating-linear-gradient(-45deg,var(--on-label) 0 4px,transparent 4px 9px);background-size:100% 6px;background-repeat:no-repeat;background-position:0 0;padding-top:14px}}
.d-stompbox .acts{{display:flex;gap:6px;margin-top:8px;flex-wrap:wrap}}.d-stompbox .acts button{{min-height:40px;padding:0 10px;border:1.5px solid var(--on-label);background:transparent;color:var(--on-label);font:700 {S(13)}/1 'Archivo'}}
.d-stompbox .nxt{{margin:14px 16px 0;font-size:{S(13)};line-height:1.35;color:var(--on-surface-variant)}}.d-stompbox .nxt b{{color:var(--on-surface)}}
.d-stompbox .foot2{{margin-top:auto;display:flex;align-items:flex-end;justify-content:space-between}}.d-stompbox .foot2.r{{justify-content:flex-end}}
.d-stompbox .tb{{background:none;border:none;color:var(--on-surface);font:700 {S(14)}/1 'Archivo';text-decoration:underline;text-underline-offset:4px;min-height:48px;padding:0 16px;margin-bottom:14px}}.d-stompbox .tb.sm{{margin:0;padding:0 8px}}
.d-stompbox .blk{{border:none;display:flex;align-items:flex-end;justify-content:space-between;gap:8px;min-width:196px;min-height:96px;padding:14px 16px;font:800 {S(26)}/1 'Archivo';font-stretch:80%;text-align:left}}
.d-stompbox .blk.pri{{background:var(--primary);color:var(--on-primary)}}
.d-stompbox .stamp{{font:800 {S(11)}/1 'Archivo';letter-spacing:2px;border:2px solid var(--on-surface);padding:5px 7px 4px;transform:rotate(-2deg)}}
.d-stompbox .ab{{display:flex;align-items:center;gap:6px;padding:14px 16px 4px;min-height:56px}}
.d-stompbox .abl{{display:inline-flex;align-items:center;gap:6px;font:600 {S(16)}/1 'Archivo';color:var(--on-surface-variant)}}.d-stompbox .abl.on{{font-weight:800;color:var(--on-surface)}}
.d-stompbox .bat .bt{{fill:none;stroke:var(--on-surface);stroke-width:2}}.d-stompbox .bat .bp,.d-stompbox .bat .bk{{fill:var(--on-surface)}}.d-stompbox .bat .bl{{stroke:var(--on-surface);stroke-width:4;stroke-linecap:round}}
.d-stompbox .cap{{margin:2px 16px 0;font-size:{S(12)};color:var(--on-surface-variant)}}
.d-stompbox .row.tone{{padding:18px 8px 0 22px;gap:16px;align-items:center}}.d-stompbox .tp{{flex:1;display:flex;flex-direction:column;gap:2px;border-top:1.5px solid var(--on-surface);padding-top:8px}}
.d-stompbox .tp b{{font:800 {S(18)}/1.1 'Archivo'}}.d-stompbox .sub{{font-size:{S(12)};line-height:1.3;color:var(--on-surface-variant)}}.d-stompbox .minis{{display:flex;gap:2px;margin-top:2px}}
.d-stompbox .notch{{fill:var(--on-surface)}}.d-stompbox .kc{{min-width:48px;min-height:48px}}
.d-stompbox .tick{{stroke:var(--tick);stroke-width:1.5}}.d-stompbox .kb{{fill:var(--knob)}}.d-stompbox .kp{{stroke:var(--knob-pointer);stroke-width:2.5;stroke-linecap:round}}
.d-stompbox .later{{margin:14px 16px 0;font-size:{S(12)};line-height:1.35;color:var(--on-surface-variant)}}.d-stompbox .later b{{color:var(--on-surface)}}
.d-stompbox .ico.rg{{vertical-align:-2px;margin:0 1px}}
.d-stompbox .body.tone{{padding-bottom:8px}}.d-stompbox .rr{{display:flex;align-items:center}}
.d-stompbox .flow{{display:flex;margin:4px 16px 10px;border-top:1.5px solid var(--on-surface)}}
.d-stompbox .fb{{flex:1;display:flex;flex-direction:column;align-items:flex-start;gap:4px;padding-top:6px;position:relative}}
.d-stompbox .fb i{{width:12px;height:12px;background:var(--on-surface);margin-top:-13px}}
.d-stompbox .fb em{{font:700 {S(11)}/1.1 'Archivo';font-style:normal;letter-spacing:.8px;text-transform:uppercase;color:var(--on-surface)}}
.d-stompbox .panel{{display:grid;grid-template-columns:1fr 1fr;border-top:2px solid var(--on-surface);border-bottom:2px solid var(--on-surface);margin:0 0 0}}
.d-stompbox .mod{{padding:8px 12px 8px 16px;border-bottom:1.5px solid var(--on-surface)}}.d-stompbox .mod:nth-child(1){{border-right:1.5px solid var(--on-surface)}}
.d-stompbox .mod.w{{grid-column:1/-1}}.d-stompbox .mod:last-child{{border-bottom:none}}
.d-stompbox .mh{{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:flex-start;gap:4px 8px}}.d-stompbox .mh b{{font:800 {S(15)}/1.15 'Archivo';display:block}}
.d-stompbox .sw{{display:inline-flex;align-items:center;gap:6px;font:700 {S(12)}/1 'Archivo'}}
.d-stompbox .tg{{width:30px;height:18px;border:2px solid var(--on-surface);position:relative;display:inline-block}}.d-stompbox .tg i{{position:absolute;top:2px;left:2px;width:10px;height:10px;background:var(--on-surface)}}.d-stompbox .tg.on i{{left:14px}}
.d-stompbox .aon{{display:inline-flex;align-items:center;gap:6px;font:700 {S(12)}/1 'Archivo';white-space:nowrap}}
.d-stompbox .ks{{display:flex;gap:18px;margin-top:4px}}.d-stompbox .kc{{display:flex;flex-direction:column;align-items:center;gap:1px}}.d-stompbox .kc .caps{{font-size:{S(11)};color:var(--on-surface)}}
.d-stompbox .kv{{font:700 {S(13)}/1.2 'Archivo';font-variant-numeric:tabular-nums}}
.fs2 .d-stompbox .flow{{display:grid;grid-template-columns:1fr 1fr;gap:6px 8px}}.fs2 .d-stompbox .fb{{flex-direction:row;align-items:center;gap:6px;padding-top:0}}.fs2 .d-stompbox .fb i{{margin-top:0}}
.d-stompbox .tb{{white-space:nowrap}}
.d-stompbox .cl{{margin:12px 16px 6px}}.d-stompbox .later3{{display:grid;grid-template-columns:repeat(3,1fr);gap:0;margin:0 16px}}
.d-stompbox .lk{{display:flex;flex-direction:column;gap:2px;color:var(--on-surface-variant)}}.d-stompbox .lk b{{font:700 {S(14)}/1.1 'Archivo';color:var(--on-surface-variant)}}
.d-stompbox .dk{{width:34px;height:34px;border-radius:50%;border:2px dashed var(--outline);margin-bottom:4px}}
"""

# ================================================================ 2 · SLEEVE
def sl_record():
    return f'''<div class="rblock">{status("on-block")}
  <div class="row top"><span class="caps w">New take</span><span class="caps w rcd"><i class="dot"></i>Recording</span></div>
  <div class="giant" role="timer">{digits(REC_T)}</div>
  <button class="latch" aria-label="Clipped at {CLIP_T}, tap to clear">{ic("warn", 18)}Clipped at {CLIP_T}</button>
 </div>
 <div class="mlab"><span class="caps">Input level</span><span class="caps hot">too loud zone, lit {ic("down", 14)}</span></div>
 <div class="mband" role="img" aria-label="{METER_ARIA}">{"".join(f'<i class="{c}"></i>' for c in seg_classes())}</div>
 {mscale("mscale")}
 <div class="cols">
  <div class="c1">{ic("info", 18)}<p><b>{COPY["banner_b"]}</b><br>{COPY["banner"]}</p></div>
  <div class="c2 tape"><span>{COPY["hint"]}</span><button class="x" aria-label="Dismiss hint">{ic("close", 18)}</button></div>
 </div>
 <div class="stoprow"><button class="stopsq" aria-label="Stop recording"><span></span></button><span class="stopw">Stop</span></div>
{gesture()}'''

def sl_review():
    return f'''{status()}
 <div class="row tt"><h1 class="giant2">Take 3</h1><span class="caps meta">{ic("raw", 16)}Original · untouched</span></div>
 <div class="hero">{bars(TK["peaks_160"], 360, 190, "hollow", POS_REV, gap=0.9, sw=1.4)}</div>
 <div class="row ticks"><span>{mss(0)}</span>{"".join(f'<span class="ct">{mss(t)}</span>' for t in REG)}<span>{mss(DUR)}</span></div>
 <div class="row tr"><button class="play" aria-label="Play">{ic("play", 28)}</button><span class="tpos">{digits(mss(POS_REV * DUR), "dg m")}</span><span class="tdur">/ {mss(DUR)}</span></div>
 <div class="wband"><div><b>{COPY["warn_b"]}</b> {COPY["warn"]}</div><div class="acts"><button>Use anyway</button><button>Re-record</button></div></div>
 <p class="nxt">{COPY["nxt"]}</p>
 <div class="foot"><button class="tb">Re-record</button><button class="cta">Apply tone</button></div>
{gesture()}'''

def sl_sound():
    return f'''<div class="inkblock">{status("on-ink")}
  <div class="row ih"><span class="caps w">Take 3</span><span class="stamp">AMP-SIM PREVIEW</span></div>
  <div class="ihero">{bars(TK["peaks_160"], 360, 210, "solid", POS_SND, gap=0.9)}</div>
  <div class="row il"><span class="pl">{ic("cab", 16)} Playing: Toned</span><span class="caps w">{mss(POS_SND * DUR)} / {mss(DUR)}</span></div>
 </div>
 <div class="abw" role="radiogroup" aria-label="Original or Toned">
  <div class="abr"><span class="sqm"></span><span class="abt">Original</span>{ic("raw", 22)}</div>
  <div class="abr on"><span class="sqm f">{ic("check", 16)}</span><span class="abt">Toned</span>{ic("cab", 22)}</div>
 </div>
 <p class="cap">{COPY["cap"]}</p>
 <div class="row tr2"><button class="play on" aria-label="Pause">{ic("pause", 28)}</button>
  <div class="tonerow"><span class="caps">Tone</span><b>Amp-style preset</b><span class="sub">{COPY["sub"]}</span></div>{ic("chev", 22)}</div>
 <div class="foot r"><button class="cta">Export</button></div>
{gesture()}'''

def sl_tone():
    def ruler(name):
        lo, hi, st, d, u = PARAMS[name]; n = int((hi - lo) / st)
        return '<div class="ruler" aria-hidden="true">' + "".join(f'<i class="{"on" if lo + i * st <= CUR[name] else ""}{" mj" if (lo + i * st) % 5 == 0 or lo + i * st in (lo, hi) else ""}{" df" if lo + i * st == d else ""}"></i>' for i in range(n + 1)) + "</div>"
    def row(n, name, sub, ctrl, rows=()):
        rr = "".join(f'<div class="pr" {sl_attrs(a)}><span class="pn">{a}</span>{ruler(a)}<span class="pv">{fmt(a)}</span></div>' for a in rows)
        return f'<div class="tr3"><span class="no">{n:02d}</span><div class="nm"><b>{name}</b><span class="sub">{sub}</span></div>{ctrl}</div>{rr}'
    on = f'<span class="onb">{toggle()}On</span>'; lock = f'<span class="lk">{ic("lock", 13)}Always on</span>'
    flow = ic("chain", 14, "ico ch").join(f"<span>{x}</span>" for x in CHAIN)
    return f'''{status()}
 <div class="row th"><h1 class="giant3">Amp-style preset</h1><span class="rr"><button class="tb sm">Reset</button><button class="x" aria-label="Close">{ic("close", 20)}</button></span></div>
 <div class="flowl" aria-label="{CHAIN_ARIA}">{flow}</div>
 <div class="list">
  {row(1, "Input gain", "level going into the amp", on, ["Gain"])}
  {row(2, "Drive", "how hard the amp is pushed", on, ["Drive"])}
  {row(3, "Speaker", "the amp’s speaker cabinet", lock)}
  {row(4, "EQ", "", on, ["Bass", "Mid", "Treble"])}
  {row(5, "Output guard", "stops the export from clipping", lock)}
 </div>
{gesture()}'''

CSS_SL = lambda: f"""
.d-sleeve .screen{{background:var(--surface);color:var(--on-surface);font-family:'Atkinson Hyperlegible Next'}}
.d-sleeve .caps{{font:700 {S(11)}/1.2 'Atkinson Hyperlegible Next';letter-spacing:1.8px;text-transform:uppercase;color:var(--on-surface)}}.d-sleeve .caps.w{{color:var(--on-block)}}
.d-sleeve .row{{display:flex;align-items:center;justify-content:space-between;gap:8px}}
.d-sleeve .rblock{{background:var(--block);color:var(--on-block);padding-bottom:0;position:relative}}
.d-sleeve .sb.on-block{{color:var(--on-block)}}.d-sleeve .sb.on-block .sbi i{{background:var(--on-block)}}.d-sleeve .sb.on-block .sbi b{{border-color:var(--on-block)}}
.d-sleeve .top{{padding:8px 16px 0}}.d-sleeve .rcd{{display:inline-flex;align-items:center;gap:6px}}.d-sleeve .dot{{width:10px;height:10px;border-radius:50%;background:var(--on-block)}}
.d-sleeve .giant{{font:900 {S(200)}/1 'Big Shoulders Display';letter-spacing:-4px;padding:0 0 0 8px;margin:4px 0 -14px}}
.d-sleeve .dg{{display:inline-flex}}.d-sleeve .dg i{{font-style:normal;display:inline-block;text-align:center}}.d-sleeve .dg i.d{{width:0.5em}}.d-sleeve .dg i.c{{width:0.22em}}
.d-sleeve .latch{{position:relative;margin:0 0 -22px auto;display:flex;align-items:center;gap:8px;min-height:44px;padding:0 14px;border:none;background:var(--surface);color:var(--on-surface);font:700 {S(14)}/1 'Atkinson Hyperlegible Next';right:0;box-shadow:0 0 0 2px var(--on-surface)}}
.d-sleeve .mlab{{display:flex;justify-content:space-between;padding:34px 16px 6px}}.d-sleeve .hot{{display:inline-flex;align-items:center;gap:2px}}
.d-sleeve .mband{{display:grid;grid-template-columns:repeat(40,1fr);gap:2px;height:64px}}.d-sleeve .mband i.hl{{background:var(--meter-hot)}}
.d-sleeve .mscale{{position:relative;height:{S(14)};margin:4px 16px 0;font:700 {S(11)}/1 'Atkinson Hyperlegible Next';color:var(--on-surface-variant)}}
.d-sleeve .mscale span{{position:absolute;top:0;transform:translateX(-50%);white-space:nowrap}}.d-sleeve .mscale span:first-child{{transform:none}}.d-sleeve .mscale span:last-child{{transform:translateX(-100%)}}
.d-sleeve .mband i{{background:var(--meter-track)}}.d-sleeve .mband i.s{{background:var(--meter-safe)}}.d-sleeve .mband i.h{{background:repeating-linear-gradient(-45deg,var(--meter-hot) 0 3px,var(--meter-track) 3px 6px)}}
.d-sleeve .cols{{display:grid;grid-template-columns:1fr 1fr;gap:12px;padding:14px 16px 0}}
.d-sleeve .c1{{display:flex;flex-direction:column;gap:4px;border-top:2px solid var(--rule);padding-top:8px}}.d-sleeve .c1 p{{margin:0;font-size:{S(12)};line-height:1.35}}
.d-sleeve .tape{{background:var(--tape);color:var(--on-tape);font:700 {S(13)}/1.3 'Atkinson Hyperlegible Next';padding:10px 0 10px 12px;display:flex;align-items:flex-start;transform:rotate(1.2deg);align-self:start}}
.d-sleeve .x{{width:48px;height:48px;border:none;background:none;color:inherit;display:flex;align-items:center;justify-content:center;flex:none;margin:-8px 0}}
.d-sleeve .stoprow{{margin-top:auto;display:flex;align-items:center;gap:16px;padding:0 16px 14px}}
.d-sleeve .stopsq{{width:96px;height:96px;border:none;background:var(--block2);display:flex;align-items:center;justify-content:center;flex:none}}.d-sleeve .stopsq span{{width:32px;height:32px;background:var(--record)}}
.d-sleeve .stopw{{font:900 {S(72)}/0.8 'Big Shoulders Display'}}
.d-sleeve .tt{{padding:10px 16px 4px;align-items:flex-end;flex-wrap:wrap}}
.d-sleeve .giant2{{margin:0;font:900 {S(76)}/0.86 'Big Shoulders Display';letter-spacing:-1px;text-transform:uppercase;white-space:nowrap}}
.d-sleeve .meta{{display:inline-flex;align-items:center;gap:4px;padding-bottom:6px}}
.d-sleeve .hero{{margin-top:12px;border-top:2px solid var(--rule);border-bottom:2px solid var(--rule);padding:10px 0}}.d-sleeve .hero .wave,.d-sleeve .ihero .wave{{display:block;width:100%}}
.d-sleeve .wo{{fill:none;stroke:var(--wave-original)}}.d-sleeve .wo.p{{fill:var(--wave-original)}}.d-sleeve .clipm{{fill:var(--meter-hot)}}.d-sleeve .ph,.d-sleeve .phk{{fill:var(--on-surface)}}
.d-sleeve .ticks{{padding:4px 16px 0;font:700 {S(11)}/1.2 'Atkinson Hyperlegible Next';color:var(--on-surface-variant)}}.d-sleeve .ct{{color:var(--on-surface);display:inline-flex;gap:4px;align-items:center}}.d-sleeve .ct::before{{content:"";width:4px;height:12px;background:var(--meter-hot)}}
.d-sleeve .tr{{justify-content:flex-start;padding:10px 16px 0;gap:14px;align-items:flex-end}}
.d-sleeve .play{{width:64px;height:64px;border:none;background:var(--block2);color:var(--on-block2);display:flex;align-items:center;justify-content:center;flex:none}}
.d-sleeve .tpos{{font:900 {S(56)}/0.8 'Big Shoulders Display'}}.d-sleeve .tdur{{font:800 {S(22)}/1 'Big Shoulders Display';color:var(--on-surface-variant)}}
.d-sleeve .wband{{margin-top:14px;background:var(--block3);color:var(--on-block3);padding:10px 16px;font-size:{S(13)};line-height:1.35;display:flex;flex-direction:column;gap:8px}}
.d-sleeve .acts{{display:flex;gap:16px}}.d-sleeve .acts button{{background:none;border:none;padding:0;min-height:40px;font:700 {S(14)}/1 'Atkinson Hyperlegible Next';color:var(--on-block3);text-decoration:underline;text-underline-offset:4px}}
.d-sleeve .nxt{{margin:12px 16px 0;max-width:250px;font-size:{S(12)};line-height:1.35;color:var(--on-surface-variant)}}.d-sleeve .nxt b{{color:var(--on-surface)}}
.d-sleeve .foot{{margin-top:auto;display:flex;align-items:flex-end;justify-content:space-between}}.d-sleeve .foot.r{{justify-content:flex-end}}
.d-sleeve .tb{{background:none;border:none;color:var(--on-surface);font:700 {S(14)}/1 'Atkinson Hyperlegible Next';text-decoration:underline;text-underline-offset:4px;min-height:48px;padding:0 16px;margin-bottom:12px}}.d-sleeve .tb.sm{{margin:0;padding:0 8px}}
.d-sleeve .cta{{border:none;background:var(--block);color:var(--on-block);min-width:210px;min-height:104px;padding:12px 16px;text-align:left;display:flex;align-items:flex-end;font:900 {S(40)}/0.85 'Big Shoulders Display';text-transform:uppercase}}
.d-sleeve .inkblock{{background:var(--block2);color:var(--on-block2)}}.d-sleeve .sb.on-ink{{color:var(--on-block2)}}.d-sleeve .sb.on-ink .sbi i{{background:var(--on-block2)}}.d-sleeve .sb.on-ink .sbi b{{border-color:var(--on-block2)}}
.d-sleeve .inkblock .caps.w{{color:var(--on-block2)}}
.d-sleeve .ih{{padding:6px 16px 0}}.d-sleeve .stamp{{font:800 {S(11)}/1 'Atkinson Hyperlegible Next';letter-spacing:2px;border:2px solid var(--on-block2);padding:5px 7px 4px;color:var(--on-block2)}}
.d-sleeve .ihero{{padding:14px 0 6px}}.d-sleeve .wt{{fill:var(--wave-toned-on-ink)}}.d-sleeve .inkblock .wd{{fill:#3A4150}}.d-sleeve .inkblock .ph,.d-sleeve .inkblock .phk{{fill:var(--on-block2)}}.d-sleeve .inkblock .clipm{{fill:var(--on-block2);opacity:.0}}
.d-sleeve .il{{padding:4px 16px 12px;font:700 {S(13)}/1.2 'Atkinson Hyperlegible Next'}}.d-sleeve .pl{{display:inline-flex;gap:6px;align-items:center}}
.d-sleeve .abw{{padding:6px 16px 0}}
.d-sleeve .abr{{display:flex;align-items:center;gap:12px;min-height:60px;border-bottom:1.5px solid var(--rule);color:var(--on-surface-variant)}}
.d-sleeve .abr .abt{{flex:1;font:800 {S(46)}/0.9 'Big Shoulders Display';text-transform:uppercase}}.d-sleeve .abr.on{{color:var(--on-surface)}}.d-sleeve .abr.on .abt{{font-weight:900}}
.d-sleeve .sqm{{width:26px;height:26px;border:2.5px solid currentColor;display:flex;align-items:center;justify-content:center;flex:none}}.d-sleeve .sqm.f{{background:var(--on-surface);color:var(--surface);border-color:var(--on-surface)}}
.d-sleeve .cap{{margin:8px 16px 0;font-size:{S(12)};color:var(--on-surface-variant)}}
.d-sleeve .tr2{{padding:14px 8px 0 16px;justify-content:flex-start;gap:14px}}.d-sleeve .tonerow{{flex:1;display:flex;flex-direction:column;gap:2px}}.d-sleeve .tonerow b{{font:800 {S(17)}/1.15 'Atkinson Hyperlegible Next'}}
.d-sleeve .sub{{font-size:{S(12)};line-height:1.3;color:var(--on-surface-variant)}}
.d-sleeve .later{{margin:12px 16px 0;max-width:270px;font-size:{S(12)};line-height:1.35;color:var(--on-surface-variant)}}.d-sleeve .later b{{color:var(--on-surface)}}.d-sleeve .ico.rg{{vertical-align:-2px}}
.d-sleeve .th{{padding:4px 8px 0 16px;align-items:flex-start}}.d-sleeve .giant3{{margin:0;font:900 {S(52)}/0.85 'Big Shoulders Display';text-transform:uppercase;letter-spacing:-.5px}}.d-sleeve .rr{{display:flex;align-items:center}}
.d-sleeve .flowl{{display:flex;flex-wrap:wrap;align-items:center;gap:2px 3px;margin:8px 16px 0;padding-bottom:8px;border-bottom:3px solid var(--rule);font:700 {S(11)}/1.3 'Atkinson Hyperlegible Next';letter-spacing:.4px}}
.d-sleeve .list{{padding:0 16px}}
.d-sleeve .tr3{{display:grid;grid-template-columns:44px 1fr auto;align-items:start;gap:8px;padding:8px 0 4px;border-top:1px solid var(--hair)}}.d-sleeve .tr3:first-child{{border-top:none}}
.d-sleeve .no{{font:900 {S(34)}/0.8 'Big Shoulders Display'}}.d-sleeve .nm b{{display:block;font:800 {S(15)}/1.15 'Atkinson Hyperlegible Next'}}
.d-sleeve .onb{{display:inline-flex;align-items:center;gap:6px;font:700 {S(12)}/1 'Atkinson Hyperlegible Next'}}
.d-sleeve .tg{{width:30px;height:18px;border:2px solid var(--on-surface);position:relative;display:inline-block;background:var(--on-surface)}}.d-sleeve .tg i{{position:absolute;top:2px;left:14px;width:10px;height:10px;background:var(--surface)}}
.d-sleeve .lk{{display:inline-flex;align-items:center;gap:4px;font:700 {S(11)}/1 'Atkinson Hyperlegible Next';letter-spacing:1px;text-transform:uppercase;border:1.5px solid var(--on-surface);padding:4px 6px;white-space:nowrap}}
.d-sleeve .pr{{display:grid;grid-template-columns:44px minmax(52px,auto) 1fr minmax(44px,auto);column-gap:10px;align-items:center;gap:0;min-height:28px}}.d-sleeve .pr::before{{content:""}}
.d-sleeve .pn{{font-size:{S(12)};color:var(--on-surface-variant)}}.d-sleeve .pv{{text-align:right;font:900 {S(22)}/1 'Big Shoulders Display'}}
.d-sleeve .pr{{min-height:44px}}.d-sleeve .ruler i.df{{box-shadow:0 -7px 0 -0px var(--surface),0 9px 0 0 var(--on-surface);height:16px}}
.d-sleeve .ruler{{padding:0 2px 0 6px;display:flex;align-items:center;justify-content:space-between;height:22px}}.d-sleeve .ruler i{{width:2px;height:8px;background:var(--outline)}}.d-sleeve .ruler i.mj{{height:14px}}.d-sleeve .ruler i.on{{background:var(--on-surface);width:3px}}
.d-sleeve .soon{{margin:10px 16px 0;padding-top:8px;border-top:3px solid var(--rule);display:flex;flex-direction:column;gap:2px;color:var(--on-surface-variant);font-size:{S(13)}}}
.d-sleeve .sn{{display:flex;gap:6px;align-items:baseline}}.d-sleeve .sn b{{color:var(--on-surface-variant)}}.d-sleeve .sn em{{margin-left:auto;font-style:normal;font-size:{S(11)};letter-spacing:1.4px;text-transform:uppercase;font-weight:700}}
.fs2 .d-sleeve .cols{{grid-template-columns:1fr}}.d-sleeve .tb{{white-space:nowrap}}
.d-sleeve .ch{{color:var(--on-surface)}}
"""

# ================================================================ 3 · GRID
def gr_record():
    lad = "".join(f'<i class="{c}"></i>' for c in reversed(seg_classes()))
    return f'''{status()}
 <div class="g4 hdr"><span class="caps span2">New take</span><span class="caps span2 r pk"><i class="led"></i>Recording</span></div>
 <div class="recgrid">
  <div class="tcell"><span class="caps">Take time</span><span class="tnum">{REC_T}</span></div>
  <div class="vmeter"><span class="caps hot">too loud zone, lit {ic("down", 12)}</span><div class="vwrap">{mscale("vscale", True)}<div class="vl" role="img" aria-label="{METER_ARIA}">{lad}</div></div><span class="caps">Input level</span></div>
  <button class="cell latch" aria-label="Clipped at {CLIP_T}, tap to clear">{ic("warn", 18)}<span>Clipped at {CLIP_T}</span></button>
  <div class="cell butter info">{ic("info", 18)}<p><b>{COPY["banner_b"]}</b><br>{COPY["banner"]}</p></div>
  <div class="cell lilac hint">{ic("fork", 18)}<span>{COPY["hint"]}</span><button class="x" aria-label="Dismiss hint">{ic("close", 18)}</button></div>
 </div>
 <div class="g4 bot"><button class="stop span2" aria-label="Stop recording"><span class="sq"></span><span class="w">Stop</span></button><span class="span2"></span></div>
{gesture()}'''

def gr_review():
    return f'''{status()}
 <div class="g4 hdr2"><h1 class="t span3">Take 3</h1><button class="cell mint pbtn" aria-label="Play">{ic("play", 30)}</button></div>
 <div class="g4 sub2"><span class="caps span3 ot">{ic("raw", 16)}Original · untouched</span><span class="caps r">{mss(POS_REV * DUR)} / {mss(DUR)}</span></div>
 <div class="mx">{matrix(TK["peaks_160"], 40, 9, 6.5, 2, "hollow", POS_REV)}</div>
 <div class="g4 cl"><span class="caps span2">Too loud at</span>{"".join(f'<span class="cell ctag">{mss(t)}</span>' for t in REG)}</div>
 <div class="cell peach warn"><div><b>{COPY["warn_b"]}</b><br>{COPY["warn"]}</div><div class="acts"><button>Use anyway</button><button>Re-record</button></div></div>
 <p class="nxt">{COPY["nxt"]}</p>
 <div class="g4 bot"><button class="cell ghost">Re-record</button><button class="cta span3">Apply tone</button></div>
{gesture()}'''

def gr_sound():
    cols = ["lilac", "peach", "butter", "mint", "sky"]
    return f'''{status()}
 <div class="g4 hdr2"><h1 class="t span2">Take 3</h1><span class="cell butter stamp span2">AMP-SIM PREVIEW</span></div>
 <div class="g4 sub2"><span class="caps span2 ot">{ic("cab", 16)}Playing: Toned</span><span class="caps span2 r">{mss(POS_SND * DUR)} / {mss(DUR)}</span></div>
 <div class="mx">{matrix(TK["peaks_160"], 40, 9, 6.5, 2, "solid", POS_SND)}</div>
 <div class="g4 ab" role="radiogroup" aria-label="Original or Toned"><span class="cell span2 abo">{ic("raw", 20)}Original</span><span class="cell peach span2 abt">{ic("check", 18)}{ic("cab", 18)}Toned</span></div>
 <p class="cap">{COPY["cap"]}</p>
 <div class="g4 tr"><button class="cell mint pbtn" aria-label="Pause">{ic("pause", 30)}</button>
  <div class="cell span3 tonec"><span class="caps">Tone</span><b>Amp-style preset</b><span class="minic">{"".join(f'<i class="{c}"></i>' for c in cols)}</span><span class="sub">{COPY["sub"]}</span></div></div>
 <div class="g4 bot"><span class="span2"></span><button class="cta span2">Export</button></div>
{gesture()}'''

def gr_tone():
    cols = dict(zip(CHAIN, ["lilac", "peach", "butter", "mint", "sky"]))
    def steps(name):
        lo, hi, st, d, u = PARAMS[name]; n = int((hi - lo) / st)
        return f'<span class="steps" style="grid-template-columns:repeat({n},1fr)" aria-hidden="true">' + "".join(f'<i class="{"on" if lo + (i + 1) * st <= CUR[name] else ""}{" df" if lo + (i + 1) * st == d or (d == lo and i == 0) else ""}"></i>' for i in range(n)) + "</span>"
    def mod(name, sub, kind, rows=()):
        rr = "".join(f'<div class="pr" {sl_attrs(a)}><span class="pn">{a}</span>{steps(a)}<span class="pv">{fmt(a)}</span></div>' for a in rows)
        ctl = (f'<span class="aon">{ic("lock", 13)}Always on</span>' if kind == "lock" else f'<span class="onc"><i class="led"></i>On</span>')
        return f'<div class="mrow"><div class="cell {cols[name]} mh"><b>{name}</b><span>{sub}</span></div><div class="cell mc">{ctl}{rr}</div></div>'
    chain = "".join(f'<span class="cb {cols[n]}"><em>{n}</em></span>' for n in CHAIN)
    return f'''{status()}
 <div class="g4 hdr2"><h1 class="t s span2">Amp-style preset</h1><button class="cell ghost rs">Reset</button><button class="cell ghost x" aria-label="Close">{ic("close", 20)}</button></div>
 <div class="chain" role="img" aria-label="{CHAIN_ARIA}">{chain}</div>
 {mod("Input gain", "level going into the amp", "sw", ["Gain"])}
 {mod("Drive", "how hard the amp is pushed", "sw", ["Drive"])}
 {mod("Speaker", "the amp’s speaker cabinet", "lock")}
 {mod("EQ", "", "sw", ["Bass", "Mid", "Treble"])}
 {mod("Output guard", "stops the export from clipping", "lock")}
{gesture()}'''

CSS_GR = lambda: f"""
.d-grid .screen{{background:var(--surface);color:var(--on-surface);font-family:'Chivo'}}
.d-grid .caps{{font:700 {S(11)}/1.2 'Chivo';letter-spacing:1.4px;text-transform:uppercase;color:var(--text-dim)}}.d-grid .r{{text-align:right;justify-self:end}}
.d-grid .g4{{display:grid;grid-template-columns:repeat(4,1fr);gap:4px;padding:0 8px}}.d-grid .span2{{grid-column:span 2}}.d-grid .span3{{grid-column:span 3}}.d-grid .span4{{grid-column:span 4}}
.d-grid .cell{{background:var(--cell);border:none;color:var(--on-surface);padding:10px}}
.d-grid .lilac,.d-grid .mint,.d-grid .butter,.d-grid .peach,.d-grid .sky{{color:var(--on-pastel)}}
.d-grid .lilac{{background:var(--lilac)}}.d-grid .mint{{background:var(--mint)}}.d-grid .butter{{background:var(--butter)}}.d-grid .peach{{background:var(--peach)}}.d-grid .sky{{background:var(--sky)}}
.d-grid .hdr{{padding-top:8px;padding-bottom:6px;align-items:center}}.d-grid .pk{{color:var(--record);display:inline-flex;gap:6px;align-items:center;justify-content:flex-end}}
.d-grid .led{{width:9px;height:9px;border-radius:50%;background:var(--record);display:inline-block}}
.d-grid .recgrid{{display:grid;grid-template-columns:repeat(4,1fr);gap:4px;padding:0 8px;flex:1;grid-template-rows:auto auto auto 1fr}}
.d-grid .tcell{{grid-column:span 3;background:var(--cell);padding:10px 10px 6px;display:flex;flex-direction:column;justify-content:space-between;min-height:250px}}
.d-grid .tnum{{font:900 {S(96)}/0.85 'Chivo';letter-spacing:-4px;font-variant-numeric:tabular-nums}}
.d-grid .vmeter{{grid-row:span 4;background:var(--cell);padding:8px 8px;display:flex;flex-direction:column;gap:6px}}.d-grid .vmeter .caps{{font-size:{S(11)};letter-spacing:.6px;line-height:1.15}}
.d-grid .hot{{color:var(--meter-hot)}}.d-grid .vwrap{{flex:1;display:flex;gap:4px;min-height:340px}}.d-grid .vl{{flex:1;display:grid;grid-template-rows:repeat(40,1fr);gap:2px}}.d-grid .vl i.hl{{background:var(--meter-hot)}}
.d-grid .vscale{{position:relative;width:{S(20)};font:700 {S(11)}/1 'Chivo Mono';color:var(--on-surface-variant)}}.d-grid .vscale span{{position:absolute;right:0;transform:translateY(50%)}}
.d-grid .vscale span:first-child{{transform:none}}.d-grid .vscale span:last-child{{transform:translateY(100%)}}
.d-grid .vl i{{background:var(--cell-off)}}.d-grid .vl i.s{{background:var(--meter-safe)}}.d-grid .vl i.h{{background:repeating-linear-gradient(-45deg,var(--meter-hot) 0 3px,var(--cell-off) 3px 6px)}}
.d-grid .latch{{grid-column:span 3;background:var(--record);color:var(--on-record);display:flex;align-items:center;gap:8px;font:800 {S(15)}/1.1 'Chivo';min-height:52px;text-align:left}}
.d-grid .info{{grid-column:span 3;display:flex;gap:8px}}.d-grid .info p{{margin:0;font-size:{S(12)};line-height:1.35}}.d-grid .info .ico{{flex:none}}
.d-grid .hint{{grid-column:span 3;display:flex;align-items:center;gap:8px;padding:4px 0 4px 10px;font:700 {S(13)}/1.3 'Chivo'}}.d-grid .hint span{{flex:1}}.d-grid .hint .ico{{flex:none}}
.d-grid .x{{width:48px;height:48px;border:none;background:none;color:inherit;display:flex;align-items:center;justify-content:center;flex:none}}
.d-grid .bot{{margin-top:auto;padding-top:4px;padding-bottom:8px}}
.d-grid .stop{{background:var(--record);color:var(--on-record);border:none;min-height:120px;display:flex;flex-direction:column;justify-content:space-between;align-items:flex-start;padding:12px}}
.d-grid .stop .sq{{width:30px;height:30px;background:var(--on-record)}}.d-grid .stop .w{{font:900 {S(34)}/1 'Chivo'}}
.d-grid .hdr2{{padding-top:6px;align-items:stretch}}.d-grid .t{{margin:0;font:900 {S(52)}/0.9 'Chivo';letter-spacing:-2px;align-self:end}}.d-grid .t.s{{font-size:{S(30)};letter-spacing:-1px}}
.d-grid .pbtn{{display:flex;align-items:center;justify-content:center;min-height:72px}}
.d-grid .sub2{{padding-top:8px;padding-bottom:6px}}.d-grid .ot{{display:inline-flex;align-items:center;gap:4px;color:var(--on-surface)}}
.d-grid .mx{{padding:4px 8px}}.d-grid .matrix{{display:block;width:100%;height:auto}}
.d-grid .mo{{fill:var(--wave-dim);opacity:.35}}.d-grid .mh{{fill:none;stroke:var(--wave-original);stroke-width:1.2}}.d-grid .mh.p{{fill:var(--wave-original)}}.d-grid rect.mc{{fill:var(--meter-hot)}}
.d-grid .mt{{fill:var(--wave-toned)}}.d-grid .md{{fill:var(--wave-dim)}}.d-grid .ph{{fill:var(--on-surface)}}
.d-grid .cl{{padding-top:6px;align-items:center}}.d-grid .ctag{{text-align:center;font:700 {S(14)}/1 'Chivo Mono';padding:8px 0;box-shadow:inset 0 3px 0 var(--meter-hot)}}
.d-grid .warn{{margin:4px 8px 0;font-size:{S(13)};line-height:1.35}}.d-grid .acts{{display:flex;gap:4px;margin-top:8px}}.d-grid .acts button{{min-height:44px;padding:0 12px;border:2px solid var(--on-pastel);background:transparent;color:var(--on-pastel);font:800 {S(13)}/1 'Chivo'}}
.d-grid .nxt{{margin:10px 16px 0;font-size:{S(12)};line-height:1.35;color:var(--on-surface-variant)}}.d-grid .nxt b{{color:var(--on-surface)}}
.d-grid .ghost{{white-space:nowrap;padding:6px;background:transparent;box-shadow:inset 0 0 0 2px var(--outline);color:var(--on-surface);font:800 {S(13)}/1.1 'Chivo';min-height:48px}}
.d-grid .cta{{background:var(--record);color:var(--on-record);border:none;min-height:96px;font:900 {S(28)}/1 'Chivo';text-align:left;padding:12px;display:flex;align-items:flex-end}}
.d-grid .stamp{{font:800 {S(11)}/1.2 'Chivo';letter-spacing:1.6px;display:flex;align-items:center;justify-content:center;text-align:center}}
.d-grid .ab{{padding-top:6px}}.d-grid .ab .cell{{display:flex;align-items:center;gap:8px;min-height:56px;font:800 {S(16)}/1 'Chivo'}}.d-grid .abo{{color:var(--on-surface-variant)!important;font-weight:600!important}}
.d-grid .cap{{margin:6px 16px 0;font-size:{S(12)};color:var(--on-surface-variant)}}
.d-grid .tr{{padding-top:8px}}.d-grid .tonec{{display:flex;flex-direction:column;gap:3px}}.d-grid .tonec b{{font:800 {S(16)}/1.15 'Chivo'}}.d-grid .sub{{font-size:{S(12)};line-height:1.3;color:var(--on-surface-variant)}}
.d-grid .minic{{display:flex;gap:3px}}.d-grid .minic i{{width:22px;height:10px}}
.d-grid .later{{margin:8px 16px 0;font-size:{S(12)};line-height:1.35;color:var(--on-surface-variant)}}.d-grid .later b{{color:var(--on-surface)}}.d-grid .ico.rg{{vertical-align:-2px}}
.d-grid .rr{{display:flex}}.d-grid .rs{{width:100%}}
.d-grid .chain{{display:flex;align-items:stretch;gap:0;margin:8px 8px 4px;position:relative}}
.d-grid .cb{{flex:1;min-height:58px;padding:6px;display:flex;align-items:flex-end;position:relative;margin-right:6px}}.d-grid .cb:last-child{{margin-right:0}}
.d-grid .cb::after{{content:"";position:absolute;right:-6px;top:50%;width:6px;height:2px;background:var(--on-surface)}}.d-grid .cb:last-child::after{{display:none}}
.d-grid .cb em{{font:800 {S(11)}/1.1 'Chivo';font-style:normal}}
.d-grid .mrow{{display:grid;grid-template-columns:1fr 2fr;gap:4px;padding:0 8px;margin-top:4px}}
.d-grid .mrow .mh{{display:flex;flex-direction:column;gap:2px;padding:8px}}.d-grid .mrow .mh b{{font:800 {S(14)}/1.1 'Chivo'}}.d-grid .mrow .mh span{{font-size:{S(12)};line-height:1.25;color:var(--on-pastel-variant)}}
.d-grid .mc{{padding:6px 8px;display:flex;flex-direction:column;gap:4px;justify-content:center}}
.d-grid .onc,.d-grid .aon{{display:inline-flex;align-items:center;gap:6px;font:800 {S(12)}/1 'Chivo';color:var(--on-surface)}}
.d-grid .pr{{display:grid;grid-template-columns:minmax(46px,auto) 1fr minmax(44px,auto);white-space:nowrap;align-items:center;gap:6px}}.d-grid .pn{{font-size:{S(12)};color:var(--on-surface-variant)}}.d-grid .pv{{text-align:right;font:700 {S(13)}/1 'Chivo Mono'}}
.d-grid .pr{{min-height:44px}}.d-grid .steps i.df{{box-shadow:0 -5px 0 -1px var(--on-surface)}}
.d-grid .steps{{display:grid;gap:2px;height:14px}}.d-grid .steps i{{background:var(--cell-off)}}.d-grid .steps i.on{{background:var(--primary)}}
.d-grid .soonh{{margin-top:10px}}.d-grid .soon{{padding-top:4px}}.d-grid .soon .off{{display:flex;flex-direction:column;gap:2px;color:var(--on-surface-variant);font-size:{S(12)}}}.d-grid .soon .off b{{font:800 {S(13)}/1.1 'Chivo';color:var(--on-surface-variant)}}
.fs2 .d-grid .mrow{{grid-template-columns:1fr}}.fs2 .d-grid .bot .ghost,.fs2 .d-grid .bot .cta{{grid-column:1/-1}}.fs2 .d-grid .bot>span{{display:none}}
.fs2 .d-grid .chain{{flex-wrap:wrap;row-gap:6px}}.fs2 .d-grid .cb{{flex:1 0 28%}}.fs2 .d-grid .cb:nth-child(3)::after{{display:none}}
.fs2 .d-grid .soon{{grid-template-columns:repeat(3,1fr)}}.fs2 .d-grid .soon .x{{grid-column:1/-1}}
.d-grid .soon em{{font-style:normal;font-size:{S(11)};letter-spacing:1.2px;text-transform:uppercase;font-weight:800;margin-top:auto}}.d-grid .soon .x{{width:auto;height:auto;min-height:48px}}
"""

BASE = lambda: f"""*{{box-sizing:border-box}}button{{font:inherit;cursor:pointer}}
body{{margin:0;background:#D9D4CC;font-family:'Atkinson Hyperlegible Next';color:#1B1714}}
.screen{{width:360px;height:776px;overflow:hidden;position:relative;display:flex;flex-direction:column}}
.fs2 .screen{{height:auto;min-height:776px;overflow:visible}}
.sb{{height:28px;flex:none;display:flex;justify-content:space-between;align-items:center;padding:4px 20px 0;font:600 12px/1 'Atkinson Hyperlegible Next';color:var(--on-surface)}}
.sbi{{display:flex;gap:4px;align-items:center}}.sbi i{{width:12px;height:9px;background:currentColor;opacity:.8}}.sbi b{{width:18px;height:9px;border:1.5px solid currentColor}}
.fs2 [data-db="-48"],.fs2 [data-db="-6"]{{display:none}}
.gest{{height:22px;flex:none;display:flex;justify-content:center;align-items:center}}.gest span{{width:108px;height:4px;border-radius:2px;background:var(--on-surface);opacity:.45}}
.ico{{fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round;flex:none}}.ico .f{{fill:currentColor;stroke:none}}
.wrap{{background:#D9D4CC;display:flex;gap:28px;padding:28px;align-items:flex-start}}
.frame{{display:flex;flex-direction:column;gap:8px}}.frame .lab{{color:#1B1714;background:#D9D4CC;font:700 13px/1.2 'Atkinson Hyperlegible Next';letter-spacing:1px;text-transform:uppercase}}
"""

DIRS = {
 "stompbox": ("Stompbox", "The phone is the pedal: a full-bleed pastel enclosure, a black 7-segment display window for the take, tiny exact silk-screen labels and footswitches you could hit with a shoe.",
              [("record", st_record), ("review", st_review), ("sound", st_sound), ("tone", st_tone)], CSS_ST),
 "sleeve": ("Sleeve", "A Swiss record sleeve: huge condensed numerals and words against tiny tracked caps, flat colour blocks that run off the edges, and the take printed as a full-width waveform band.",
            [("record", sl_record), ("review", sl_review), ("sound", sl_sound), ("tone", sl_tone)], CSS_SL),
 "grid": ("Grid", "A sequencer grid: a dark field of square cells where pastel colour codes each module, the waveform is an LED matrix and the tone chain is a row of blocks, like Elektron and the Quad Cortex.",
          [("record", gr_record), ("review", gr_review), ("sound", gr_sound), ("tone", gr_tone)], CSS_GR),
}

def build(k, scale):
    global SCALE; SCALE = scale
    name, line, screens, css = DIRS[k]
    frames = "".join(f'<div class="frame"><span class="lab">{name} · {s}{" · 200% font" if scale == 2 else ""}</span><div class="screen" id="{k}-{s}" data-dir="{k}" data-screen="{s}">{fn()}</div></div>' for s, fn in screens)
    html = (f"<!doctype html><html lang='en'><head><meta charset='utf-8'><title>Riffinery v4 · {name}</title><style>{faces()}{BASE()}{css()}</style></head>"
            f"<body class='{'fs2' if scale == 2 else 'fs1'}'><div class='wrap d-{k}' style='{vars_(k)}'>{frames}</div></body></html>")
    OUT.mkdir(exist_ok=True); (OUT / f"mockups-v4-{k}-fs{scale}.html").write_text(html, encoding="utf-8")

if __name__ == "__main__":
    for k in DIRS:
        for sc in (1, 2): build(k, sc)
    print("ok")
