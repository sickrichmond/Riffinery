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
def tone():
    h = B.st_tone()
    a = '<div class="flow"'
    return h.replace(a, '<div class="stamprow"><span class="stamp">AMP-SIM PREVIEW</span></div>\n ' + a, 1)
SCREENS = [("record", record, ""), ("review", review, ""), ("sound", sound, " · Drive 3 is a placeholder default until the A4 brief"), ("tone", tone, " · knob ranges and Drive default 3 are placeholders until the A4 brief")]

CSS5 = lambda S: f"""
.d-stompbox .abl{{color:var(--ab-off)}}.d-stompbox .abl.on{{color:var(--ab-on)}}
.d-stompbox .lm{{display:flex;align-items:baseline;flex-wrap:wrap;gap:4px 8px;margin:2px 16px 0}}
.d-stompbox .lmt{{font:800 {S(11)}/1.2 'Archivo';font-stretch:87%;letter-spacing:1.6px;text-transform:uppercase;color:var(--on-surface);border:1.5px solid var(--on-surface);padding:3px 6px 2px}}
.d-stompbox .lmd{{font-size:{S(12)};color:var(--on-surface-variant)}}
.d-stompbox .stamprow{{padding:0 16px 8px}}.d-stompbox .stamp{{display:inline-block;color:var(--stamp);border-color:var(--stamp)}}
.d-stompbox .notch{{fill:var(--notch)}}
.d-stompbox .tpb{{flex:1;min-width:0;min-height:48px;display:flex;align-items:center;gap:8px;background:none;border:0;padding:0;margin:0;color:inherit;font:inherit;text-align:left;cursor:pointer}}
"""

def build(scale):
    B.SCALE = scale; S = B.S
    frames = "".join(f'<div class="frame"><span class="lab">v5 · {s}{" · 200% font" if scale == 2 else ""}{note}</span><div class="screen" id="v5-{s}" data-screen="{s}">{fn()}</div></div>' for s, fn, note in SCREENS)
    html = (f"<!doctype html><html lang='en'><head><meta charset='utf-8'><title>Riffinery v5</title><style>{B.faces()}{B.BASE()}{B.CSS_ST()}{CSS5(S)}</style></head>"
            f"<body class='{'fs2' if scale == 2 else 'fs1'}'><div class='wrap d-stompbox' style='{vars5()}'>{frames}</div></body></html>")
    OUT.mkdir(exist_ok=True); (OUT / f"mockups-v5-fs{scale}.html").write_text(html, encoding="utf-8")

if __name__ == "__main__":
    for sc in (1, 2): build(sc)
    print("ok")
