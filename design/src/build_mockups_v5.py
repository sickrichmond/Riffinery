"""Riffinery v5 screens: the Stompbox direction (v4 layout, type and components, reused from build_mockups_v4) on the v5 blue palette.
v5 changes vs v4 Stompbox: palette_v5 colours; Tone chain matches the real DSP order (Input gain, Low cut, EQ, Drive, Output guard);
"AMP-SIM PREVIEW" stamp also on Tone; Record has no knobs or tone controls (records dry first).
Run: python3 build_mockups_v5.py -> ../v5/mockups-v5-fs1.html, -fs2.html. v4 files are not touched."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build_mockups_v4 as B
import palette_v5 as P5
import sound_v5
D = pathlib.Path(__file__).resolve().parent.parent; OUT = D / "v5"
# Confirmed A4c knob ranges: gain +-12 dB, EQ +-12 dB per band, all in 0.5 steps
B.PARAMS.update({"Gain": (-12, 12, 0.5, 0, " dB"), "Bass": (-12, 12, 0.5, 0, " dB"), "Mid": (-12, 12, 0.5, 0, " dB"), "Treble": (-12, 12, 0.5, 0, " dB")})
# Drive (Skeptical Guitarist review, 19 Nov): 0-10 in 0.5 steps (20 steps), preset default 3
B.PARAMS["Drive"] = (0, 10, 0.5, 3, ""); B.CUR["Drive"] = 3
# A5 Step 3: the Tone frame shows the flat starter preset (no user edits on Mid/Treble)
B.CUR["Mid"] = 0; B.CUR["Treble"] = 0
B.COPY["sub"] = B.COPY["sub"].replace("Drive 6", "Drive 3"); assert "Drive 3" in B.COPY["sub"]
DP_STEP = {"Gain": 8, "Drive": 8, "Bass": 8, "Mid": 8, "Treble": 8}   # coarse dp per step; fine mode = 4x the distance, same step size
# v5.1: only Archivo and DSEG7 are embedded or named; BASE's Atkinson Hyperlegible Next (status bar, body, frame captions) is swapped for Archivo
B.FONTS[:] = [f for f in B.FONTS if f[0] in ("Archivo", "DSEG7")]
def base5():
    h = B.BASE().replace("'Atkinson Hyperlegible Next'", "'Archivo'"); assert "Atkinson" not in h
    c = "letter-spacing:1px;text-transform:uppercase}"; assert c in h      # frame captions (outside the phone): sentence case, no tracking
    h = h.replace(c, "letter-spacing:0}"); f = "font:700 13px/1.2 'Archivo'"; assert f in h
    return h.replace(f, "font:700 13px/1.4 'Archivo'")   # captions now wrap to two lines (take sources)
# v5.1: the warning label loses its hazard-tape stripe (decoration only). The meter's hatched too-loud zone stays: it is the non-colour cue for that zone.
TAPE = "background-image:repeating-linear-gradient(-45deg,var(--on-label) 0 4px,transparent 4px 9px);background-size:100% 6px;background-repeat:no-repeat;background-position:0 0;padding-top:14px"
def css_st5(): h = B.CSS_ST(); assert TAPE in h; return h.replace(TAPE, "")
VER = "v5.1"
def vars5(): return ";".join(f"--{B.kebab(a)}:{v}" for a, v in P5.SCHEME.items())

# ---- v5.1 take data: the A2b real takes saved by the app (take_data_v5.py). The synthetic A2 take (take-v4.json) is no longer used by v5.
import json
TS = json.loads((D / "take-v5-strum.json").read_text()); TC = json.loads((D / "take-v5-clipped.json").read_text())
B.TK = {"peaks_96": TS["peaks_96"], "duration_s": TS["duration_s"], "hot_regions_s": [], "meter_20ms_dbfs": TS["meter_20ms_dbfs"]}
B.DUR = TS["duration_s"]; B.REG = []          # strum: 0 clip events -> no clip markers on the waveforms
B.CLIP_T = None; B.REC_T = TS["record"]["timer"]; B.REC_LEVEL = TS["record"]["meter_dbfs"]
assert TS["clips_s"] == [] and TS["duration_mss"] == B.mss(B.DUR)

def _record(timer, level, clip_stamp=None, recording=True):
    """Record in the built app's terms: timer + meter from the same 20 ms buffer when recording; the latch only when a real clip latched.
    V5B: the meter always follows the live level (latched=False); a latched clip is shown by the 4 dp rim and a filled record-red badge (white text, no LED). The tune-up hint is only in the ready state."""
    lit = clip_stamp is not None
    # V5B amendment: filled record-red badge, white text. LED dropped — #FF5A6A on #C8102E is only 1.94:1, not visible on the fill.
    latch = f'<button class="latch" aria-label="Clipped at {clip_stamp}">Clipped at {clip_stamp}</button>' if lit else ""
    zone = '<span class="zl">too loud zone</span>'
    aria = "Input level, idle" if not recording else f"Input level {int(level)} dB"
    status = ('<span class="ledw"><i class="led on"></i>Recording</span>' if recording
              else '<span class="ledw idle"><i class="led"></i>Ready</span>')
    hint = (f'<div class="hint">{B.ic("fork", 18)}<span>{B.COPY["hint"]}</span>'
            f'<button class="x" aria-label="Dismiss hint">{B.ic("close", 18)}</button></div>') if not recording else ""
    foot = ("Stop", "Stop recording", "fsw rec") if recording else ("Record", "Record", "fsw rec ready")
    h = f'''{B.status("on-label")}
<div class="lbl strip">{B.ic("info", 18)}<div><b>{B.COPY["banner_b"]}</b> {B.COPY["banner"]}</div></div>
<div class="body">
 <div class="row hd"><span class="caps">New take</span><span class="caps r">Riffinery · R-1</span></div>
 <div class="disp rec{" latched" if lit else ""}">
   <div class="row">{status}{latch}</div>
   <div class="timer">{B.seg7(timer)}</div>
   <div class="ml"><span>Input level</span>{zone}</div>
   <div class="ladder" role="img" aria-label="{aria}">{"".join(f'<i class="{c}"></i>' for c in B.seg_classes(level, latched=False))}</div>
   {B.mscale()}
 </div>
 {hint}
 <div class="foot">
   <div class="fl"><span class="caps">Footswitch</span><span class="big">{foot[0]}</span></div>
   <button class="{foot[2]}" aria-label="{foot[1]}"><span class="sq"></span></button>
 </div>
</div>{B.gesture()}'''
    assert "knob" not in h and "Tone" not in h   # records dry first: nothing on Record suggests monitoring through the amp
    return h
def record_ready(): return _record("0:00", -60.0, recording=False)
def record(): return _record(TS["record"]["timer"], TS["record"]["meter_dbfs"])
def record_clipped(): return _record(TC["record"]["timer"], TC["record"]["meter_dbfs"], TC["clip_stamp"])
assert "Tune up first" in record_ready() and "Tune up first" not in record() and "Tune up first" not in record_clipped()
assert 'class="hl"' not in record_clipped() and "too loud zone, lit" not in record_clipped()
assert "latched" in record_clipped() and "Clipped at" in record_clipped()
assert '<i class="led on"></i>Clipped at' not in record_clipped()  # LED dropped from the filled badge (1.94:1 on the fill)


def review():
    """Clean take: no clip markers and no 'Too loud in places' card (v1.2 shows that card only if clipping is detected; it has no clean-state card)."""
    D_, P_ = B.DUR, B.POS_REV
    return f'''{B.status()}
<div class="body">
 <div class="row hd2"><h1 class="t1">Take 3</h1><span class="caps tag">{B.ic("raw", 16)} Original · untouched</span></div>
 <div class="disp wv">{B.bars(B.TK["peaks_96"], 360, 200, "hollow", P_)}
   <div class="row tm"><span class="pos">{B.seg7(B.mss(P_ * D_))}</span><span class="dur">{B.mss(D_)}</span></div></div>
 <div class="row tr"><button class="fsw sm" aria-label="Play">{B.ic("play", 26)}</button></div>
 <p class="nxt">Next: an <b>amp-style preset</b> (input gain, low cut, EQ, drive, output guard). You can tweak it after.</p>
 <div class="foot2"><button class="tb">Re-record</button><button class="blk pri" aria-label="Apply tone" aria-description="Opens the Tone screen to shape this take.">Apply tone{B.ic("chain", 22)}</button></div>
</div>{B.gesture()}'''
def transport():
    return f'''<div class="tport" role="group" aria-label="Listen">
  <div class="tprow"><button class="fsw tpb2 on" aria-label="Pause">{B.ic("pause", 24)}</button>
   <div class="disp tpd"><div class="row tm"><span class="pos" aria-label="Position {B.mss(B.POS_SND * B.DUR)}">{B.seg7(B.mss(B.POS_SND * B.DUR))}</span><span class="dur" aria-label="Length {B.mss(B.DUR)}">{B.mss(B.DUR)}</span></div></div></div>
  <div class="tptags"><span class="rpt" role="status" aria-label="Repeat, on"><i class="led on"></i>Repeat</span><span class="stamp">AMP-SIM PREVIEW</span></div>
 </div>'''
def tone():
    """A4c: pinned transport (play/pause, position, Repeat state, AMP-SIM PREVIEW); controls scroll above it. Chain is the real a4a-2 order."""
    def kb(name):
        return (f'<div class="kc" {B.sl_attrs(name)}>'
                f'{B.knob(B.frac(name), 64, name, B.frac(name, B.PARAMS[name][3]))}'
                f'<span class="caps">{name}</span><span class="kv">{B.fmt(name)}</span></div>')
    def hdr(name, sub, sw):
        if sw == "lock":
            r = f'<span class="aon">{B.ic("lock", 13)}<i class="led on"></i>Always on</span>'
        elif sw == "off":
            r = '<span class="aon">Off</span>'
        else:
            r = f'<span class="sw"><i class="led on"></i>{B.toggle()}<b>On</b></span>'
        return f'<div class="mh"><div><b>{name}</b><span class="sub">{sub}</span></div>{r}</div>'
    chain = ["Input gain", "Low cut", "EQ", "Drive", "Output guard"]
    aria = "Input gain, then Low cut, then EQ, then Drive, then Output guard"
    flow = "".join(f'<span class="fb"><i></i><em>{n}</em></span>' for n in chain)
    low_mod = f'<div class="mod w">{hdr("Low cut", "trims phone-mic rumble", "off")}</div>'
    h = f'''{B.status()}
<div class="body tone">
 <div class="tscroll">
 <div class="row hd2"><h1 class="t1 s">Amp-style preset</h1><span class="rr"><button class="tb sm">Reset</button><button class="x" aria-label="Close">{B.ic("close", 20)}</button></span></div>
 <div class="flow" role="img" aria-label="{aria}">{flow}</div>
 <div class="panel">
  <div class="mod w">{hdr("Input gain", "your take is levelled first, then this adds or cuts", "sw")}<div class="ks">{kb("Gain")}</div></div>
  {low_mod}
  <div class="mod w">{hdr("EQ", "", "sw")}<div class="ks">{kb("Bass")}{kb("Mid")}{kb("Treble")}</div></div>
  <div class="mod w">{hdr("Drive", "how hard the amp is pushed", "sw")}<div class="ks">{kb("Drive")}</div></div>
  <div class="mod w">{hdr("Output guard", "stops the sound from clipping", "lock")}</div>
 </div>
 </div>
 {transport()}
</div>{B.gesture()}'''
    assert "Speaker" not in h
    assert "Level-matched" not in h
    assert "placeholder" not in h.lower()
    assert "Hz" not in h and "HPF" not in h and "hpf" not in h.lower()
    assert "Original" not in h and "Toned" not in h
    assert 'role="status"' in h and "Repeat" in h and "AMP-SIM PREVIEW" in h
    assert "trims phone-mic rumble" in h
    assert "stops the sound from clipping" in h and "stops the export" not in h
    assert "Always on" in h
    assert '<span class="aon">Off</span>' in low_mod and "Always on" not in low_mod
    assert B.ic("lock", 13) not in low_mod and 'class="led' not in low_mod and 'class="tg' not in low_mod
    return h
_r, _c = TS["record"], TC["record"]
SND = sound_v5.build(B, TS, B.ic)
SCREENS = [("record-ready", record_ready, " · ready · timer 0:00, meter idle, tune-up hint visible, Record footswitch"),
           ("record", record, f" · clean · strum (alomsound) at {_r['timer']}: 20 ms buffer {_r['buffer_span_s'][0]:.2f}–{_r['buffer_span_s'][1]:.2f} s, peak {_r['meter_dbfs']:.2f} dBFS; hint hidden".replace("-", "−")),
           ("review", review, f" · strum, 0 clips: no warning card · at {B.mss(B.POS_REV * B.DUR)} of {B.mss(B.DUR)} · Apply tone enabled, opens Tone"),
           ("sound", SND["sound"], f" · A5 step 2 · Toned playing, level-matched tag lit · at {B.mss(B.POS_SND * B.DUR)} of {B.mss(B.DUR)} · Toned waveform illustrative until the app renders it"),
           ("sound-matching", SND["matching"], " · tag unlit, reads Matching level… after a tone change; no countdown, no spinner"),
           ("sound-original", SND["original"], " · Original playing, level-matched tag lit"),
           ("sound-original-down", SND["original_down"], " · A5 step 2 fix: tone golden, Original turned down about 3 dB, tag lit, Toned playing"),
           ("sound-silent", SND["silent"], " · A5 step 2 fix: silent take, tag unlit reads Level can't be measured; no countdown, no spinner"),
           ("sound-export-run", SND["run"], " · Export WAV running: progress from rendered samples, Cancel"),
           ("sound-export-done", SND["done"], " · Export done"),
           ("sound-export-cancel", SND["cancel"], " · Export cancelled"),
           ("sound-export-full", SND["full"], " · Export failed: storage full"),
           ("tone", tone, f" · transport pinned, at {B.mss(B.POS_SND * B.DUR)} of {B.mss(B.DUR)} · A4c chain: Input gain → Low cut → EQ → Drive → Output guard; Repeat on"),
           ("record-clipped", record_clipped, f" · clipped · from app capture (emulator) · Easy Soup (Evandro.Meneses) at {_c['timer']}: 20 ms buffer {_c['buffer_span_s'][0]:.2f}–{_c['buffer_span_s'][1]:.2f} s, peak {_c['meter_dbfs']:.2f} dBFS; first clip {TC['first_clip_s']:.3f} s; 4 dp record-red rim, filled record-red clip badge, live meter (no latched solid zone)".replace("-", "−"))]


CSS5 = lambda S: f"""
.d-stompbox .abl{{color:var(--ab-off)}}.d-stompbox .abl.on{{color:var(--ab-on)}}
.d-stompbox .lm{{display:flex;align-items:baseline;flex-wrap:wrap;gap:4px 8px;margin:2px 16px 0}}
.d-stompbox .lmt{{font:800 {S(11)}/1.2 'Archivo';font-stretch:87%;letter-spacing:1.6px;text-transform:uppercase;color:var(--on-surface);border:1.5px solid var(--on-surface);padding:3px 6px 2px}}
.d-stompbox .lmd{{font-size:{S(12)};color:var(--on-surface-variant)}}
.d-stompbox .stamprow{{padding:0 16px 8px}}.d-stompbox .stamp{{display:inline-block;color:var(--stamp);border-color:var(--stamp)}}
.d-stompbox .notch{{fill:var(--notch)}}
/* A4c: every Tone module is full width, so the v4 first-cell right border is gone */
.d-stompbox .mod{{padding:5px 12px 3px 16px}}.d-stompbox .mod:nth-child(1){{border-right:none;padding-top:13px}}
.d-stompbox .flow{{margin-bottom:4px}}.d-stompbox .ks{{margin-top:2px}}
/* A4c: Repeat is a visible state, not a chip that looks like a control */
.d-stompbox .rpt{{display:inline-flex;align-items:center;gap:6px;font:700 {S(12)}/1 'Archivo';color:var(--on-surface)}}
/* v5.1 chain stops: five equal cells, stop and label centred, rule from first to last stop; 200 %: two columns with wider gaps */
.d-stompbox .flow{{position:relative;border-top:none}}.d-stompbox .flow::before{{content:"";position:absolute;top:0;left:10%;right:10%;border-top:1.5px solid var(--on-surface)}}
.d-stompbox .fb{{align-items:center;text-align:center}}.d-stompbox .fb em{{font-stretch:87%;letter-spacing:.6px}}
.fs2 .d-stompbox .flow::before{{display:none}}.fs2 .d-stompbox .flow{{gap:10px 16px}}.fs2 .d-stompbox .fb{{align-items:center;text-align:left}}
/* v5.1 Tone transport: pinned under a scrolling control area */
.d-stompbox .body.tone{{min-height:0;padding-bottom:0}}.fs2 #v5-tone{{height:776px;overflow:hidden}}
.d-stompbox .tscroll{{flex:1;min-height:0;overflow-y:auto}}.d-stompbox .tscroll .panel{{border-bottom:none}}
.d-stompbox .tport{{flex:none;border-top:2px solid var(--on-surface);padding:8px 16px 6px;display:flex;flex-direction:column;gap:6px;background:var(--surface)}}
.d-stompbox .tprow{{display:flex;align-items:center;gap:14px}}.d-stompbox .fsw.tpb2{{width:56px;height:56px;box-shadow:0 0 0 3px var(--surface),0 0 0 5px var(--on-surface);margin-left:5px}}
.d-stompbox .tpd{{flex:1;min-width:0;padding:8px 0}}.d-stompbox .tpd .tm{{padding:0 12px;display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:4px 10px}}
.d-stompbox .tport .ab{{padding:2px 0 0;min-height:48px}}
.d-stompbox .tptags{{display:flex;flex-wrap:wrap;align-items:center;gap:8px 14px}}.d-stompbox .tptags .stamp{{color:var(--stamp);border-color:var(--stamp)}}
.d-stompbox .hint{{padding:6px 4px 6px 16px}}.d-stompbox .zl{{color:var(--on-display-variant)}}
.d-stompbox .tpb{{flex:1;min-width:0;min-height:48px;display:flex;align-items:center;gap:8px;background:none;border:0;padding:0;margin:0;color:inherit;font:inherit;text-align:left;cursor:pointer}}
/* V5B Record: ready state, live meter in the too-loud zone, 4 dp latch rim on the surface around the housing, filled clip badge */
.d-stompbox .ledw.idle{{color:var(--on-display-variant)}}
.d-stompbox .fsw.rec.ready .sq{{border-radius:50%}}
.d-stompbox .disp.latched{{box-shadow:0 0 0 4px var(--record);margin:4px}}
.d-stompbox .latch{{border:0;background:var(--record);color:var(--on-record);padding:0 12px}}
.d-stompbox .ladder i.h.on{{background:repeating-linear-gradient(-45deg,var(--meter-hot) 0 5px,var(--meter-track) 5px 6px)}}
{sound_v5.CSS(S)}
"""

def build(scale):
    B.SCALE = scale; S = B.S
    frames = "".join(f'<div class="frame"><span class="lab">{VER} · {s}{" · 200% font" if scale == 2 else ""}{note}</span><div class="screen" id="v5-{s}" data-screen="{s}">{fn()}</div></div>' for s, fn, note in SCREENS)
    html = (f"<!doctype html><html lang='en'><head><meta charset='utf-8'><title>Riffinery v5.1</title><style>{B.faces()}{base5()}{css_st5()}{CSS5(S)}</style></head>"
            f"<body class='{'fs2' if scale == 2 else 'fs1'}'><div class='wrap d-stompbox' style='{vars5()}'>{frames}</div></body></html>")
    OUT.mkdir(exist_ok=True); (OUT / f"mockups-v5-fs{scale}.html").write_text(html, encoding="utf-8")

if __name__ == "__main__":
    for sc in (1, 2): build(sc)
    print("ok")
