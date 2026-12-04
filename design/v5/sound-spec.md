# Sound frame spec (A5 Step 2)

Design only. Nothing here is app code. Source: `src/sound_v5.py` (screens and CSS), wired in by `src/build_mockups_v5.py`; checks in `src/render_mockups_v5.py`.
Brief: `tasks/TASK_A5.md` (0d2e332 review and two fixes; cf58211 file-name and guard-check note). Look is v5.1: Archivo and DSEG7, surface #DCE9FF, ink #0E1420, crimson #A3164D, housing #0C1220.

## Frames (`design/v5/`, copies in `/workspace/riffinery-shots/a5/step2/`)

| State | 1× | 200 % font |
|---|---|---|
| **Sound, Toned playing, tag lit** (starter; Toned turned down about 2 dB) | `mockups-v5-sound.png` | `mockups-v5-sound-fs200.png` (top), `-fs200-scrolled-chain.png` (middle), `-fs200-scrolled.png` (end) |
| **Sound, tag unlit: "Matching level…"** (after a tone change) | `mockups-v5-sound-matching.png` | `-matching-fs200.png`, `-matching-fs200-scrolled-chain.png`, `-matching-fs200-scrolled.png` |
| **Sound, Original playing, tag lit** (starter) | `mockups-v5-sound-original.png` | `-original-fs200.png`, `-original-fs200-scrolled-chain.png`, `-original-fs200-scrolled.png` |
| **Sound, Original turned down about 3 dB** (`tone` golden, tag lit, Toned playing) | `mockups-v5-sound-original-down.png` | `-original-down-fs200.png`, `-original-down-fs200-scrolled-chain.png`, `-original-down-fs200-scrolled.png` |
| **Sound, silent take** (tag unlit: "Level can't be measured") | `mockups-v5-sound-silent.png` | `-silent-fs200.png`, `-silent-fs200-scrolled-chain.png`, `-silent-fs200-scrolled.png` |
| **Export running** (54 %, from rendered samples, Cancel) | `mockups-v5-sound-export-run.png` | `-export-run-fs200.png` |
| **Export done** | `mockups-v5-sound-export-done.png` | `-export-done-fs200.png` |
| **Export cancelled** | `mockups-v5-sound-export-cancel.png` | `-export-cancel-fs200.png` |
| **Export failed: storage full** | `mockups-v5-sound-export-full.png` | `-export-full-fs200.png` |

The no-gain note variant (bypass golden, 0 dB) is specified below and is not drawn as its own frame: the matched layout with the note line omitted is the only change.
At 1× every Sound frame fits without scrolling. At 200 % the Sound frame scrolls inside a fixed 776 dp screen; the title row (Take 3 and the AMP-SIM PREVIEW stamp) stays pinned, so the honesty stamp is always visible. The 200 % export frames fit without scrolling.
The Toned waveform is illustrative (same take, drawn dim after the playhead); the app draws the real rendered one. Position 0:21 of 0:42 is the A2b alomsound take, except on the silent frame, whose waveform is a quiet line (illustrative, not the alomsound strum).

## Layout, top to bottom (Sound)
1. **Title row** (pinned): "Take 3", stamp **AMP-SIM PREVIEW** (kept, as the brief says).
2. **Display window**: waveform (Original = teal outline, Toned = solid orange), position (DSEG7), "Playing: Toned" or "Playing: Original" with a matching colour dot, length. Position is the same in both: switching never restarts.
3. **Transport row**: Pause button (56 dp, ring) and the **Original / Toned switch**, a two-cell segmented control (each cell at least 52 dp high). Selected cell = filled housing colour + check + bold; unselected = outline only. State never relies on colour alone. At 200 % the switch moves under the Pause button, full width.
4. **Level tag** + **one plain sentence** (+ the level note when a non-zero measured gain is applied).
5. **Chain summary** (a single button, "Edit tone"): five stops in the real engine order with the current values, then a rule, then the Export block.
6. **Export WAV**: sentence about the file, then one full-width crimson block.

## Exact copy

