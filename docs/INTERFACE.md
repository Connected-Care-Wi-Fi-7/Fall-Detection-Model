# Interface: cleaned CSI in, fall events out

**Status: DRAFT v0.2, a proposal. Not yet agreed with the second-year team.**
Written by me on 6 December 2026 from the team's documents (Specification v1.0.5, `docs/SIMULATOR.md`, `docs/FALL_CLASSIFIER.md`), the `feat/dsp-pipeline` branch (`cc-dsp`, commit `f27c60b`, not yet merged) and the hardware purchase list. Anything marked **ASSUMED** or **OPEN** has to be confirmed with the team. When this is agreed, change the status to v1.0 and record who agreed it and when.

Changes since v0.1: facts updated from the `cc-dsp` branch; fields not yet populated are listed; file format changed to JSON Lines; rationale added for frame rate, confidence and debouncing; runtime options compared, with a proposed spike; question 3 answered.

## 1. Purpose and scope

This document defines what my fall detection model receives and what it returns. It covers only the boundary between the team's pipeline and my model.

- **In scope:** the cleaned signal stream (input), fall events (output), a file format for offline development, and open integration questions.
- **Out of scope:** how the team cleans the signal, localisation and zones, and the 3D outputs. My model does **not** use tracks, heights or any 3D output.

## 2. What exists today (facts from the team's documents and code)

- The team's Rust `cc-core` crate defines the shared types. A `ProcessedFrame` carries one capture's timestamp and processed signal fields: amplitude, optional phase, dynamic amplitude, and optional variance. `motion_energy` exists "if available", with no agreed formula or units.
- The `cc-dsp` branch converts complex CSI to amplitude and phase, marks non-finite values as missing, unwraps phase, removes a linear phase offset per link, applies Hampel and Haar wavelet filtering, and subtracts a running background. Its output includes the **denoised amplitude** and the **signed residual**. **Currently `variance` and `motion_energy` are both `None`.** Its only export is seven diagnostic PNG heatmaps, not a recording. The branch is not merged, so it may change.
- The team's `FallClassifier` trait receives one `ProcessedFrame` and the current tracks per call, and returns zero or more `FallEvent`s. A `FallEvent` has a session-relative timestamp in nanoseconds and an optional track ID. It has no confidence field. The current stub reads track heights and ignores the CSI.
- The simulator is a Rust library that produces synthetic raw complex CSI: 1 transmit stream, 1 receive chain, 8 tones, at a caller-chosen whole-number rate (30 Hz in the docs' example, 100 Hz in the pipeline's fake source), seedable. It has four scenes (walking with a turn, sitting down, a fall, two occupants walking) and no recording export or replay mode. It generates CSI from each occupant's position and height plus bounded noise, with no velocity model and no physically validated fall signature, so it is used for integration testing only, not performance claims.
- **Recording export: not yet.** No named owner (the Sensing & Simulation role has no named lead in the docs) and no due date.
- **Hardware (purchase list):** GL.iNet Flint 3 (GL-BE9300) Wi-Fi 7 router, 2 to 3 Intel BE200 NICs, each in a Raspberry Pi 5 (via a PCIe to M.2 E-key HAT) or a mini PC. Intel's capture software is expected but **not yet received**. **OPEN:** what it supports and outputs.

## 3. Input to the model (proposal)

The model consumes a **stream of frames in time order, at a fixed sampling rate per session**. Each frame holds:

| Field | Type and shape | Status |
| --- | --- | --- |
| `timestamp_ns` | integer, session-relative | Strictly increasing |
| `dynamic_amplitude` | float, `[tx][rx][subcarrier]` | The signed residual after background subtraction. **Primary input.** Populated by `cc-dsp` |
| `amplitude` | float, `[tx][rx][subcarrier]` | Denoised amplitude. Optional extra input. Populated |
| `phase` | float, `[tx][rx][subcarrier]`, optional | Unwrapped phase. Used only if present |
| `variance`, `motion_energy` | | **Not used.** Currently empty, with no agreed definition |

Per session: `rate_hz`, `n_tx`, `n_rx`, `n_subcarriers` and the subcarrier (tone) indices.

**Missing values.** A missing value is `null` in files and `NaN` in memory. **ASSUMED:** the model treats it as "no information" and may interpolate. **OPEN:** does the team do any gap filling?

**Scale.** The values are in arbitrary units, so a fixed threshold means something different if the scale changes between sessions, hardware or the simulator. **OPEN:** is the signal normalised, and is the scale comparable between sources? Whatever the answer, my model normalises each session against its own noise floor, so thresholds are relative.

**Frame rate.** To see a movement that changes at 50 Hz you must sample at least 100 Hz (the Nyquist rule), and fall motion at 5 GHz can reach tens of Hz. **Request: at least about 100 Hz, steady.** Evidence: a downsampling experiment on a public dataset, showing how detection degrades at lower rates (to be run and added here). The real rate depends on the capture tool and the traffic configuration (**OPEN:** Student 1).

**Subcarriers and antennas.** These are set by the capture tool, the channel width and the hardware, not by the purchase list alone. The BE200 is, I believe, a 2×2 card (**to verify**). A 320 MHz channel has thousands of subcarriers in principle, but the tool may report fewer. The model must not hard-code the simulator's 8 tones: it accepts any count and summarises across subcarriers.

