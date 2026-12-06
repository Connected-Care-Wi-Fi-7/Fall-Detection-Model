# Data provenance

Every dataset used in this project has an entry here **before** it is used. A dataset with no entry must not be used. Data itself is never committed (`data/` is git-ignored); this file records where it came from and what is known about it.

Entry fields: name and version; source link; licence (and who owns the code licence versus the data licence); date obtained; file name and SHA-256 hash; capture hardware; classes; array shape and sampling rate; raw or processed; train/test split and whether it is grouped by person, session or environment; what it is used for; confirmation that it contains no personally identifiable information (PII); known limitations.

## UT-HAR (SenseFi distribution)

Items marked **TO VERIFY** come from Codex's Step 1 report and must be checked against the sources before this entry is relied on.

- **Name and version:** UT-HAR, as distributed with the SenseFi benchmark.
- **Source:** https://data.mendeley.com/datasets/dzvgyxkx2f/1 (SenseFi distribution). Original dataset repository: https://github.com/ermongroup/Wifi_Activity_Recognition
- **Licence:** the Mendeley distribution is reported as CC BY 4.0 (**TO VERIFY on the page**). The original repository's GPL-3.0 licence is reported to apply to code (**TO VERIFY** whether it also covers the data). Cite the dataset and the SenseFi paper separately from any loader code.
- **Date obtained:** 06/12/26
- **File and hash:** UT_HAR.zip, SHA-256 5A0ADAF244F5FA656E32250C5AC8FD53A4D1FDAE8005739B4BBD336DCF1AAE94
- **Capture hardware:** Intel 5300 NIC, 3 antenna pairs, 30 subcarriers per pair (Wi-Fi 4, not Wi-Fi 7).
- **Classes:** lie down, fall, walk, pick up, run, sit down, stand up.
- **Shape and rate:** SenseFi clips are `[3, 30, 250]` (about 0.25 s at a reported 1,000 Hz). **TO VERIFY** after download.
- **Raw or processed:** SenseFi's benchmark arrays are amplitude only. The original release has longer recordings with annotations (about 4 GB).
- **Split:** SenseFi provides 3,977 training and 996 test samples. **It is not documented as grouped by person, session or environment**, so it may leak between train and test and must not be presented as person-independent.
- **Used for:** rule-based fall detection baseline (Stage A), and later the original longer recordings (Stage B).
- **PII:** [confirm: no names, images or identifying information in the files]
- **Known limitations:** one environment, Wi-Fi 4 hardware, clips too short for sustained stillness, no fall-onset timestamps in the processed clips, sample-level split.