### Level tag (tag rule, amendment 2026-12-01 19:20; trigger confirmed 2026-12-02)
| State | Tag | Sentence under it | Note under that |
|---|---|---|---|
| **Matched** (a settled measured gain is applied) | lit: housing-coloured box, lit LED, **LEVEL-MATCHED** | "Original and Toned are set to the same loudness, so you hear the tone, not the volume." | the level-note template, or omitted (see below) |
| **Matching** (a knob moved; no measured gain applied yet) | unlit: dashed outline, hollow LED, "Matching level…" | "You changed the tone, so the level is being measured again. Until that finishes, Toned may be louder or quieter than Original." | none (no number is claimed until one is measured) |
| **Silent** (Step 1 status `silent`) | unlit: dashed outline, hollow LED, "Level can't be measured" | "This take is too quiet to compare fairly." | none |

- The tag is lit **only** when a settled measured gain is applied (PM, 2026-12-02: the trigger is the settled Step 1 integrated measurement; Step 2b may move only the trigger, not the frames). A predicted, curve, running-match or stand-in gain never lights it. No countdown, no spinner, no progress, no "about N seconds": the unlit tag is a state, not a timer.
- Lit and unlit differ by fill, border style (solid / dashed), LED (lit / hollow ring) and the words. Colour is not the only cue.
- **When "Matching level…" shows:** (a) the user returns to Sound from Tone after changing any knob or switch, (b) the first time Sound opens for a take whose gain has not been measured yet, (c) any later change while the Sound screen is open. It goes back to lit when the measured gain is applied. Original/Toned stays usable the whole time; flipping it does not change the tag.
- **When "Level can't be measured" shows:** the take has Step 1 status `silent` (too quiet for a fair loudness figure). A/B still works; the switch is not disabled. Export still works. The tag never lights on that take.

### Level note (template, fix 1)
The note is driven by the real A/B split gains from the match (`ab_dry_gain_db` and `ab_toned_gain_db` in `tests/golden_a5/level_match.json`). The split never boosts: one side is 0 dB and the other is negative, or both are 0.

**Rounding and threshold**
- Let *g* be the applied gain on a side, in dB (negative or zero).
- *n* is the absolute value of *g* rounded to the nearest integer. A half (x.5) rounds **away from zero** (0.5 → 1, −0.5 → 1).
- If *n* is 0 on both sides (|g| < 0.5 dB): **omit the note**.
- If *n* ≥ 1 on the Toned side: **"To match them, Toned is turned down about {n} dB, so this is quieter than the Tone screen."**
- If *n* ≥ 1 on the Original side: **"To match them, Original is turned down about {n} dB."** (no "quieter than the Tone screen" clause, because Toned then plays at full level.)
- The app prints *n* from the live measurement, never a stored constant. "About" is there because *n* is rounded.

**The three variants, with the goldens**

These rows are examples, not stored copy: the app computes *n* at runtime from the template above (and the live golden), so the number follows the measurement.

| Variant | When | Copy | Drawn? |
|---|---|---|---|
| Toned turned down | starter: Toned −2.496649 dB → *n* = 2 | "To match them, Toned is turned down about 2 dB, so this is quieter than the Tone screen." | yes, main Sound frame |
| Original turned down | `tone` golden: Original −3.094516 dB → *n* = 3 | "To match them, Original is turned down about 3 dB." | yes, `sound-original-down` |
| No note | bypass: 0 dB on both → *n* = 0 | (line omitted) | specified, not drawn as its own frame |

Other goldens, same Toned-down template: drive_moderate −4.917315 → about 5 dB; drive_max −11.26478 → about 11 dB; extremes −12.990828 → about 13 dB; hot_clean −9.884633 → about 10 dB.

The note exists because matching often sits A/B playback quieter than the Tone screen. The user will hear a drop when they come from Tone; the note says why, and uses the real number.

### Chain summary (one button, label "Edit tone")
- Caps header: "Your tone · Amp-style preset"; action text on the right: "Edit tone" with a chevron.
- Rows (name left, value right; same order as the real chain and the Tone frame). Starter (main frames):
  1. Input gain · **0 dB**
  2. Low cut · **Off**
  3. EQ · **Bass 0 dB · Mid 0 dB · Treble 0 dB**
  4. Drive · **3**
  5. Output guard · **Always on**, caption under it: **stops the sound from clipping**