## 4. Output of the model (proposal)

One event per detected fall:

| Field | Type | Notes |
| --- | --- | --- |
| `timestamp_ns` | integer, session-relative | Time of the detected fall, **not** the time of the alert. Same clock as the input |
| `confidence` | float in [0, 1] | **Not in the spec or the team's `FallEvent`.** Proposed, see below |
| `kind` | string, `"fall"` | Reserved so activity states can be added later |

**Why confidence.** It lets the system choose a threshold, lets the false-alarm filter (FR-10) examine low-confidence events more closely, and gives me the score I need to measure sensitivity against false positives. Adding it to the shared type is a `cc-core` change (ADR and Platform & Integration lead review). **OPEN:** add an optional `confidence` to `FallEvent`, or keep it on my side for thresholding and evaluation only.

**Debouncing.** One fall makes many consecutive windows exceed a threshold, which would send many alerts for one fall (the name comes from a button that "bounces" and registers several presses). It has two parts: a **cooldown** after an alert, and requiring the condition to **persist** for a minimum time. The team's FR-10 adds "secondary state verification" (for example, checking the person stays still afterwards). **Proposal:** my model debounces internally so that one fall gives one event, and the team's FR-10 filter then applies the system-level checks. **OPEN:** agree this split.

My events map onto the team's `FallEvent` with the track ID left empty.

## 5. Offline development format (proposal)

So I can work in Python before any live integration exists, recordings are exchanged as files. **JSON Lines** (one JSON object per line) is proposed because it is easy for Rust to write; I convert to NumPy on my side. The team can choose a different format that is easier for them, if it carries the same content.

- **Line 1, header:** `{"type":"header","rate_hz":100,"n_tx":1,"n_rx":1,"tones":[...],"source":"simulator","scene":"fall","seed":1,"producer_version":"...","events":[{"kind":"fall","onset_ns":...,"end_ns":...}]}`. `source` is `simulator`, `public-dataset` or `hardware`. `events` holds the ground-truth events (for the simulator, the fall onset derived from the scene's keyframes).
- **Following lines, frames:** `{"type":"frame","timestamp_ns":...,"amplitude":[[[...]]],"dynamic_amplitude":[[[...]]],"phase":null}`
- **Events out:** JSON Lines, one event per line, with the fields in section 4.

**OPEN:** who writes the simulator and `cc-dsp` export. Until then my Python code works from public datasets, and any synthetic data I generate follows this format and is labelled "synthetic".

## 6. Runtime integration (open, not needed for the first demo)

The live system is in Rust and my model is trained in Python.

| Option | What it means | Notes |
| --- | --- | --- |
| A. ONNX in Rust | I export the trained model to ONNX (a portable model file) and a Rust runtime runs it inside the app | No Python at runtime, suits the "library" idea and MSIX packaging. Features computed at inference must match training exactly (parity test needed) |
| B. Separate local process | My Python runs alongside the app and exchanges data over a local socket | Simple to build. Harder to package, and a second process to run |
| C. Port a simple algorithm to Rust | Rewrite the rule-based detector in Rust | Only for simple rules |
| D. Files only | Offline recordings in and events out | Fine for demos |

Constraints from the team's rules apply to every option: processing stays local (listeners bind to `127.0.0.1` only) and their CI bans HTTP clients, WebSockets and similar crates. Some ONNX runtime crates download binaries at build time, so any crate must pass their `cargo-deny` checks (**not verified by me**).

**Proposal:** a one-day spike (the team's issue type for a time-boxed investigation): load a toy ONNX model in Rust and check that it builds under their rules. I supply a toy model with the agreed input shape. Lean towards A for ML models and C for the quick rule-based path. **OPEN:** the team's decision, and who owns the integration code. I provide the model, this spec and a few test vectors (an input window and the output it must give).

## 7. Timing

- My model aims to decide within **150 ms** of receiving the last frame of a window (my target). The team's end-to-end target is 250 ms from fall to alert dispatch, so the model's share is inside that budget.
- Window length and hop are my parameters (starting at about 2 s with a 50% overlap).

## 8. Change process

- This document is versioned. A change to any field in sections 3 to 5 is a new version, announced to the team.
- Changes to the shared Rust types follow the team's process (issue, ADR, lead review). This document then follows the agreed types.

## 9. Questions for the team meeting (priority order)

1. **Fields and scale:** are `dynamic_amplitude` and `amplitude` (and optionally `phase`) guaranteed populated, and is the scale normalised and stable across sources?
2. **Rate and shape:** what will the frame rate and the subcarrier and antenna counts be on real hardware (depends on Intel's capture software) and in the simulator? Can the rate be at least about 100 Hz?
3. ~~Does the simulated CSI contain a fall signature?~~ **Answered:** only indirectly, from the scripted pose change, so simulator results are for integration testing only.
4. **Export:** there is no recording export, no named owner and no date. Who owns it, and by when? Can it include ground-truth fall times?
5. **Confidence and debouncing:** add an optional `confidence` to `FallEvent`? Does the model debounce internally, with FR-10 filtering after it?
6. **Runtime:** will the team run the ONNX spike?
7. **Ownership:** where does this document live, and who signs it off?
8. **Intel software:** what does it support and output, and when will it arrive?
