"""Riffinery v5 screens: the Stompbox direction (v4 layout, type and components, reused from build_mockups_v4) on the v5 blue palette.
v5 changes vs v4 Stompbox: palette_v5 colours; EQ placeholder range +-12 dB (A4 brief pending); "Level-matched" on the A/B switch (v1.2);
"AMP-SIM PREVIEW" stamp also on Tone; Record has no knobs or tone controls (records dry first).
Run: python3 build_mockups_v5.py -> ../v5/mockups-v5-fs1.html, -fs2.html. v4 files are not touched."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build_mockups_v4 as B
import palette_v5 as P5
D = pathlib.Path(__file__).resolve().parent.parent; OUT = D / "v5"
# placeholder knob ranges until the A4 brief (PM 18:15/18:16): gain +-12 dB, drive 0-10, EQ +-12 dB per band
B.PARAMS.update({"Bass": (-12, 12, 1, 0, " dB"), "Mid": (-12, 12, 1, 1, " dB"), "Treble": (-12, 12, 1, 0, " dB")})
# Drive (Skeptical Guitarist review, 19 Nov): 0-10 in 0.5 steps (20 steps), preset default 3 -- placeholder until the A4 brief
B.PARAMS["Drive"] = (0, 10, 0.5, 3, ""); B.CUR["Drive"] = 3
B.COPY["sub"] = B.COPY["sub"].replace("Drive 6", "Drive 3"); assert "Drive 3" in B.COPY["sub"]
DP_STEP = {"Gain": 8, "Drive": 8, "Bass": 8, "Mid": 8, "Treble": 8}   # coarse dp per step; fine mode = 4x the distance, same step size
# v5.1: only Archivo and DSEG7 are embedded or named; BASE's Atkinson Hyperlegible Next (status bar, body, frame captions) is swapped for Archivo
B.FONTS[:] = [f for f in B.FONTS if f[0] in ("Archivo", "DSEG7")]
def base5():
    h = B.BASE().replace("'Atkinson Hyperlegible Next'", "'Archivo'"); assert "Atkinson" not in h
    c = "letter-spacing:1px;text-transform:uppercase}"; assert c in h      # frame captions (outside the phone): sentence case, no tracking
    return h.replace(c, "letter-spacing:0}")
# v5.1: the warning label loses its hazard-tape stripe (decoration only). The meter's hatched too-loud zone stays: it is the non-colour cue for that zone.
TAPE = "background-image:repeating-linear-gradient(-45deg,var(--on-label) 0 4px,transparent 4px 9px);background-size:100% 6px;background-repeat:no-repeat;background-position:0 0;padding-top:14px"
def css_st5(): h = B.CSS_ST(); assert TAPE in h; return h.replace(TAPE, "")
VER = "v5.1"
def vars5(): return ";".join(f"--{B.kebab(a)}:{v}" for a, v in P5.SCHEME.items())

def record():
    h = B.st_record()
    assert "knob" not in h and "Tone" not in h   # records dry first: nothing on Record suggests monitoring through the amp
    return h
def review(): return B.st_review()
def sound():
    h = B.st_sound()
    # review fix: no value-only mini knobs; the preset block (label, name, summary, chevron) is one 48 dp button that opens Tone
    i0 = h.index('<span class="minis">'); h = h[:i0] + h[h.index("</span></div>", i0) + 7:]
    assert "minis" not in h and "knob" not in h
    a = '<div class="tp"><span class="caps">Tone</span>'
    assert a in h
    h = h.replace(a, '<button class="tpb" aria-label="Edit tone" aria-describedby="tone-sum"><span class="tp"><span class="caps">Edit tone</span>', 1)   # span: a button may only hold phrasing content
    h = h.replace(f'<span class="sub">{B.COPY["sub"]}</span>', f'<span class="sub" id="tone-sum">{B.COPY["sub"]}</span>', 1)
    j = h.index('</div>', h.index('id="tone-sum"')); h = h[:j] + "</span>" + h[j + 6:]; j += 7   # end of .tp
    k = h.index('</svg>', j) + 6                                  # end of chevron icon
    h = h[:k] + "</button>" + h[k:]
    a = '<span class="abl on">'
    i = h.index("</div>", h.index(a))
    return h[:i + 6] + '\n <div class="lm"><span class="lmt">Level-matched</span></div>' + h[i + 6:]
def ab_block():
    """The Original/Toned switch exactly as on Sound (icon + weight + check mark + switch position, not colour alone) and its Level-matched tag."""
    h = B.st_sound(); i = h.index('<div class="ab"'); j = h.index("</div>", i) + 6
    return h[i:j], '<span class="lmt">Level-matched</span>'
def transport():
    ab, lm = ab_block()
    return f'''<div class="tport" role="group" aria-label="Listen">
  <div class="tprow"><button class="fsw tpb2 on" aria-label="Pause">{B.ic("pause", 24)}</button>
   <div class="disp tpd"><div class="row tm"><span class="pos" aria-label="Position {B.mss(B.POS_SND * B.DUR)}">{B.seg7(B.mss(B.POS_SND * B.DUR))}</span><span class="dur" aria-label="Length {B.mss(B.DUR)}">{B.mss(B.DUR)}</span></div></div></div>
  {ab}
  <div class="tptags">{lm}<span class="stamp">AMP-SIM PREVIEW</span></div>
 </div>'''
def tone():
    """v5.1: a pinned transport at the bottom (play/pause, position, Original/Toned + Level-matched, AMP-SIM PREVIEW stamp); the controls scroll above it."""
    h = B.st_tone()
    a = '<div class="body tone">'; i = h.index(a) + len(a)
    end = h.rindex('</div><div class="gest">')
    return h[:i] + '\n <div class="tscroll">' + h[i:end] + ' </div>\n ' + transport() + '\n' + h[end:]
SCREENS = [("record", record, ""), ("review", review, ""), ("sound", sound, " · Drive 3 is a placeholder default until the A4 brief"), ("tone", tone, " · transport pinned · knob ranges and Drive default 3 are placeholders until the A4 brief")]

CSS5 = lambda S: f"""
.d-stompbox .abl{{color:var(--ab-off)}}.d-stompbox .abl.on{{color:var(--ab-on)}}
.d-stompbox .lm{{display:flex;align-items:baseline;flex-wrap:wrap;gap:4px 8px;margin:2px 16px 0}}
.d-stompbox .lmt{{font:800 {S(11)}/1.2 'Archivo';font-stretch:87%;letter-spacing:1.6px;text-transform:uppercase;color:var(--on-surface);border:1.5px solid var(--on-surface);padding:3px 6px 2px}}
.d-stompbox .lmd{{font-size:{S(12)};color:var(--on-surface-variant)}}
.d-stompbox .stamprow{{padding:0 16px 8px}}.d-stompbox .stamp{{display:inline-block;color:var(--stamp);border-color:var(--stamp)}}
.d-stompbox .notch{{fill:var(--notch)}}
/* v5.1 chain stops: five equal cells, stop and label centred, rule from first to last stop; 200 %: two columns with wider gaps */
.d-stompbox .flow{{position:relative;border-top:none}}.d-stompbox .flow::before{{content:"";position:absolute;top:0;left:10%;right:10%;border-top:1.5px solid var(--on-surface)}}
.d-stompbox .fb{{align-items:center;text-align:center}}.d-stompbox .fb em{{font-stretch:87%;letter-spacing:.6px}}
.fs2 .d-stompbox .flow::before{{display:none}}.fs2 .d-stompbox .flow{{gap:10px 16px}}.fs2 .d-stompbox .fb{{align-items:center;text-align:left}}
/* v5.1 Tone transport: pinned under a scrolling control area */
.d-stompbox .body.tone{{min-height:0;padding-bottom:0}}.fs2 #v5-tone{{height:776px;overflow:hidden}}
.d-stompbox .tscroll{{flex:1;min-height:0;overflow-y:auto}}.d-stompbox .tscroll .panel{{border-bottom:none}}
.d-stompbox .tport{{flex:none;border-top:2px solid var(--on-surface);padding:10px 16px 8px;display:flex;flex-direction:column;gap:6px;background:var(--surface)}}
.d-stompbox .tprow{{display:flex;align-items:center;gap:14px}}.d-stompbox .fsw.tpb2{{width:56px;height:56px;box-shadow:0 0 0 3px var(--surface),0 0 0 5px var(--on-surface);margin-left:5px}}
.d-stompbox .tpd{{flex:1;min-width:0;padding:8px 0}}.d-stompbox .tpd .tm{{padding:0 12px;display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:4px 10px}}
.d-stompbox .tport .ab{{padding:2px 0 0;min-height:48px}}
.d-stompbox .tptags{{display:flex;flex-wrap:wrap;align-items:center;gap:8px 14px}}.d-stompbox .tptags .stamp{{color:var(--stamp);border-color:var(--stamp)}}
.d-stompbox .hint{{padding:6px 4px 6px 16px}}
.d-stompbox .tpb{{flex:1;min-width:0;min-height:48px;display:flex;align-items:center;gap:8px;background:none;border:0;padding:0;margin:0;color:inherit;font:inherit;text-align:left;cursor:pointer}}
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
