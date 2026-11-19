# Riffinery — Incremental Implementation Plan

**Status:** Planning document for Codex / coding agents  
**Product:** Mobile-first AI-assisted guitar demo pre-production  
**Default implementation approach:** Python audio/ML prototype first, iOS later  
**Last updated:** 2026-10-19

> **Product promise:** *Record the idea. Hear the record.*  
> The musician writes and performs the part. Riffinery helps them experiment with how that **same performance** could sound after instrument conversion, amplification, and production.

---

## 0. Instructions for the coding agent — READ FIRST

You are implementing **one small phase at a time**, not the whole product.

1. **Only implement the phase explicitly requested by the user.** If no phase is specified, implement **Phase 0, Task 0.1 only**, then stop.
2. Before editing files, inspect the repository and report the minimal changes necessary for the current task.
3. Do not implement features from future phases, even if doing so seems convenient.
4. Prefer small, testable modules and straightforward code over premature abstractions.
5. For each task: make the change, run relevant checks, report what passed or failed, and provide exact commands to reproduce it.
6. Do not claim a model works unless real audio examples and evaluation support that claim.
7. Do not download copyrighted recordings, datasets, model weights, impulse responses (IRs), or sample libraries without checking usage and redistribution rights. Store third-party license information.
8. Preserve the original audio. All transformations must produce new files or non-destructive project state.
9. When a task needs training data, hardware, commercial SDKs, credentials, an Apple developer environment, or expensive compute that are not available, implement the smallest independently testable portion and explicitly report the blocker. **Do not fake training results or substitute dummy outputs for production behavior.**
10. Update the checkbox for the completed task and the short `Current status` section below. Stop after that task unless explicitly instructed to continue.

### Current status

- **Active task:** None. Task 0.1 implemented, awaiting PM review and Riccardo's approval.
- **Completed tasks:** Phase 0 / Task 0.1 (Python skeleton, 2026-11-19, pending review).
- **Next user approval needed after:** Task 0.1 (now).
- **Do not start:** Audio effects, dataset generation, ML training, or the iOS application.

### What to say at the end of every Codex run

```text
Implemented: <phase / task>
Files changed: <list>
Validation: <commands, pass/fail>
Known limitations: <honest summary>
Next suggested task: <exact phase/task>
STOP: Waiting for the user to request the next task.
```

---

## 1. Product scope and non-goals

### MVP user journey

1. Import a recording of **one acoustic guitar**, initially as a WAV file.
2. Listen to the untouched recording.
3. Choose an electric-guitar-style transformation.
4. Adjust a small, visible chain of amp/cabinet/effects parameters.
5. A/B the original and processed versions.
6. Export the processed WAV and an understandable **production recipe**.

### What makes it different

The core research problem is **performance-preserving acoustic-to-electric timbre conversion**, especially when the acoustic source is recorded with an ordinary phone microphone. Unlike a generic amp simulator, the input is **not already a clean electric guitar DI** (direct instrument recording).

### Explicit non-goals for v0

- No live low-latency playing through the phone.
- No fully featured DAW, multitrack editor, social network, or account system.
- No singing voice model, drums/bass generation, automatic song composition, or text-to-song generation.
- No promise to reproduce the *exact* guitar sound of named artists or records.
- No production inference backend until the acoustic-to-electric model has passed listening and performance-preservation checks.
- No Android release until a functioning iOS proof of concept exists.

### Key distinction

**Phase 1 DSP presets are a product/engineering baseline, not acoustic-to-electric conversion.** EQ, distortion, and cabinet convolution applied to a microphone recording cannot magically remove all acoustic body resonance or recreate the pickup/string interaction of an electric guitar. Do not mislabel a distorted acoustic recording as successful model-based conversion.

---

## 2. Technical architecture (target, not initial deliverable)

```text
[Phone mic recording / imported file]
                 |
      [Non-destructive input]
                 |
       [Audio preparation]
      channel handling, resampling
                 |
  [Acoustic -> electric conversion]
       small neural model (future)
                 |
       [Electric-like dry signal]
                 |
  [Editable deterministic DSP chain]
  amp/drive -> cabinet IR -> EQ -> FX
                 |
       [Rendered audio + recipe]
                 |
             [A/B + export]
```

**Principle:** Only use ML where it adds a capability that normal DSP cannot reasonably provide. Use conventional DSP for delay, EQ, chorus, compression, cabinet IR convolution, and most initial reverbs.

### Architectural choices

