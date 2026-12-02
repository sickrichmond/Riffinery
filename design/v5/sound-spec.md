# Sound frame spec (A5 Step 2)

Design only. Nothing here is app code. Source: `src/sound_v5.py` (screens and CSS), wired in by `src/build_mockups_v5.py`; checks in `src/render_mockups_v5.py`.
Brief: `tasks/TASK_A5.md` (d6786bc, including the 2026-12-01 19:20 amendment). Look is v5.1: Archivo and DSEG7, surface #DCE9FF, ink #0E1420, crimson #A3164D, housing #0C1220.

## Frames (`design/v5/`, copies in `/workspace/riffinery-shots/a5/step2/`)

| State | 1× | 200 % font |
|---|---|---|
| **Sound, Toned playing, tag lit** (main frame) | `mockups-v5-sound.png` | `mockups-v5-sound-fs200.png` (top), `-fs200-scrolled-chain.png` (middle), `-fs200-scrolled.png` (end) |
| **Sound, tag unlit: "Matching level…"** (after a tone change) | `mockups-v5-sound-matching.png` | `-matching-fs200.png`, `-matching-fs200-scrolled-chain.png`, `-matching-fs200-scrolled.png` |
| **Sound, Original playing, tag lit** | `mockups-v5-sound-original.png` | `-original-fs200.png` |
| **Export running** (54 %, from rendered samples, Cancel) | `mockups-v5-sound-export-run.png` | `-export-run-fs200.png` |
| **Export done** | `mockups-v5-sound-export-done.png` | `-export-done-fs200.png` |
| **Export cancelled** | `mockups-v5-sound-export-cancel.png` | `-export-cancel-fs200.png` |
| **Export failed: storage full** | `mockups-v5-sound-export-full.png` | `-export-full-fs200.png` |

At 1× every Sound frame fits without scrolling. At 200 % the Sound frame scrolls inside a fixed 776 dp screen; the title row (Take 3 and the AMP-SIM PREVIEW stamp) stays pinned, so the honesty stamp is always visible. The 200 % export frames fit without scrolling.
The Toned waveform is illustrative (same take, drawn dim after the playhead); the app draws the real rendered one. Position 0:21 of 0:42 is the A2b alomsound take.

## Layout, top to bottom (Sound)
1. **Title row** (pinned): "Take 3", stamp **AMP-SIM PREVIEW** (kept, as the brief says).
2. **Display window**: waveform (Original = teal outline, Toned = solid orange), position (DSEG7), "Playing: Toned" or "Playing: Original" with a matching colour dot, length. Position is the same in both: switching never restarts.
3. **Transport row**: Pause button (56 dp, ring) and the **Original / Toned switch**, a two-cell segmented control (each cell at least 52 dp high). Selected cell = filled housing colour + check + bold; unselected = outline only. State never relies on colour alone. At 200 % the switch moves under the Pause button, full width.
4. **Level tag** + **one plain sentence** (+ the 10 dB note when matched).
5. **Chain summary** (a single button, "Edit tone"): five stops in the real engine order with the current values, then a rule, then the Export block.
6. **Export WAV**: sentence about the file, then one full-width crimson block.

## Exact copy

### Level tag (tag rule, amendment 2026-12-01 19:20)
| State | Tag | Sentence under it | Note under that |
|---|---|---|---|
| **Matched** (a measured gain is applied) | lit: housing-coloured box, lit LED, **LEVEL-MATCHED** | "Original and Toned are set to the same loudness, so you hear the tone, not the volume." | "To match them, Toned is turned down about 10 dB, so this is quieter than the Tone screen." |
| **Matching** (a knob moved; no measured gain applied yet) | unlit: dashed outline, hollow LED, "Matching level…" | "You changed the tone, so the level is being measured again. Until that finishes, Toned may be louder or quieter than Original." | none (no number is claimed until one is measured) |

