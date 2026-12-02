"""A5 Step 2: the Sound frame (A/B switch, level-match tag, chain summary, Export WAV and its states).
Imported by build_mockups_v5.py (which owns B = build_mockups_v4 and the A2b take). Design only: nothing here is code for the app.
All numbers come from real data: take 42.18 s, 48 kHz mono, 2,024,640 frames (take-v5-strum.json); export = native rate, 24-bit PCM WAV (STATUS 2026-11-19 16:40);
match gains from tests/golden_a5/level_match.json (starter −9.718161 dB on Toned, tone setting −3.094516 dB on Original).
File name: take-<n>_amp-sim-preview_d<drive>_<HHMM>.wav (PM, 2026-12-02 01:45). 0941 matches the 9:41 status bar."""
FRAMES, RATE, CH, BYTES = 2024640, 48000, 1, 3
SIZE_B = FRAMES * CH * BYTES + 44                      # 24-bit mono PCM + 44-byte header
SIZE_MB = f"{SIZE_B / 1e6:.1f}"                        # decimal MB, as Android's storage settings show it  -> 6.1
RENDERED = 1100000                                     # frames rendered in the 'exporting' frame (illustrative, 54 %)
PCT = RENDERED * 100 // FRAMES
HHMM = "0941"                                          # the clock on the frame (9:41)
WHERE = "Music/Riffinery"
# A/B split gains from the golden table. The split never boosts: one side is 0, the other is negative (or both 0).
SETTINGS = {
    "starter": {"vals": {"Gain": 0, "Bass": 0, "Mid": 1, "Treble": -1, "Drive": 3},
                "dry_gain": 0.0, "toned_gain": -9.718161},
    "tone":    {"vals": {"Gain": -3, "Bass": 4, "Mid": -3, "Treble": 5, "Drive": 0},
                "dry_gain": -3.094516, "toned_gain": 0.0},
}
SILENT_PEAKS = [1e-5] * 96                             # illustrative quiet take; not the alomsound strum
def round_db(g):
    """Nearest 1 dB; a half rounds away from zero. 0 means no note (|g| < 0.5)."""
    if g == 0: return 0
    return int(abs(g) + 0.5)
def file_name(drive):
    d = int(drive) if float(drive) == int(drive) else drive
    return f"take-3_amp-sim-preview_d{d}_{HHMM}.wav"
def note_copy(dry_g, toned_g):
    nt, nd = round_db(toned_g), round_db(dry_g)
    if nt == 0 and nd == 0: return None
    if nt: return f"To match them, Toned is turned down about {nt} dB, so this is quieter than the Tone screen."
    return f"To match them, Original is turned down about {nd} dB."
FILE = file_name(SETTINGS["starter"]["vals"]["Drive"])  # export frames are the starter setting
assert FILE == "take-3_amp-sim-preview_d3_0941.wav"
assert note_copy(0.0, -9.718161) == "To match them, Toned is turned down about 10 dB, so this is quieter than the Tone screen."
assert note_copy(-3.094516, 0.0) == "To match them, Original is turned down about 3 dB."
assert note_copy(0.0, 0.0) is None
assert round_db(-11.804428) == 12 and round_db(-10.607683) == 11 and round_db(-13.14118) == 13
assert round_db(-9.884633) == 10 and round_db(0.4) == 0 and round_db(0.5) == 1
COPY = dict(
    tag_on="Level-matched", tag_off="Matching level…", tag_silent="Level can't be measured",
    lm_on="Original and Toned are set to the same loudness, so you hear the tone, not the volume.",
    lm_off="You changed the tone, so the level is being measured again. Until that finishes, Toned may be louder or quieter than Original.",
    lm_silent="This take is too quiet to compare fairly.",
    exp_btn="Export WAV",
    x_run="Exporting…", x_done="Exported", x_cancel="Export cancelled", x_full="Not enough storage",
    x_run_note="Playback is paused while this runs. The bar shows audio rendered so far, not a time estimate.",
    x_done_body=f"Saved as <b>{FILE}</b> in <b>{WHERE}</b>. Your original recording was not changed.",
    x_done_meta=f"{SIZE_MB} MB · 24-bit WAV · 48 kHz · mono · full level",
    x_cancel_body="Nothing was saved. Your original recording and your tone are unchanged.",
    x_full_body=f"Exporting this take needs about {SIZE_MB} MB free. Free up some space and try again. Nothing was saved.",
)
def exp_where(name, toned_down):
    tail = " The WAV is at full level, not turned down like Toned here." if toned_down else " The WAV is at full level."
    return f"Saves a new file, <b>{name}</b>, in <b>{WHERE}</b>. Your original recording is never changed.{tail}"