| Layer | Initial choice | Reason |
|---|---|---|
| Research / CLI | Python 3.11+ | Quick audio experiments, accessible to Codex |
| Arrays and DSP | NumPy, SciPy, SoundFile | Simple, testable offline signal processing |
| ML | PyTorch | Training and experimental model development |
| Configuration | Small versioned JSON or YAML files | Reproducible experiments and presets |
| Unit tests | pytest | Deterministic, fast checks |
| Audio data | WAV, mono float32 processing | Clear and lossless initial contract |
| iOS (later) | SwiftUI + AVAudioEngine | Native audio capture/playback and UI |
| Mobile ML (later) | Test ExecuTorch/Core ML | Choose only after export and device benchmark |
| Android (later) | Kotlin + supported runtime | Avoid platform fragmentation during MVP |

**Do not install everything immediately.** Each dependency becomes necessary only in its phase.

### Audio contract v0

- **Accepted input initially:** PCM WAV (mono or stereo). Add m4a/AAC import only at the mobile stage.
- **Input recordings:** typically 44.1 or 48 kHz, not assumed guaranteed.
- **Research-model sample rate (provisional):** 32 kHz, mono, float32, with sample-rate conversions at well-defined boundaries. Revisit if high-frequency detail suffers.
- **Final export:** WAV with clearly defined sample rate/bit depth; initially export at the processing rate unless a specific consumer rate is configured.
- **Keep source audio immutable** and store resampling/mono-conversion metadata.
- **Never silently normalize or compress dynamics.** Warn about already-clipped input; make optional gain normalization explicit.
- **Safety checks:** no NaN/Inf, missing files, accidental overwrite, unexpected sample-rate changes, or peak overflow in export.

---

## 3. Roadmap at a glance

**Only the current task is actionable without further instruction.** The later phases are planning milestones, not an implementation order to execute in one run.

| Phase | Goal | Proof of completion |
|---|---|---|
| **0** | Minimal Python repo + audio I/O | CLI can inspect and prepare WAV files safely |
| **1** | Traditional DSP demo baseline | Original + several distinct, exportable guitar-processing presets |
| **2** | Dataset feasibility | Licensed, paired/structured training samples and fixed evaluation split |
| **3** | First tiny ML experiment | Baseline model can train, infer, and produce inspectable audio samples |
| **4** | Evaluate acoustic-to-electric quality | Blind listening and performance-preservation results support proceeding |
| **5** | Mobile feasibility spike | A small representative model runs on one actual iPhone |
| **6** | Compress/optimize the chosen model | Acceptable latency, memory, file size, and quality on target iPhone |
| **7** | Native iOS shell | Record/import, playback, A/B, and export with placeholder processing |
| **8** | Integrate the audio pipeline on iOS | Fully offline phone workflow using the validated components |
| **9** | Production recipes and smarter presets | Exported audio and reproducible, editable DSP recipes |
| **10+** | Reference matching, voice, multitrack, Android | Only after user validation of the core feature |

---

## Phase 0 — Repository and reliable audio foundation

**Goal:** Minimal offline Python foundation. **No model training. No Swift.**

### Task 0.1 — Create the skeleton **(FIRST CODEX TASK)**

- [x] Create a Python project with `pyproject.toml` and a clear package under `src/riffinery/`.
- [x] Add `README.md` describing the project's narrow MVP and local installation/testing instructions.
- [x] Add a `tests/` directory, one trivial import/smoke test, and `.gitignore` for `.venv`, output audio, checkpoints, and datasets.
- [x] Provide a module entrypoint so `python -m riffinery --help` works after installation.
- [x] Keep the dependency list tiny: do not install PyTorch or any iOS dependencies in this task.

**Acceptance:** Fresh install succeeds; `python -m riffinery --help` exits successfully; `pytest` passes. **STOP.**

### Task 0.2 — WAV inspection

- [ ] Implement `python -m riffinery inspect path/to/input.wav`.
- [ ] Report number of channels, sample rate, duration, peak level, RMS, and whether clipping is suspected.
- [ ] Handle unsupported/corrupt/missing files with understandable errors.
- [ ] Create deterministic synthetic WAV fixtures in tests.

**Acceptance:** Inspection values agree with independently generated test waveforms. **STOP.**

### Task 0.3 — Safe preprocessing

