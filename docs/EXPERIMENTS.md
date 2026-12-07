# Experiments and decisions log

A running log of decisions and results. It is the basis of the logbook that the project guidelines recommend, and of the report's design and evaluation chapters. One entry per experiment or decision, newest at the bottom.

For each **result**, record: date; question; dataset and version (from `docs/DATA_PROVENANCE.md`); split and its limitations; code version (commit); parameters and random seed; the numbers (sensitivity, false-positive rate, confusion matrix, delay if available); what it was measured on (**simulator-verified**, **public-dataset-verified** or **hardware-verified**); what it means, and what it does not.

For each **decision**, record: date; the options; what was chosen and why; who agreed.

## Template

### [date] [short title]
- **Type:** decision / result
- **Details:**
- **Measured on:**
- **Limitations:**
- **Next step:**

## Entries

### [date] Dataset choice for the first baseline
- **Type:** decision
- **Details:** UT-HAR chosen over NTU-Fi after Codex's Step 1 inspection. Stage A uses the SenseFi clips (about 0.25 s, so a clip-level rule). Stage B (later) uses the original longer recordings.
- **Limitations:** the provided split is not documented as person- or environment-independent, so results may be optimistic.

### 2026-12-07 UT-HAR training-split descriptive summary
- **Type:** result (descriptive data inspection; no detector fitted)
- **Dataset and split:** locally supplied SenseFi UT-HAR distribution, training split only (3,977 clips; ID counts: 0=525, 1=354, 2=1,172, 3=396, 4=967, 5=320, 6=243). The split is not documented as person- or environment-independent.
- **Method:** per-feature z-score using means and population standard deviations computed over the training split only; zero-standard-deviation features use scale 1. This does not reproduce SenseFi's per-split min-max scaling. Per-clip variance is population variance over time per feature, averaged across features. Frame energy is mean squared standardized feature value; ratio is maximum frame energy divided by median frame energy. Names use the paper-order provisional mapping, whose ID mapping remains **UNVERIFIED**.
- **Results:** ID/name — clips; median variance; median peak/median energy ratio: 0/lie down — 525; 0.091000; 1.779082. 1/fall — 354; 0.025221; 1.514690. 2/walk — 1,172; 0.159838; 2.134180. 3/pick up — 396; 0.077213; 1.673305. 4/run — 967; 0.101181; 2.081256. 5/sit down — 320; 0.145709; 1.751649. 6/stand up — 243; 0.101481; 1.812454.
- **Interpretation:** walk is highest on both summaries; run is second-highest on peak/median ratio but third on variance. Lie down ranks third-lowest by variance but fourth by ratio. Expected stronger movement for run/walk is partly reflected; low lie-down energy is not consistent across both summaries. This does not verify class-ID semantics, and the low provisional fall values are not evidence to relabel classes.
- **Measured on:** **public-dataset-verified** (training-split descriptive summaries only; not detector performance).
- **Code version:** working tree; no commit recorded.
- **Limitations:** saved transformed arrays, no timestamps, and 1 kHz is a documented assumption rather than verified sample metadata; one environment, Wi-Fi 4 Intel 5300 data, potentially optimistic sample-level split. No test-set evaluation or detection delay was performed.
- **Next step:** inspect upstream label-converter evidence before using the provisional mapping in a detector.