def build(B, TS, ic):
    mss = B.mss; D = B.DUR; P = B.POS_SND
    def chain(vals=None):
        g = lambda n: B.fmt(n, None if vals is None else vals[n])
        rows = [("Input gain", g("Gain"), ""), ("Low cut", "Always on", ""),
                ("EQ", f"Bass {g('Bass')} · Mid {g('Mid')} · Treble {g('Treble')}", ""), ("Drive", g("Drive"), ""),
                ("Output guard", "Always on", "stops the sound from clipping")]
        r = "".join(f'<span class="st"><b>{n}</b><span class="sv">{v}</span>{f"<span class=sc>{c}</span>" if c else ""}</span>' for n, v, c in rows)
        h = (f'<button class="chain" aria-label="Edit tone" aria-describedby="chain-sum"><span class="chh"><span class="caps">Your tone · Amp-style preset</span>'
             f'<span class="che">Edit tone{ic("chev", 20)}</span></span><span class="stops" id="chain-sum">{r}</span></button>')
        assert "Speaker" not in h and "stops the sound from clipping" in h and "export" not in h.lower()
        return h
    def head(): return f'<div class="row hd2"><h1 class="t1">Take 3</h1><span class="stamp">AMP-SIM PREVIEW</span></div>'
    def sound(state="matched", playing="Toned", setting="starter"):
        st = SETTINGS[setting]; fname = file_name(st["vals"]["Drive"]); note = note_copy(st["dry_gain"], st["toned_gain"]) if state == "matched" else None
        if state == "matched":
            tag = f'<span class="lmt on"><i class="led on"></i>{COPY["tag_on"]}</span>'; live, sent = "Level-matched", COPY["lm_on"]
        elif state == "matching":
            tag = f'<span class="lmt off"><i class="led"></i>{COPY["tag_off"]}</span>'; live, sent = "Matching level", COPY["lm_off"]
        else:
            tag = f'<span class="lmt off"><i class="led"></i>{COPY["tag_silent"]}</span>'; live, sent = "Level can't be measured", COPY["lm_silent"]
        tone = playing == "Toned"
        peaks = SILENT_PEAKS if state == "silent" else B.TK["peaks_96"]
        wave = B.bars(peaks, 360, 100, "solid" if tone else "hollow", P)
        led = "tn" if tone else "og"
        def cell(n):
            on = n == playing
            return f'<button class="abc" role="radio" aria-checked="{"true" if on else "false"}">{ic("check", 18) if on else ""}{n}</button>'
        h = f'''{B.status()}
<div class="body tone sdb">
 {head()}
 <div class="tscroll">
 <div class="disp wv wvs">{wave}
   <div class="row tm"><span class="pos">{B.seg7(mss(P * D))}</span><span class="pl"><i class="led {led}"></i>Playing: {playing}</span><span class="dur">{mss(D)}</span></div></div>
 <div class="abrow"><button class="fsw tpb2 on" aria-label="Pause">{ic("pause", 24)}</button>
  <div class="abs" role="radiogroup" aria-label="Compare Original or Toned">{cell("Original")}{cell("Toned")}</div></div>
 <div class="lmrow" role="status" aria-live="polite" aria-label="{live}">{tag}</div>
 <p class="lms">{sent}</p>
 {f'<p class="lmn">{note}</p>' if note else ""}
 {chain(st["vals"])}
 <div class="exp"><p class="exw" id="exp-where">{exp_where(fname, round_db(st["toned_gain"]) > 0 and state == "matched")}</p>
  <button class="blk pri exb" aria-label="{COPY["exp_btn"]}" aria-describedby="exp-where"><span>{COPY["exp_btn"]}</span>{ic("save", 26)}</button></div>
 </div>
</div>{B.gesture()}'''
        assert "Speaker" not in h and "preset" not in h.replace("Amp-style preset", "") and "spinner" not in h.lower()
        assert ("Level-matched" in h) == (state == "matched")
        assert ("Matching level" in h) == (state == "matching")
        assert ("Level can't be measured" in h) == (state == "silent")
        if state == "matched" and setting == "tone":
            assert "Original is turned down about 3 dB" in h and "quieter than the Tone screen" not in h
            assert "d0_0941" in h and "not turned down like Toned here" not in h
        if state == "matched" and setting == "starter":
            assert "Toned is turned down about 10 dB" in h and "d3_0941" in h
        return h
    def export(state):
        m_run = f'''<div class="disp xd"><div class="xr"><span class="xs">{B.seg7(mss(RENDERED / RATE))}</span><span class="xo">of {mss(D)} rendered</span><span class="xp2">{PCT}%</span></div>
   <div class="pbar" role="progressbar" aria-label="Export progress" aria-valuemin="0" aria-valuemax="100" aria-valuenow="{PCT}" aria-valuetext="{PCT} percent, {mss(RENDERED / RATE)} of {mss(D)} rendered"><i style="width:{PCT}%"></i></div></div>'''
        file_ = f'<div class="xf"><span class="caps">File</span><b>{FILE}</b><span>{WHERE}</span></div>'
        if state == "run":
            body = (f'<h2 class="xh" role="status" aria-live="polite">{COPY["x_run"]}</h2>{m_run}<p class="xm">{COPY["x_run_note"]}</p>{file_}'
                    f'<div class="xa"><button class="b2" aria-label="Cancel export">Cancel</button></div>')
        elif state == "done":
            body = (f'<h2 class="xh" role="status" aria-live="polite"><span class="xi">{ic("check", 28)}</span>{COPY["x_done"]}</h2><p class="xb">{COPY["x_done_body"]}</p>'
                    f'<p class="xm">{COPY["x_done_meta"]}</p><div class="xa"><button class="blk pri exb" aria-label="Done"><span>Done</span>{ic("chev", 26)}</button></div>')
        elif state == "cancel":
            body = (f'<h2 class="xh" role="status" aria-live="polite">{COPY["x_cancel"]}</h2><p class="xb">{COPY["x_cancel_body"]}</p>'
                    f'<div class="xa"><button class="blk pri exb" aria-label="Export again"><span>Export again</span>{ic("save", 26)}</button><button class="b2" aria-label="Back to Sound">Back to Sound</button></div>')
        else:
            body = (f'<div class="lbl xw"><div class="xwh">{ic("warn", 20)}<b>{COPY["x_full"]}</b></div><p>{COPY["x_full_body"]}</p></div>'
                    f'<div class="xa"><button class="blk pri exb" aria-label="Try again"><span>Try again</span>{ic("save", 26)}</button><button class="b2" aria-label="Back to Sound">Back to Sound</button></div>')
        h = f'''{B.status()}
<div class="body tone sdb">
 {head()}
 <div class="tscroll"><section class="xp" aria-label="Export WAV" role="region"><span class="caps">{COPY["exp_btn"]}</span>
  {body}</section></div>
</div>{B.gesture()}'''
        assert "Speaker" not in h
        if state in ("run", "done"):
            assert FILE in h
        return h
    return dict(sound=lambda: sound("matched", "Toned", "starter"),
                matching=lambda: sound("matching", "Toned", "starter"),
                original=lambda: sound("matched", "Original", "starter"),
                original_down=lambda: sound("matched", "Toned", "tone"),
                silent=lambda: sound("silent", "Toned", "starter"),
                run=lambda: export("run"), done=lambda: export("done"),
                cancel=lambda: export("cancel"), full=lambda: export("full"))