- The tag is lit **only** when a measured gain is applied. A predicted, curve or stand-in gain never lights it. No countdown, no spinner, no progress, no "about N seconds": the unlit tag is a state, not a timer.
- Lit and unlit differ by fill, border style (solid / dashed), LED (lit / hollow ring) and the words. Colour is not the only cue.
- Decision for the PM (not designed around): the brief says "measured gain". Until Step 2b is reviewed, **lit means the settled integrated measurement from Step 1 has been applied**. If the PM decides that the Step 2b running match (about 1 s, measured from the two signals) also counts as measured, only the trigger changes, not the frames.
- **When "Matching level…" shows:** (a) the user returns to Sound from Tone after changing any knob or switch, (b) the first time Sound opens for a take whose gain has not been measured yet, (c) any later change while the Sound screen is open. It goes back to lit when the measured gain is applied. Original/Toned stays usable the whole time; flipping it does not change the tag.
- The "about 10 dB" figure is the starter setting's measured gain, **−9.72 dB** (`tests/golden_a5/level_match.json`, rounded). The app prints "about N dB" with N = the measured gain rounded to a whole number, never a stored constant. Variants, **not drawn** (same copy rules):
  - Match gain between −0.5 and +0.5 dB: **omit the note line** (nothing is turned down).
  - Match gain above +0.5 dB (the A/B split turns the dry side down instead, e.g. the `tone` golden: Original −3.09 dB): "To match them, Original is turned down about 3 dB."; no "quieter than the Tone screen" clause, because Toned then plays at full level.
  - Other goldens turn Toned down by 10.6, 11.8 or 13.1 dB, so the app shows "about 11 dB", "about 12 dB", "about 13 dB".
- Why the note exists: Step 1 acceptance logged that matching sits A/B playback at the dry take's −13 LUFS, about 10–13 dB below the Tone screen. The user will hear a drop when they come from Tone; the note says why.

### Chain summary (one button, label "Edit tone")
- Caps header: "Your tone · Amp-style preset"; action text on the right: "Edit tone" with a chevron.
- Rows (name left, value right; same order as the real chain and the Tone frame):
  1. Input gain · **0 dB**
  2. Low cut · **Always on**
  3. EQ · **Bass 0 dB · Mid +1 dB · Treble −1 dB**
  4. Drive · **3**
  5. Output guard · **Always on**, caption under it: **stops the sound from clipping**
- No "Speaker", no cab, no presets list, no FX, no per-stop on/off here (those live on Tone). The values are the starter setting from the golden table (gain 0, EQ low 0, mid +1, high −1, drive 3). The Tone frame's guard caption was changed to the same words in this step ("stops the sound from clipping"; it said "export" before).
- The whole block is one target (at least 48 dp). It opens Tone. Flow (design assumption; no earlier doc fixes it): Review → Apply tone → Tone → close (×) → Sound; Sound → Edit tone → Tone → close (×) → Sound.

### Export (primary action)
- Button: **Export WAV** (crimson block, save icon). It is the only primary action on the screen.
- Sentence above it: "Saves a new file, **take-3_toned_amp-sim-preview.wav**, in **Music/Riffinery**. Your original recording is never changed. The WAV is at full level, not turned down like Toned here."
- **File name pattern:** `<take-name>_toned_amp-sim-preview.wav` (take name in lower case, spaces as hyphens). The `amp-sim-preview` part is the v1.x decision (mvp-ux-v1, S6: "the label travels with the audio"), kept so a file shared later still says what it is. If that name exists, the app adds a counter, `take-3_toned_amp-sim-preview (2).wav`, `(3)`… The original recording (`take_….wav`, the Original side) is never opened for writing, so nothing can overwrite it. The screen shows the final name, counter included.
- **Where the file goes:** `Music/Riffinery` in shared storage. This is a **design proposal for the Android Lead to confirm** (the plan does not name a folder). If the app can't write there, the copy and the failure frames change, not the layout.
- **Format** (STATUS 2026-11-19 16:40): the take's own sample rate, 24-bit PCM WAV, no resampling. For this take that is 48 kHz mono. Size = frames × 3 bytes + 44 = 2,024,640 × 3 + 44 = **6,073,964 bytes, "6.1 MB"** (decimal, as Android's storage screen counts).

