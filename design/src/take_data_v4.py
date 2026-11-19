"""Peaks + clip events from a real A2 take file, for the v4 mockups.
Source: /workspace/riffinery-shots/a2/take2/take_20261119_173510.wav (Android emulator, A2 build; synthetic/host signal,
NOT a real guitar recording). Clip rule = TASK_A2: >= 3 consecutive samples with |x| >= 0.99.
Run: python3 take_data_v4.py -> ../take-v4.json"""
import json, pathlib, struct, numpy as np
SRC = pathlib.Path("/workspace/riffinery-shots/a2/take2/take_20261119_173510.wav")
D = pathlib.Path(__file__).resolve().parent.parent
b = SRC.read_bytes(); i = 12; sr = ch = None
while i < len(b):
    cid = b[i:i+4]; sz = struct.unpack("<I", b[i+4:i+8])[0]
    if cid == b"fmt ": fmt, ch, sr = struct.unpack("<HHI", b[i+8:i+16])
    if cid == b"data": x = np.frombuffer(b[i+8:i+8+sz], dtype="<f4").reshape(-1, ch)[:, 0]; break
    i += 8 + sz + (sz & 1)
hot = np.abs(x) >= 0.99; clips = []; run = 0
for n, h in enumerate(hot):
    run = run + 1 if h else 0
    if run == 3: clips.append((n - 2) / sr)
def peaks(n): return [round(float(s.max()), 4) for s in np.array_split(np.abs(x), n)]
def rms(n): return [round(float(np.sqrt((s.astype(np.float64) ** 2).mean())), 4) for s in np.array_split(x, n)]
hot_t = [round(float(t), 3) for t in np.where(hot)[0] / sr]
# group isolated >=0.99 samples into regions 0.5 s apart (for the illustrative "too loud" markers; NOT clip events under the A2 rule)
regions = []
for t in hot_t:
    if not regions or t - regions[-1][1] > 0.5: regions.append([t, t])
    else: regions[-1][1] = t
out = {"hot_samples": len(hot_t), "hot_regions_s": regions, "source": str(SRC), "note": "emulator take, synthetic signal; peaks are real values from this file, not a guitar",
       "sample_rate": sr, "duration_s": round(len(x) / sr, 3), "clips_s": [round(c, 3) for c in clips],
       "peaks_48": peaks(48), "peaks_96": peaks(96), "peaks_160": peaks(160), "rms_48": rms(48)}
(D / "take-v4.json").write_text(json.dumps(out) + "\n")
print(out["duration_s"], out["clips_s"][:10], len(out["clips_s"]))