CSS = lambda S: f"""
/* A5 Step 2: Sound frame */
.d-stompbox .sdb .hd2{{flex:none}}
.fs2 #v5-sound,.fs2 #v5-sound-matching,.fs2 #v5-sound-original,.fs2 #v5-sound-original-down,.fs2 #v5-sound-silent,.fs2 #v5-sound-export-run,.fs2 #v5-sound-export-done,.fs2 #v5-sound-export-cancel,.fs2 #v5-sound-export-full{{height:776px;overflow:hidden}}
.d-stompbox .sdb .tscroll{{display:flex;flex-direction:column}}
.d-stompbox .disp.wv.wvs{{padding:10px 0 8px;flex:none}}.d-stompbox .disp.wv.wvs .wave{{height:84px}}
.d-stompbox .led.og{{background:var(--wave-original)}}
.d-stompbox .abrow{{display:flex;flex-wrap:wrap;align-items:center;gap:10px 14px;padding:14px 16px 0 21px;flex:none}}
.d-stompbox .abs{{display:flex;flex:1 1 220px;min-width:0;border:2px solid var(--on-surface)}}
.d-stompbox .abc{{flex:1;min-height:52px;display:flex;align-items:center;justify-content:center;gap:6px;border:0;background:transparent;color:var(--on-surface);font:700 {S(16)}/1 'Archivo';padding:0 6px;margin:0}}
.d-stompbox .abc+.abc{{border-left:2px solid var(--on-surface)}}
.d-stompbox .abc[aria-checked=true]{{background:var(--display);color:var(--on-display);font-weight:800}}
.fs2 .d-stompbox .abs{{flex-basis:100%}}
.d-stompbox .lmrow{{padding:12px 16px 0;flex:none}}
.d-stompbox .lmt{{display:inline-flex;align-items:center;gap:8px;font:800 {S(11)}/1.2 'Archivo';font-stretch:87%;letter-spacing:1.6px;text-transform:uppercase;padding:6px 9px 5px;margin:0}}
.d-stompbox .lmt.on{{background:var(--display);color:var(--on-display);border:2px solid var(--display)}}
.d-stompbox .lmt.off{{background:transparent;color:var(--on-surface-variant);border:2px dashed var(--ab-off);text-transform:none;letter-spacing:.6px;font-size:{S(13)};max-width:100%;white-space:normal;text-align:left}}
.d-stompbox .lmt.off .led{{background:transparent;border:2px solid var(--ab-off);width:10px;height:10px;box-sizing:border-box}}
.d-stompbox .lms{{margin:8px 16px 0;font:600 {S(13)}/1.35 'Archivo';color:var(--on-surface)}}
.d-stompbox .lmn{{margin:6px 16px 0;font:400 {S(12)}/1.35 'Archivo';color:var(--on-surface-variant)}}
.d-stompbox .chain{{display:block;width:calc(100% - 32px);margin:12px 16px 0;padding:6px 0 0;border:0;border-top:1.5px solid var(--on-surface);background:none;color:inherit;text-align:left;font-family:'Archivo';flex:none}}
.d-stompbox .chh{{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:0 8px;min-height:40px}}
.d-stompbox .che{{display:inline-flex;align-items:center;gap:2px;font:800 {S(13)}/1 'Archivo'}}
.d-stompbox .stops{{display:block;position:relative;padding:4px 0 6px 22px}}
.d-stompbox .stops::before{{content:"";position:absolute;left:5px;top:16px;bottom:18px;border-left:1.5px solid var(--on-surface)}}
.d-stompbox .st{{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:baseline;gap:0 10px;padding:3px 0;position:relative;font:400 {S(13)}/1.3 'Archivo'}}
.d-stompbox .st::before{{content:"";position:absolute;left:-22px;top:7px;width:11px;height:11px;background:var(--on-surface)}}
.d-stompbox .st b{{font-weight:700}}.d-stompbox .sv{{color:var(--on-surface-variant);font-variant-numeric:tabular-nums}}
.d-stompbox .sc{{flex-basis:100%;font-size:{S(12)};color:var(--on-surface-variant)}}
.d-stompbox .exp{{margin-top:auto;padding-top:10px;flex:none}}
.d-stompbox .exw{{margin:0 16px 10px;font:400 {S(12)}/1.35 'Archivo';color:var(--on-surface-variant)}}.d-stompbox .exw b{{color:var(--on-surface);font-weight:700;overflow-wrap:anywhere}}
.d-stompbox .blk.exb{{width:100%;min-width:0;min-height:68px;align-items:center;box-sizing:border-box}}
/* export states */
.d-stompbox .xp{{display:flex;flex-direction:column;gap:9px;padding:6px 0 0}}.d-stompbox .xp>*{{margin-left:16px;margin-right:16px}}.d-stompbox .xp>.xa{{margin:0}}
.d-stompbox .xh{{margin-top:0;margin-bottom:0;display:flex;align-items:center;gap:10px;font:800 {S(34)}/.95 'Archivo';font-stretch:72%;letter-spacing:-.5px}}
.d-stompbox .xi{{display:inline-flex;width:40px;height:40px;background:var(--display);color:var(--on-display);align-items:center;justify-content:center;flex:none}}
.d-stompbox .xb{{margin-top:0;margin-bottom:0;font:600 {S(14)}/1.4 'Archivo'}}.d-stompbox .xb b{{font-weight:800;overflow-wrap:anywhere}}
.d-stompbox .xm{{margin-top:0;margin-bottom:0;font:700 {S(12)}/1.35 'Archivo';color:var(--on-surface-variant)}}
.d-stompbox .disp.xd{{margin:0;padding:12px 16px 14px}}.d-stompbox .xp>.disp.xd{{margin-left:0;margin-right:0}}
.d-stompbox .xr{{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 10px}}
.d-stompbox .xs .seg{{font-size:{S(44)}}}
.d-stompbox .xo{{font:700 {S(13)}/1.2 'Archivo';color:var(--on-display-variant)}}.d-stompbox .xp2{{margin-left:auto;font:800 {S(22)}/1 'Archivo';color:var(--on-display)}}
.d-stompbox .pbar{{position:relative;height:14px;background:var(--meter-track);margin-top:14px}}.d-stompbox .pbar i{{position:absolute;left:0;top:0;bottom:0;background:var(--wave-toned)}}
.d-stompbox .xf{{display:flex;flex-direction:column;gap:2px;border-top:1.5px solid var(--on-surface);padding-top:8px;font:400 {S(13)}/1.3 'Archivo'}}.d-stompbox .xf b{{font-weight:800;font-size:{S(16)};overflow-wrap:anywhere}}
.d-stompbox .xa{{display:flex;flex-direction:column;gap:12px;align-items:stretch;padding-top:4px}}.d-stompbox .xa>.b2{{margin:0 16px}}
.d-stompbox .b2{{min-height:56px;min-width:120px;border:2px solid var(--on-surface);background:transparent;color:var(--on-surface);font:800 {S(16)}/1 'Archivo';padding:0 20px;align-self:flex-start}}
.d-stompbox .lbl.xw{{background:var(--label);color:var(--on-label);padding:12px 14px 14px;margin-left:0;margin-right:0}}.d-stompbox .xp>.lbl.xw{{margin-left:16px;margin-right:16px}}
.d-stompbox .xw p{{margin:6px 0 0;font:500 {S(14)}/1.4 'Archivo'}}.d-stompbox .xwh{{display:flex;align-items:center;gap:8px;font:800 {S(20)}/1.1 'Archivo'}}
"""