- [ ] Implement `python -m riffinery prepare input.wav --output prepared.wav`.
- [ ] Convert stereo to mono by an explicit, documented rule; resample to 32 kHz with a high-quality resampler.
- [ ] Keep a machine-readable record of input/output format and operations.
- [ ] Never overwrite the original; refuse an existing destination unless `--force` is supplied.
- [ ] Test silence, loud input, stereo, short files, and sample-rate conversions.

**Acceptance:** Output duration is preserved within expected resampling tolerance; silence remains silent; resulting arrays are finite; input is unchanged. **STOP.**

**Phase 0 gate:** A real phone-recorded WAV can be inspected/prepared locally without data loss.

---

## Phase 1 — DSP baseline and end-to-end CLI demo

**Goal:** Deliver an audible pipeline before doing research-scale ML.

### Task 1.1 — DSP graph and dry render

- [ ] Build small processing modules with an explicit order and typed, validated parameters.
- [ ] Start with bypass, gain, high/low-pass or parametric EQ, simple soft-clipping drive, and output limiter/guard.
- [ ] Provide `python -m riffinery render input.wav --preset bypass --output output.wav`.
- [ ] Ensure bypass behavior is documented, including any intended preparation differences.

**Acceptance:** Bypass is near-identical to prepared input; no unexplained latency or duration shift. **STOP.**

### Task 1.2 — Cabinet and effects

- [ ] Add cabinet convolution with **locally generated test IRs**; commercially licensed cabinet IRs may be installed separately later.
- [ ] Add one delay, a basic chorus, and one reverb. Prioritize correctness over sonic perfection.
- [ ] Add tests for impulse response, impulse delay timing, bypass, bounded output, and parameter ranges.

**Acceptance:** Every effect produces a predictable, testable change. **STOP.**

### Task 1.3 — Three demo presets and A/B files

- [ ] Implement configurable presets `clean`, `crunch`, `ambient` using the DSP modules.
- [ ] Export `original.wav`, `processed.wav`, and the JSON preset used for the render.
- [ ] Add a short listening-test checklist and document important differences and artifacts.

**Acceptance:** A user can hear three meaningfully different versions of one recording. Do **not** present them as a successful instrument conversion. **STOP.**

**Phase 1 gate:** The audio pipeline, renderer, export, and preset representation are reliable enough to reuse after ML conversion exists.

---

## Phase 2 — Data feasibility and evaluation set

**Goal:** Verify the central ML problem is trainable before investing in a large architecture.

### Task 2.1 — Data specification and licenses

- [ ] Add `docs/DATASET.md` defining source recording, target recording, recording conditions, source of rights, and permitted use.
- [ ] Use a versioned manifest with: `sample_id`, `source_path`, `target_path`, `split`, `performance_id`, `performer_id`, `source_type`, `recording_device`, `license`, plus notes.
- [ ] Decide the first target: **generic clean electric-like direct signal**, not a particular guitarist's finished record sound.
- [ ] Document exactly which training pairs are truly time-aligned and which are only note/event-aligned.

**Acceptance:** Dataset loader can validate manifests and report missing metadata without accessing external data. **STOP.**

### Task 2.2 — Tiny synthetic paired dataset

- [ ] Design a reproducible MIDI-to-audio procedure using **legally usable** acoustic and electric sample instruments, or a permitted synthesizer.
- [ ] Render the same MIDI note events into separate acoustic and dry electric domains.
- [ ] Apply *acoustic source only* phone-mic/room augmentations: room IR, mic EQ, distance filtering, mild noise/compression.
- [ ] Generate a **small proof-of-pipeline corpus first**, not a huge dataset.
- [ ] Log instrument/soundfont identities, renderer settings, seeds, and license information.

**Caution:** Identical MIDI events **do not imply waveform phase/sample alignment** across different instruments. Synthetic instrument samples can also poorly represent strumming, string noise, bends, and pickups.

**Acceptance:** Training pairs and provenance can be reproduced from a fixed seed; manual listening confirms source and target play the same notes/timing. **STOP.**

### Task 2.3 — Real-world holdout set

- [ ] Collect a small set of self-recorded acoustic guitar clips from actual phones, covering fingerpicking, single-note riffs, open chords, strumming, and noisy/roomy conditions.
- [ ] Add matched-performance targets **only if legitimately obtainable**, and separately mark clips without ground truth.
- [ ] Keep this holdout completely separate from model training and augmentation tuning.
- [ ] Split training/validation/test by performer, song/performance, and source assets as appropriate; **not randomly by overlapping audio chunk**.