- Low cut starts off (0 Hz) and has no switch in Step 3; a toggle comes later only if takes need it.
- On the Original-turned-down frame the values are the `tone` golden: Input gain **−3 dB**, Low cut Off, EQ **Bass +4 dB · Mid −3 dB · Treble +5 dB**, Drive **0**, Output guard Always on with the same caption.
- No "Speaker", no cab, no presets list, no FX, no per-stop on/off here (those live on Tone). The Tone frame's guard caption is the same words ("stops the sound from clipping").
- The whole block is one target (at least 48 dp). It opens Tone. Flow: Review → Apply tone → Tone → close (×) → Sound; Sound → Edit tone → Tone → close (×) → Sound.

### Export (primary action)
- Button: **Export WAV** (crimson block, save icon). It is the only primary action on the screen.
- Sentence above it, starter (Toned is turned down): "Saves a new file, **take-3_amp-sim-preview_d3_0941.wav**, in **Music/Riffinery**. Your original recording is never changed. The WAV is at full level, not turned down like Toned here."
- On the Original-turned-down frame (Toned already at full level) and on the silent frame (no match applied), the last sentence is only "The WAV is at full level."
- **File name pattern** (PM, 2026-12-02 01:45): `take-<n>_amp-sim-preview_d<drive>_<HHMM>.wav`. `<n>` is the take number; `<drive>` is the Drive value with a trailing .0 dropped (`d3`, `d0`, `d4.5`); `<HHMM>` is the time of the export, 24-hour, zero-padded. The frames use **0941** because the status bar shows 9:41. The `amp-sim-preview` part stays: it is honest, and the label travels with the audio. Drive on the starter frames is 3, so **take-3_amp-sim-preview_d3_0941.wav**; on the `tone` golden frame it is 0, so **take-3_amp-sim-preview_d0_0941.wav**.
- If that exact name already exists, **MediaStore adds its own suffix**. The done frame shows the name that was actually written. This design does not invent or promise a "(2)". The drawn done frame shows the unclashed name, because this is the first export in the story.
- The original recording is never opened for writing, so nothing can overwrite it.
- **Where the file goes:** `Music/Riffinery` in shared storage (PM confirmed). Step 4 still has to decide how to handle API 26–28: a public folder would need a storage permission, and the rule is no new permissions.
- **Format** (STATUS 2026-11-19 16:40): the take's own sample rate, 24-bit PCM WAV, no resampling. For this take that is 48 kHz mono. Size = frames × 3 bytes + 44 = 2,024,640 × 3 + 44 = **6,073,964 bytes, "6.1 MB"** (decimal, as Android's storage screen counts).
- The "full level" sentence is unchanged for now. The brief asks the Audio ML Engineer to measure the guard's gain reduction before any extra copy about the file sounding more compressed than the matched A/B; this step does not add that copy.

### Export states (the Sound screen swaps its body for the export panel; the title row stays)
Tapping Export WAV **pauses playback** (PM confirmed), drops the controls below the title and shows:

| State | Headline (live region) | Body | Actions |
|---|---|---|---|
| **Running** | "Exporting…" | Display window: **0:22** (DSEG7) "of 0:42 rendered" and **54%**; a bar filled to 54 % (orange on dark track). Note: "Playback is paused while this runs. The bar shows audio rendered so far, not a time estimate." File block: label "File", **take-3_amp-sim-preview_d3_0941.wav**, "Music/Riffinery". | **Cancel** (outlined, 56 dp high) |
| **Done** | "Exported" (with a check) | "Saved as **take-3_amp-sim-preview_d3_0941.wav** in **Music/Riffinery**. Your original recording was not changed." Meta: "6.1 MB · 24-bit WAV · 48 kHz · mono · full level". | **Done** (crimson block) returns to Sound, playback paused at the same position |
| **Cancelled** | "Export cancelled" | "Nothing was saved. Your original recording and your tone are unchanged." | **Export again** (crimson block), **Back to Sound** |
| **Storage full** | "Not enough storage" on the yellow label plate, with a warning icon | "Exporting this take needs about 6.1 MB free. Free up some space and try again. Nothing was saved." | **Try again** (crimson block), **Back to Sound** |

