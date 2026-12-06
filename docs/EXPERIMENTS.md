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