**Important:** Recording an acoustic guitar with a microphone and pickup simultaneously gives aligned acoustic-mic/pickup data. It **does not** automatically create a ground-truth solid-body electric guitar DI target.

**Phase 2 gate:** The team can answer: *What are we actually supervising? What audio is aligned? How large is the synthetic-to-real domain gap?* If the answers are weak, stop and redesign data collection.

---

## Phase 3 — First ML acoustic-to-electric baseline (research only)

**Goal:** Test the hypothesis that one small model can preserve a performance while changing its instrument timbre.

### Task 3.1 — Baseline and training harness

- [ ] Implement dataset loading, short random crop sampling with consistent timing, reproducible train/validation split, checkpointing, and logging.
- [ ] Start with a small **1D convolutional encoder-decoder / U-Net** or another comparably simple model with well-supported mobile operators.
- [ ] Keep a plain DSP baseline and unprocessed source for listening comparisons.
- [ ] Use a fixed test set and a deterministic inference command (`python -m riffinery convert ...`).

**Acceptance:** One small batch completes forward/backward passes, can be saved/reloaded, and inference writes a WAV even before model quality is acceptable. **STOP.**

### Task 3.2 — Losses, carefully matched to the data

- [ ] Begin with multi-resolution STFT magnitude and log-magnitude or mel-spectrogram losses against genuinely corresponding electric targets.
- [ ] Use onset, note-activity, or fundamental-frequency preservation terms where estimates are reliable; begin by logging them as metrics before adding them to training.
- [ ] Use direct waveform L1/L2 **only when targets are truly sample-aligned**. On merely note-aligned synthesized clips, samplewise waveform loss is misleading.
- [ ] Add loudness/dynamics preservation diagnostics, but allow physical timbre changes to affect amplitude envelopes.
- [ ] Do not introduce adversarial/diffusion training until the simple model and dataset are understood.

**Acceptance:** A short overfit-on-small-data test shows training can decrease the chosen loss and inference produces finite, audible output. **STOP.**

### Task 3.3 — Actual small-scale experiment

- [ ] Train a bounded run with fixed seeds, saved configuration, source revision, checkpoints, and a reproducible evaluation command.
- [ ] Render a comparison pack: original acoustic, DSP-only, predicted clean electric, reference electric if available.
- [ ] Record failure cases: note deletion, pitch changes, smeared attacks, metallic artifacts, phasing, acoustic body resonance, poor strumming, noisy-room failures.

**Acceptance:** Results are auditable with reproducible WAVs, not only scalar losses. **STOP.**

**Phase 3 gate:** A model exists and can be evaluated. This does **not** yet establish product viability.

---

## Phase 4 — Evidence-based quality decision

**Goal:** Decide whether the core feature is genuinely useful, and where it breaks.

### Task 4.1 — Objective diagnostics

- [ ] Compare note/onset consistency between input and output (possibly using a separate pitch/MIDI extraction tool such as Basic Pitch, after checking suitability).
- [ ] Measure loudness, transient changes, clipping, spectral differences, and processing speed.
- [ ] Measure failures separately for single notes, chords, picking, strumming, and adverse mic/room conditions.
- [ ] Keep objective metrics distinct from perceived sound quality.

### Task 4.2 — Blind listening / musician feedback

- [ ] Create blind A/B/X-style listening tests with real guitarists (not only developers).
- [ ] Ask two separate questions: “Does it sound convincingly electric?” and “Does it preserve what I played?”
- [ ] Compare against DSP-only processing as a mandatory baseline.
- [ ] Log explicit pass/fail criteria and feedback before changing the architecture again.

**Decision:** If results are not convincing, return to Phase 2 or 3. Consider higher-quality paired data or a more structured source-separation/performance-conditioning design. Do not disguise poor conversion under aggressive distortion.

**Phase 4 gate:** Human listeners judge the conversion meaningfully better than DSP-only for the core target use case, with acceptable preservation of notes and rhythm. Criteria should be set **before** evaluating the final candidate.

---

## Phase 5 — Mobile feasibility spike (before full app work)

**Goal:** Demonstrate deployability with a **representative**, small convolutional model, not a whole application.

### Task 5.1 — Export and runtime compatibility

- [ ] Establish an iPhone model/OS baseline based on actual test hardware available.
- [ ] Evaluate an ExecuTorch Core ML and/or CPU path (or direct Core ML) for the **exact operators used by the model**.
- [ ] Implement one reproducible export script and numerical comparison between PyTorch and the deployed model on a short fixed input.
- [ ] Keep version constraints pinned; investigate any unsupported operations before expanding the architecture.