### Export states (the Sound screen swaps its body for the export panel; the title row stays)
Tapping Export WAV **pauses playback** (design decision: the export is a heavy offline render, and the A4c0 numbers have live playback at p99 27–28 % of block time, measured with battery saver on), drops the controls below the title and shows:

| State | Headline (live region) | Body | Actions |
|---|---|---|---|
| **Running** | "Exporting…" | Display window: **0:22** (DSEG7) "of 0:42 rendered" and **54%**; a bar filled to 54 % (orange on dark track). Note: "Playback is paused while this runs. The bar shows audio rendered so far, not a time estimate." File block: label "File", **take-3_toned_amp-sim-preview.wav**, "Music/Riffinery". | **Cancel** (outlined, 56 dp high) |
| **Done** | "Exported" (with a check) | "Saved as **take-3_toned_amp-sim-preview.wav** in **Music/Riffinery**. Your original recording was not changed." Meta: "6.1 MB · 24-bit WAV · 48 kHz · mono · full level". | **Done** (crimson block) returns to Sound, playback paused at the same position |
| **Cancelled** | "Export cancelled" | "Nothing was saved. Your original recording and your tone are unchanged." (the partial file is deleted) | **Export again** (crimson block), **Back to Sound** |
| **Storage full** | "Not enough storage" on the yellow label plate, with a warning icon | "Exporting this take needs about 6.1 MB free. Free up some space and try again. Nothing was saved." (the partial file is deleted) | **Try again** (crimson block), **Back to Sound** |

- **Progress is real, nothing is predicted.** Fraction = frames rendered ÷ total frames (here 1,100,000 ÷ 2,024,640 = 54.3 %, shown as 54 %). "0:22 of 0:42" is the same count in seconds (rendered frames ÷ 48,000 ÷ the take length). The bar and numbers move only when the renderer reports samples. There is no remaining-time or "about N seconds" text anywhere: the only timing fact we have, "a 60 s take takes about 16 s on Riccardo's phone", is a measurement of one phone and isn't promised on screen.
- **Storage full** can be detected before rendering (size known up front, 0 % shown) or while writing; either way the copy is the same and any partial file is removed, so "Nothing was saved" is true.
- **Back** during export = Cancel (shows the Cancelled state). Leaving the app while exporting is **not designed here**; the Android Lead's Step 4 proposal should say whether it cancels or continues in a foreground service.
- Not designed (out of scope): other failures (permission, write error), sharing to other apps, saving the recipe, presets, loop region.

## TalkBack and semantics
(Written as Compose semantics. Lines in quotes are what TalkBack should say.)

| Element | Label / role | State and description |
|---|---|---|
| Title "Take 3" | heading | |
| Stamp | "Amp-sim preview" | read after the title |
| Display window | merged: "Playing Toned, 0:21 of 0:42" | polite live region **only** for the "Playing: …" part, so a switch is announced once ("Playing Original") and the ticking time is not |
| Pause / Play | "Pause" (playing) / "Play" (paused), Button | |
| Original / Toned | radio group "Compare Original or Toned"; two RadioButtons "Original", "Toned" | selected state spoken by TalkBack ("selected, radio button 2 of 2"); `onClickLabel` = "Play Original from the same position" |
| Level tag | live region (polite): "Level-matched" or "Matching level" | announced on each change only; no repeated or timed announcement |
| Level sentence and note | plain text, read in order after the tag | |
| Edit tone (chain block) | "Edit tone", Button | description: "Input gain 0 dB, Low cut always on, EQ bass 0 dB, mid plus 1 dB, treble minus 1 dB, Drive 3, Output guard always on, stops the sound from clipping. Opens the Tone screen." The five stop squares are decorative (no semantics) |
| Export WAV | "Export WAV", Button | description: "Saves a new file named take 3, toned, amp sim preview, dot W A V, in Music slash Riffinery. Your original recording is never changed. The file is at full level." |
| Export panel | region "Export WAV" | on entry focus goes to the headline |
| Progress | ProgressBar, `ProgressBarRangeInfo(54f, 0f..100f)` | stateDescription "Exporting, 54 percent, 0:22 of 0:42 rendered". Announce (polite) only at 25, 50 and 75 % ("Exporting, 50 percent"), not on every update |
| Cancel | "Cancel export", Button | |
| Done headline | "Exported" (live region) | "Exported. Saved as take 3, toned, amp sim preview, dot W A V, in Music slash Riffinery." |
| Done / Export again / Try again / Back to Sound | Buttons, labels as shown | after Done or Back to Sound, focus returns to "Export WAV" |
| Cancelled | "Export cancelled. Nothing was saved." | |
| Storage full | Alert (assertive): "Not enough storage. Exporting this take needs about 6.1 megabytes free. Nothing was saved." | |