- **Progress is real, nothing is predicted.** Fraction = frames rendered ÷ total frames (here 1,100,000 ÷ 2,024,640 = 54.3 %, shown as 54 %). "0:22 of 0:42" is the same count in seconds (rendered frames ÷ 48,000 vs the take length). The bar and numbers move only when the renderer reports samples. There is no remaining-time or "about N seconds" text anywhere: the only timing fact we have, "a 60 s take takes about 16 s on Riccardo's phone", is a measurement of one phone and isn't promised on screen.
- **Cancelled and storage-full can honestly say "Nothing was saved"** because the file is written as pending and is discarded (Android Lead). Storage full can be detected before rendering (size known up front, 0 % shown) or while writing; either way the pending file is discarded.
- **Back** during export = Cancel, and lands on the Cancelled frame (PM confirmed). Leaving the app while exporting is still for the Android Lead's Step 4 proposal (cancel vs a foreground service).
- Not designed (out of scope): other failures (permission, write error), sharing to other apps, saving the recipe, presets, loop region, a dry WAV.

## TalkBack and semantics
(Written as Compose semantics. Lines in quotes are what TalkBack should say.)

| Element | Label / role | State and description |
|---|---|---|
| Title "Take 3" | heading | |
| Stamp | "Amp-sim preview" | read after the title |
| Display window | merged: "Playing Toned, 0:21 of 0:42" | polite live region **only** for the "Playing: …" part, so a switch is announced once ("Playing Original") and the ticking time is not |
| Pause / Play | "Pause" (playing) / "Play" (paused), Button | |
| Original / Toned | radio group "Compare Original or Toned"; two RadioButtons "Original", "Toned" | selected state spoken by TalkBack ("selected, radio button 2 of 2"); `onClickLabel` = "Play Original from the same position". Still enabled in the silent state. |
| Level tag | live region (polite): "Level-matched", "Matching level", or "Level can't be measured" | announced on each change only; no repeated or timed announcement |
| Level sentence and note | plain text, read in order after the tag | silent state: "This take is too quiet to compare fairly." |
| Edit tone (chain block) | "Edit tone", Button | description (starter): "Input gain 0 dB, Low cut off, flat EQ, Drive 3, Output guard always on, stops the sound from clipping. Opens the Tone screen." The five stop squares are decorative (no semantics). On the `tone` golden frame the values in the description follow that setting (input gain minus 3 dB, and so on) and Low cut is still off. |
| Export WAV | "Export WAV", Button | description (starter): "Saves a new file named take 3, amp sim preview, d 3, 09 41, dot W A V, in Music slash Riffinery. Your original recording is never changed. The file is at full level." |
| Export panel | region "Export WAV" | on entry focus goes to the headline |
| Progress | ProgressBar, `ProgressBarRangeInfo(54f, 0f..100f)` | stateDescription "Exporting, 54 percent, 0:22 of 0:42 rendered". Announce (polite) only at 25, 50 and 75 % ("Exporting, 50 percent"), not on every update |
| Cancel | "Cancel export", Button | |
| Done headline | "Exported" (live region) | "Exported. Saved as take 3, amp sim preview, d 3, 09 41, dot W A V, in Music slash Riffinery." If MediaStore added a suffix, that real name is what is spoken. |
| Done / Export again / Try again / Back to Sound | Buttons, labels as shown | after Done or Back to Sound, focus returns to "Export WAV" |
| Cancelled | "Export cancelled. Nothing was saved." | |
| Storage full | Alert (assertive): "Not enough storage. Exporting this take needs about 6.1 megabytes free. Nothing was saved." | |

