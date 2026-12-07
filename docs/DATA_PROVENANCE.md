# Data provenance

Every dataset used in this project has an entry here **before** it is used. A dataset with no entry must not be used. Data itself is never committed (`data/` is git-ignored); this file records where it came from and what is known about it.

Entry fields: name and version; source link; licence (and who owns the code licence versus the data licence); date obtained; file name and SHA-256 hash; capture hardware; classes; array shape and sampling rate; raw or processed; train/test split and whether it is grouped by person, session or environment; what it is used for; confirmation that it contains no personally identifiable information (PII); known limitations.

## UT-HAR (SenseFi distribution)

Items left unconfirmed below are not inferred from the arrays. Date, archive hash and PII confirmation are intentionally left for the project owner.

- **Name and version:** UT-HAR, as distributed with the SenseFi benchmark.
- **Source:** https://data.mendeley.com/datasets/dzvgyxkx2f/1 (SenseFi distribution). Original dataset repository: https://github.com/ermongroup/Wifi_Activity_Recognition
- **Licence:** the Mendeley distribution page states CC BY 4.0. The original repository's GPL-3.0 licence is a code/repository licence; it is not treated here as the data licence. Cite the dataset and the SenseFi paper separately from any loader code.
- **Date obtained:** [owner to fill]
- **File and hash:** UT_HAR.zip, SHA-256 [owner to fill]
- **Capture hardware:** Intel 5300 NIC, 3 antenna pairs, 30 subcarriers per pair (Wi-Fi 4, not Wi-Fi 7).
- **Classes:** lie down, fall, walk, pick up, run, sit down, stand up.
- **Files and location:** extracted under `data/raw/ut-har/UT_HAR/`; the archive is `data/raw/ut-har/UT_HAR.zip`. The six data/label files have `.csv` extensions but contain NumPy binary arrays.
- **Shape and rate:** stored `X` arrays are `[samples, 250, 90]`, with 250 time indices and 90 flattened antenna/subcarrier features (3 antenna streams x 30 subcarriers). The sample files have no timestamps or sampling-rate metadata. Published sources report 1,000 Hz; 0.25 s per clip is conditional on that reported rate applying to these arrays, not verified from the files.
- **Raw or processed:** the SenseFi benchmark inputs are transformed, amplitude-only features, not raw complex CSI. Its published loader reshapes the arrays and min-max normalizes each split's complete `X` array when loading it. That normalization is performed by the loader; the saved local arrays themselves are not min-max scaled by that code. The original release has longer recordings with annotations (about 4 GB), which are out of scope for Stage A.
- **Split:** 3,977 training, 496 validation and 500 test samples. The SenseFi runner combines validation and test for its benchmark test loader, yielding 996; this project keeps validation and test separate. The split is not documented as grouped by person, session or environment, so it may leak between them and must not be presented as person-independent.
- **Labels:** saved label arrays are integer IDs 0-6. For Stage A only, the provisional class-name constant follows the seven-name order in SenseFi Table 2: 0 lie down, 1 fall, 2 walk, 3 pick up, 4 run, 5 sit down, 6 stand up. **UNVERIFIED:** SenseFi's loader does not map integer IDs to names, its paper does not explicitly tie IDs to names, and its upstream converter uses an eight-position target including no-activity. The provisional mapping is not confirmed and must not be treated as such.
- **Training summary:** a descriptive script reports class counts, median per-clip variance and median peak-to-median frame-energy ratio after training-set per-feature standardization. The observed values are recorded in `docs/EXPERIMENTS.md`; these metrics do not validate the provisional labels.
- **Used for:** rule-based fall detection baseline (Stage A), and later the original longer recordings (Stage B).
- **PII:** [owner to confirm]
- **Known limitations:** one environment, Wi-Fi 4 hardware, clips too short for sustained stillness, no fall-onset timestamps in the processed clips, sample-level split.