### Task 5.2 — Device benchmark

- [ ] Make a minimal non-production device harness that reads one local WAV, runs inference, and saves output.
- [ ] Measure peak memory, model size, load time, processing time per 10 seconds of audio, and device heating on a real phone.
- [ ] Check chunk boundaries, context padding, overlap/crossfade, length preservation, and repeatability.

**Do not promise a specific latency before benchmarking.** Offline rendering is acceptable for v0. The hardware and measurements determine practical thresholds.

**Phase 5 gate:** The model demonstrably runs on-device, or a documented technical decision authorizes a temporary cloud/hybrid fallback. Do not silently change product privacy promises.

---

## Phase 6 — On-device optimization

**Goal:** Meet measured mobile constraints without sacrificing the core performance.

### Task 6.1 — Streaming-style offline chunk renderer

- [ ] Bound memory with fixed-length chunk inference, receptive-field context, and measured overlap/crossfades.
- [ ] Compare stitched vs. whole-clip inference on a desktop reference; detect boundary clicks and shifts.
- [ ] Support cancellation and useful processing progress without blocking the UI thread.

### Task 6.2 — Model reduction

- [ ] Benchmark a smaller student model, channel reductions, FP16, and supported quantization paths.
- [ ] Test numerical and **audible** quality after every optimization. Do not assume INT8 is acceptable for audio fidelity.
- [ ] Record a model card with sample rate, input contract, training data limitations, device benchmark, and known failure cases.

**Phase 6 gate:** Reproducible mobile benchmark and listening results approve one frozen model artifact for MVP integration.

---

## Phase 7 — Minimal native iOS application

**Goal:** Make a working mobile UI without coupling it to uncertain AI internals.

### Task 7.1 — Native project and audio recording

- [ ] Create a SwiftUI project and audio service with AVAudioEngine/AVAudioSession.
- [ ] Request microphone permission, capture and play audio, import supported local audio, and preserve originals.
- [ ] Show waveform/progress and display clear recording errors.
- [ ] Test interruptions, headphones, background/foreground changes, and route/sample-rate changes.

### Task 7.2 — Non-destructive A/B and export

- [ ] Implement original/processed playback, A/B switching, a small preset selector, and WAV export/share.
- [ ] Use bypass or Phase 1 DSP as the temporary processing backend.
- [ ] Keep every change reproducible in a project/preset file.

**Phase 7 gate:** User journey works on a physical iPhone with no AI model integrated. **STOP.**

---

## Phase 8 — Full offline mobile conversion

**Goal:** Integrate the validated converter with reliable processing and user experience.

### Task 8.1 — Integrate model and renderer

- [ ] Load the frozen model on-device and run offline conversion outside the audio callback/UI thread.
- [ ] Process prepared input, output dry electric-like audio, and pass it through the editable DSP chain.
- [ ] Keep conversion results cached so adjusting a delay/EQ/preset does not rerun expensive acoustic-to-electric inference unnecessarily.
- [ ] Surface progress, cancellation, failure states, and memory limits.

### Task 8.2 — End-to-end testing

- [ ] Record a short acoustic phrase, convert, audition, A/B, adjust an effect, and export.
- [ ] Test on multiple real clips and at least two supported devices if available.
- [ ] Verify user audio stays local in a fully offline build.

**Phase 8 gate:** End-to-end MVP on a supported iPhone, with measured performance and an honestly described conversion quality level.

---

## Phase 9 — Production recipes and presets

**Goal:** Make the sound useful for a real musician or recording engineer, beyond exporting a processed audio file.

### Task 9.1 — Versioned production recipe

- [ ] Save a transparent JSON recipe: input processing, model version, guitar/amp style description, chain order, DSP parameter values, used IR identifiers and licenses, sample rate, and output settings.
- [ ] Provide readable guidance for approximating the sound in Ableton/Logic with equivalent stock effects where possible.
- [ ] Label settings as **approximations**, not an exact inverse solution revealing the instruments or studio gear behind an AI-generated sound.

### Task 9.2 — Simple human-readable sound controls

- [ ] Expose `clean ↔ driven`, `bright ↔ warm`, `dry ↔ spacious` using validated mappings into DSP parameters.
- [ ] Retain direct user control of the individual effect parameters.

**Phase 9 gate:** A musician can save a demo and reproduce a *usefully similar* signal chain in a DAW with documented limitations.

---