All targets are at least 48 × 48 dp (the render check's `small` list is empty for every Sound frame). The unlit DSEG7 ghost segments stay hidden from TalkBack as before.

## Contrast (rendered, `v5/render-checks-v5.json`, `contrast-v5-rendered.md`)
Text on the seven Sound frames at 1× and 200 % (260 text nodes). 0 fail (AA 4.5:1; large text 3:1):

| Pair | Ratio | Where |
|---|---|---|
| #0E1420 on #DCE9FF | **15.04:1** | title, switch labels (unselected), chain names, buttons |
| #3B4351 on #DCE9FF | **8.13:1** | "Matching level…" text, notes, chain values, file sentence |
| #EEF4FF on #0C1220 | **16.94:1** | "LEVEL-MATCHED", selected switch cell, display, check |
| #AAB0BC on #0C1220 | **8.59:1** | "of 0:42 rendered", total length |
| #FFFFFF on #A3164D | **7.56:1** | Export WAV, Done, Export again, Try again |
| #0E1420 on #FFE9A8 | **15.33:1** | storage-full plate |

Non-text (UI parts, need 3:1): dashed border and hollow LED of the unlit tag #4C5463 on #DCE9FF **6.22:1**; switch outline, chain stops, Cancel border #0E1420 on #DCE9FF **15.04:1**; lit LED #FF5A6A on #0C1220 **6.16:1**; progress fill #FF8A5C on its track #292F3D **5.77:1**. (The track on the housing is not a required contrast: the fill against the track is what carries the value, and the number beside it says the same.) The lowest text on any frame stays "Clipped at" on Record, 5.88:1.

## Render checks (all frames, 1× and 200 %)
`/home/box/pwv/bin/python src/render_mockups_v5.py` after `python3 src/build_mockups_v5.py`. Result: overflowX, overlap, clipped and small are empty on every frame and every scrolled capture; no text contains "Speaker" on any frame (the check fails the run if it does); only Archivo and DSEG7 are loaded and used; 422 text nodes, 0 below their threshold. 200 % uses Android 14's non-linear font table, which was checked against AOSP and **not on an emulator** (no adb on the design box), as in the earlier steps.

## Open points for the PM and Android Lead (not decided here)
1. Whether the Step 2b running match may light the tag (see above).
2. `Music/Riffinery` as the export folder, and the counter rule for repeated exports.
3. Whether leaving the app cancels an export or keeps running (affects "Back = Cancel" and the Cancelled copy).
4. Pausing playback while exporting is a design decision made for CPU headroom; the Android Lead may overrule it if the measured cost allows playback.
5. The v1.x export sheet (mvp-ux-v1 S6) had two files (toned and dry), Share and Save to device. This brief asks for one Export WAV action and puts sharing out of scope, so only the toned file is exported here. The dry file is the original recording, which is never touched. Share/Save is not drawn.
6. A take with no measurable loudness (the Step 1 `silent` status) has no frame; the tag cannot light and the note would be absent. Not designed.
