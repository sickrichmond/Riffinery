"""v5.1 take data from the A2b real takes as saved by the app on the emulator (no synthetic take). Audio stays local; only derived numbers
are written: ../take-v5-strum.json (clean state) and ../take-v5-clipped.json (clipped Record frame).
- Strum: "Acoustic Guitar G-D-C" by alomsound (CC BY 4.0), app take /workspace/riffinery-shots/a2b/strum/measure/take_20261119_210850.wav
- Clipped: "Easy Soup" by Evandro.Meneses (CC BY 4.0), app take /workspace/riffinery-shots/a2b/clipped/screens/take_20261119_212223.wav
Rules copied from the app: meter = peak of each 20 ms AudioRecord buffer (rate/50 samples) in dBFS, floor -60 (TakeRecorder/peakDbfs);
timer = floor(framesWritten / rate) after that buffer (formatMinSec); clip = first sample of a run of >= 3 consecutive |x| >= 0.99 on the
mono signal the app wrote (ClipDetector, CHANNEL_IN_MONO, so the saved WAV is already the app's mono)."""
import json, pathlib, struct, numpy as np
D = pathlib.Path(__file__).resolve().parent.parent
STRUM = pathlib.Path("/workspace/riffinery-shots/a2b/strum/measure/take_20261119_210850.wav")
CLIP = pathlib.Path("/workspace/riffinery-shots/a2b/clipped/screens/take_20261119_212223.wav")
def read(p):
    b = p.read_bytes(); i = 12; ch = sr = None
    while i < len(b):
        cid = b[i:i+4]; sz = struct.unpack("<I", b[i+4:i+8])[0]
        if cid == b"fmt ": fmt, ch, sr = struct.unpack("<HHI", b[i+8:i+16]); bits = struct.unpack("<H", b[i+22:i+24])[0]; assert fmt == 3 and bits == 32, (fmt, bits)
        if cid == b"data": x = np.frombuffer(b[i+8:i+8+sz], dtype="<f4").reshape(-1, ch); break
        i += 8 + sz + (sz & 1)
    m = x.mean(axis=1) if ch > 1 else x[:, 0]
    return m.astype(np.float64), sr, ch
def clips(x, sr, thr=0.99, run_min=3):
    hot = np.abs(x) >= thr; run = 0; start = 0; out = []; prev = -2   # walk only the hot samples
    for n in np.flatnonzero(hot):
        if n == prev + 1: run += 1
        else: run = 1; start = n
        if run == run_min: out.append(int(start))
        prev = n
    return out
def meter(x, sr):
    blk = sr // 50; nb = len(x) // blk
    pk = np.abs(x[:nb * blk]).reshape(nb, blk).max(axis=1)
    return [round(max(-60.0, 20 * float(np.log10(max(p, 1e-9)))), 2) for p in pk], blk
def peaks(x, n): return [round(float(s.max()), 5) for s in np.array_split(np.abs(x), n)]
def mss(t): t = int(t); return f"{t // 60}:{t % 60:02d}"
def side(p): return json.loads(p.with_suffix(".json").read_text())

# ---- strum, clean state
x, sr, ch = read(STRUM); sc = side(STRUM); m20, blk = meter(x, sr); ev = clips(x, sr)
assert sr == sc["sample_rate"] and len(x) == sc["frames"] and ch == 1 and ev == [] == sc["clip_events"]
REC_BUF = 600                               # the shown Record moment: 20 ms buffer #600 = take time 12.00-12.02 s
s = {"source_title": "Acoustic Guitar G-D-C", "author": "alomsound", "url": "https://freesound.org/people/alomsound/sounds/765330/", "licence": "CC BY 4.0",
     "take_wav": str(STRUM), "sample_rate": sr, "channels": ch, "frames": len(x), "duration_s": round(len(x) / sr, 3), "duration_mss": mss(len(x) / sr),
     "clips_s": [], "peak_dbfs": round(20 * np.log10(np.abs(x).max()), 2),
     "peaks_px360": peaks(x, 360), "peaks_96": [max(c) for c in np.array_split(np.array(peaks(x, 360 * 4)), 96)],   # bar = max of its pixel columns
     "meter_20ms_dbfs": m20,
     "record": {"buffer": REC_BUF, "buffer_span_s": [REC_BUF * blk / sr, (REC_BUF + 1) * blk / sr], "timer": mss((REC_BUF + 1) * blk / sr), "meter_dbfs": m20[REC_BUF]},
     "lead_in_note": "the take starts about 4 s before the clip was played into the emulator mic (lag 4.007 s in analysis.json)"}
s["peaks_96"] = [round(float(v), 5) for v in s["peaks_96"]]
(D / "take-v5-strum.json").write_text(json.dumps(s) + "\n")
print("strum", s["duration_s"], s["duration_mss"], "clips", ev, "record", s["record"], "peak", s["peak_dbfs"])

# ---- Easy Soup, clipped Record frame (the real app screenshot f0000_at9.30s.png: timer 0:13, latch "Clipped at 0:12")
x, sr, ch = read(CLIP); sc = side(CLIP); m20, blk = meter(x, sr); ev = clips(x, sr)
side_ev = [e["sample_index"] for e in sc["clip_events"]]
an = json.loads((CLIP.parent / "analysis.json").read_text()); fr = an["meter"]["frames"][0]; assert fr["file"] == "f0000_at9.30s.png"
k = fr["buffer_index"]                     # the buffer the analysis matched to that screenshot (lag + rel_play + fitted offset)
c = {"source_title": "Easy Soup", "author": "Evandro.Meneses", "url": "https://freesound.org/people/Evandro.Meneses/sounds/854187/", "licence": "CC BY 4.0",
     "take_wav": str(CLIP), "sample_rate": sr, "channels": ch, "frames": len(x), "duration_s": round(len(x) / sr, 3),
     "clip_events_wav": len(ev), "clip_events_sidecar": len(side_ev), "wav_matches_sidecar": ev == side_ev,
     "first_clip_sample": ev[0], "first_clip_s": round(ev[0] / sr, 6), "clip_stamp": mss(ev[0] / sr),
     "record": {"buffer": k, "buffer_span_s": [k * blk / sr, (k + 1) * blk / sr], "timer": mss((k + 1) * blk / sr), "meter_dbfs": m20[k],
                "screenshot": "clipped/screens/frames/f0000_at9.30s.png", "screenshot_meter_fill_db": fr["db"], "screenshot_timer": "0:13"}}
(D / "take-v5-clipped.json").write_text(json.dumps(c) + "\n")
print("clipped", {k2: v for k2, v in c.items() if k2 not in ()})