## Phase 10+ — Only after validation

Potential later work, **not approved for implementation now**:

- Tone matching to a legally supplied reference recording.
- More guitar pickup/body targets; amplifier capture/model libraries with suitable redistribution rights.
- Vocals: cleanup, EQ, compression, saturation, effects, and independent voice tracks.
- Multitrack sessions, project versioning, DAW export.
- Android, real-time monitoring, cloud collaboration.
- Natural-language controls that update **explicit, auditable** effects parameters.

Do not bundle these together into the MVP.

---

## 4. Repository layout — evolve progressively

Create only directories/files relevant to the active task. This is the **target shape**, not a command to scaffold everything immediately.

```text
riffinery/
├── README.md
├── pyproject.toml
├── .gitignore
├── docs/
│   ├── DATASET.md                 # Phase 2
│   ├── EVALUATION.md              # Phase 4
│   └── MOBILE_BENCHMARKS.md       # Phase 5
├── src/
│   └── riffinery/
│       ├── __init__.py
│       ├── __main__.py             # CLI entrypoint
│       ├── audio/                  # Phase 0
│       ├── dsp/                    # Phase 1
│       ├── datasets/               # Phase 2
│       ├── models/                 # Phase 3
│       └── inference/              # Phases 3, 6
├── tests/
├── configs/                       # Phase 1+
├── scripts/                       # Phase 2+
├── experiments/                   # Phase 3+; small metadata only
├── apps/
│   └── ios/                       # Phase 7+
└── local_data/                    # Gitignored audio/checkpoints
```

### Required development hygiene

- Small commits or easy-to-review changes scoped to one task.
- Tests for every deterministic DSP/audio-I/O behavior.
- Fixed seeds/configs for all ML experiments, with saved code revision and checkpoint metadata.
- No raw user audio in logs, crash reports, or repository history.
- Dataset and model licenses documented before redistribution/commercial use.
- No marketing claims about preserving *exact* performances, matching celebrity tones exactly, or guaranteeing studio-equivalent quality without evidence.

---

## 5. Decisions to revisit (do not prematurely lock in)

1. **32 kHz vs. 44.1/48 kHz model inference:** choose by actual bandwidth/quality/runtime measurements.
2. **Waveform U-Net vs. a more structured performance-conditioned system:** let dataset and Phase 4 failures decide.
3. **On-device vs. hybrid conversion:** default on-device, change only after real benchmark and explicit privacy/cost review.
4. **Mobile inference runtime:** ExecuTorch, Core ML, or another backend must be tested against the final ops and devices; no framework choice guarantees deployment.
5. **Matching paired data:** note-aligned samples may be enough for an early experiment, but not ground truth for an identical real-world guitar performance.
6. **Business/distribution rights:** soundfonts, amp models, commercial IRs, artist names, and recordings require independent licensing checks.

---

## 6. First message to paste into Codex

> Read `RIFFINERY_IMPLEMENTATION_PLAN.md` fully. We are starting Riffinery incrementally. **Implement only Phase 0, Task 0.1**: a minimal installable Python package, README, test scaffold, .gitignore, and working `python -m riffinery --help`. First inspect any existing repo and preserve existing code. Do not add audio processing, DSP, datasets, PyTorch, or mobile code yet. Run setup/help/pytest checks, update the plan's current status and Task 0.1 checkbox, summarize the changes and any blockers, and STOP. Do not continue to Task 0.2 until I explicitly ask.

### Subsequent prompts

After reviewing the previous result, use:

```text
Read RIFFINERY_IMPLEMENTATION_PLAN.md and the current repository state.
Implement only Phase X, Task X.Y.
Follow its acceptance criteria, add or update tests, run the checks,
update task status, and STOP. Do not implement future tasks.
```

---

## 7. Useful primary references (check live versions before integration)

- Apple Audio Engine / AVAudioEngine: https://developer.apple.com/documentation/AVFAudio/audio-engine
- PyTorch ExecuTorch getting started: https://docs.pytorch.org/executorch/stable/getting-started.html
- ExecuTorch mobile export/backends: https://docs.pytorch.org/executorch/stable/getting-started-setup.html
- Spotify Basic Pitch (optional pitch/onset diagnostics, not a magic audio-to-DI converter): https://github.com/spotify/basic-pitch

**Bottom line:** Build an honest DSP/audio proof of workflow first. Prove that acoustic-to-electric timbre transfer is perceptually convincing second. Only then shrink it to a phone and build the complete mobile experience.