All targets are at least 48 × 48 dp (the render check's `small` list is empty for every Sound frame). The unlit DSEG7 ghost segments stay hidden from TalkBack as before.

## A5 Step 3 copy

Final strings Android can paste. Flat starter EQ, low cut off, Drive 3; pickup and cab are not shipped.

- **Drive default:** 3
- **Input gain caption (Tone):** your take is levelled first, then this adds or cuts
- **Chain summary rows (starter):** Input gain 0 dB; Low cut Off; EQ Bass 0 dB · Mid 0 dB · Treble 0 dB; Drive 3; Output guard Always on, caption "stops the sound from clipping"
- **Edit tone TalkBack description (starter):** Input gain 0 dB, Low cut off, flat EQ, Drive 3, Output guard always on, stops the sound from clipping. Opens the Tone screen.
- **Tone chain line:** Input gain → Low cut → EQ → Drive → Output guard
- **Tone chain aria label:** Input gain, then Low cut, then EQ, then Drive, then Output guard
- **Tone Low cut:** value Off, caption "trims phone-mic rumble", no switch, no lock, no Always on, no lit LED
- **Output guard:** remains Always on, caption "stops the sound from clipping"

## Contrast (rendered, `v5/render-checks-v5.json`, `contrast-v5-rendered.md`)
Text on the Sound frames at 1× and 200 %, 0 fail (AA 4.5:1; large text 3:1):

| Pair | Ratio | Where |
|---|---|---|
| #0E1420 on #DCE9FF | **15.04:1** | title, switch labels (unselected), chain names, buttons |
| #3B4351 on #DCE9FF | **8.13:1** | "Matching level…", "Level can't be measured", notes, chain values, file sentence |
| #EEF4FF on #0C1220 | **16.94:1** | "LEVEL-MATCHED", selected switch cell, display, check |
| #AAB0BC on #0C1220 | **8.59:1** | "of 0:42 rendered", total length |
| #FFFFFF on #A3164D | **7.56:1** | Export WAV, Done, Export again, Try again |
| #0E1420 on #FFE9A8 | **15.33:1** | storage-full plate |

Non-text (UI parts, need 3:1): dashed border and hollow LED of the unlit tag #4C5463 on #DCE9FF **6.22:1**; switch outline, chain stops, Cancel border #0E1420 on #DCE9FF **15.04:1**; lit LED #FF5A6A on #0C1220 **6.16:1**; progress fill #FF8A5C on its track #292F3D **5.77:1**. The lowest text on any frame stays "Clipped at" on Record, 5.88:1.

## Render checks (all frames, 1× and 200 %)
`/home/box/pwv/bin/python src/render_mockups_v5.py` after `python3 src/build_mockups_v5.py`. Result: overflowX, overlap, clipped and small are empty on every frame and every scrolled capture; no text contains "Speaker" or "Pickup" on any frame (the check fails the run if it does); only Archivo and DSEG7 are loaded and used; 540 text nodes, 0 below their threshold (A5 Step 3 render). 200 % uses Android 14's non-linear font table, which was checked against AOSP and **not on an emulator** (no adb on the design box), as in the earlier steps.

## PM decisions (2026-12-02 01:40 and 01:45), how they were applied
1. **Tag trigger** is the settled Step 1 measurement. Step 2b may move only the trigger. The frames and the tag rule are unchanged; the spec says so.
2. **Folder** is `Music/Riffinery`. A clash gets whatever suffix MediaStore actually writes, and the done frame shows that real name. No "(2)" is promised. API 26–28 public-folder permission is left to Step 4 (no new permissions).
3. **`amp-sim-preview` stays** in the file name; it is honest. Combined with the 01:45 pattern: `take-<n>_amp-sim-preview_d<drive>_<HHMM>.wav`. Updated on every Sound and export frame, in the copy and in TalkBack.
4. **Playback pauses during export.** Back cancels it and lands on the Cancelled frame. Already designed that way; the spec now records it as a confirmed decision.
5. **No dry WAV and no Share** for now. Unchanged; still not drawn.
6. **Silent take** is fix 2, drawn and specified.
7. **Pending writes:** cancelled and storage-full copy still says "Nothing was saved", which is honest because the file is written as pending and discarded.
8. **Guard reduction at full level:** no new copy in this step. The existing "full level" sentence stays until the Audio ML measurement is in.
9. Leaving the app during an export is still a Step 4 question.
