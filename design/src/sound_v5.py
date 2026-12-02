"""A5 Step 2: the Sound frame (A/B switch, level-match tag, chain summary, Export WAV and its states).
Imported by build_mockups_v5.py (which owns B = build_mockups_v4 and the A2b take). Design only: nothing here is code for the app.
All numbers come from real data: take 42.18 s, 48 kHz mono, 2,024,640 frames (take-v5-strum.json); export = native rate, 24-bit PCM WAV (STATUS 2026-11-19 16:40);
starter-setting match gain -9.72 dB (tests/golden_a5/level_match.json, rounded to 'about 10 dB')."""
FRAMES, RATE, CH, BYTES = 2024640, 48000, 1, 3
SIZE_B = FRAMES * CH * BYTES + 44                      # 24-bit mono PCM + 44-byte header
SIZE_MB = f"{SIZE_B / 1e6:.1f}"                        # decimal MB, as Android's storage settings show it  -> 6.1
RENDERED = 1100000                                     # frames rendered in the 'exporting' frame (illustrative, 54 %)
PCT = RENDERED * 100 // FRAMES
FILE = "take-3_toned_amp-sim-preview.wav"; WHERE = "Music/Riffinery"
COPY = dict(
    tag_on="Level-matched", tag_off="Matching level…",
    lm_on="Original and Toned are set to the same loudness, so you hear the tone, not the volume.",
    lm_off="You changed the tone, so the level is being measured again. Until that finishes, Toned may be louder or quieter than Original.",
    lm_note="To match them, Toned is turned down about 10 dB, so this is quieter than the Tone screen.",
    exp_btn="Export WAV",
    exp_where=f"Saves a new file, <b>{FILE}</b>, in <b>{WHERE}</b>. Your original recording is never changed. The WAV is at full level, not turned down like Toned here.",
    x_run="Exporting…", x_done="Exported", x_cancel="Export cancelled", x_full="Not enough storage",
    x_run_note="Playback is paused while this runs. The bar shows audio rendered so far, not a time estimate.",
    x_done_body=f"Saved as <b>{FILE}</b> in <b>{WHERE}</b>. Your original recording was not changed.",
    x_done_meta=f"{SIZE_MB} MB · 24-bit WAV · 48 kHz · mono · full level",
    x_cancel_body="Nothing was saved. Your original recording and your tone are unchanged.",
    x_full_body=f"Exporting this take needs about {SIZE_MB} MB free. Free up some space and try again. Nothing was saved.",
)
def build(B, TS, ic):
    mss = B.mss; D = B.DUR; P = B.POS_SND
    def chain():
        g = lambda n: B.fmt(n)
        rows = [("Input gain", g("Gain"), ""), ("Low cut", "Always on", ""),
                ("EQ", f"Bass {g('Bass')} · Mid {g('Mid')} · Treble {g('Treble')}", ""), ("Drive", g("Drive"), ""),
                ("Output guard", "Always on", "stops the sound from clipping")]
        r = "".join(f'<span class="st"><b>{n}</b><span class="sv">{v}</span>{f"<span class=sc>{c}</span>" if c else ""}</span>' for n, v, c in rows)
        h = (f'<button class="chain" aria-label="Edit tone" aria-describedby="chain-sum"><span class="chh"><span class="caps">Your tone · Amp-style preset</span>'
             f'<span class="che">Edit tone{ic("chev", 20)}</span></span><span class="stops" id="chain-sum">{r}</span></button>')
        assert "Speaker" not in h and "stops the sound from clipping" in h and "export" not in h.lower()
        return h
    def head(): return f'<div class="row hd2"><h1 class="t1">Take 3</h1><span class="stamp">AMP-SIM PREVIEW</span></div>'
    def sound(matched=True, playing="Toned"):
        tag = (f'<span class="lmt on"><i class="led on"></i>{COPY["tag_on"]}</span>' if matched else f'<span class="lmt off"><i class="led"></i>{COPY["tag_off"]}</span>')
        live = "Level-matched" if matched else "Matching level"
        tone = playing == "Toned"
        wave = B.bars(B.TK["peaks_96"], 360, 100, "solid" if tone else "hollow", P)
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
 <p class="lms">{COPY["lm_on"] if matched else COPY["lm_off"]}</p>
 {f'<p class="lmn">{COPY["lm_note"]}</p>' if matched else ""}
 {chain()}
 <div class="exp"><p class="exw" id="exp-where">{COPY["exp_where"]}</p>
  <button class="blk pri exb" aria-label="{COPY["exp_btn"]}" aria-describedby="exp-where"><span>{COPY["exp_btn"]}</span>{ic("save", 26)}</button></div>
 </div>
</div>{B.gesture()}'''
        assert "Speaker" not in h and "preset" not in h.replace("Amp-style preset", "")
        assert ("Level-matched" in h) == matched and ("Matching level" in h) == (not matched) and "spinner" not in h.lower()   # tag rule: the lit text only with a measured gain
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
        return h
    return dict(sound=lambda: sound(True, "Toned"), matching=lambda: sound(False, "Toned"), original=lambda: sound(True, "Original"),
                run=lambda: export("run"), done=lambda: export("done"), cancel=lambda: export("cancel"), full=lambda: export("full"))

CSS = lambda S: f"""
/* A5 Step 2: Sound frame */
.d-stompbox .sdb .hd2{{flex:none}}
.fs2 #v5-sound,.fs2 #v5-sound-matching,.fs2 #v5-sound-original,.fs2 #v5-sound-export-run,.fs2 #v5-sound-export-done,.fs2 #v5-sound-export-cancel,.fs2 #v5-sound-export-full{{height:776px;overflow:hidden}}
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
.d-stompbox .lmt.off{{background:transparent;color:var(--on-surface-variant);border:2px dashed var(--ab-off);text-transform:none;letter-spacing:.6px;font-size:{S(13)}}}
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
