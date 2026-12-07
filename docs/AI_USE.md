# AI use record

A short, honest record of where AI tools were used in this project, kept so that use can be acknowledged as UCL's rules, the module and my supervisor require (see `AGENTS.md`, "AI-assisted work"). I am the author of everything I submit and I am responsible for understanding it. Edit entries so they are accurate.

For each entry: date; tool; what it was used for; what I did with the output (kept, changed, rejected); where it ended up.

| Date | Tool | Used for | What I did with it |
| --- | --- | --- | --- |
| [date] | Claude | Drafting the project plan from the project brief and the final-year guidelines | [rewrote / revised / accepted; state which] |
| [date] | Claude | Drafting `AGENTS.md`, `docs/INTERFACE.md` and the task files; explaining Wi-Fi sensing and machine learning concepts | [state what was changed] |
| [date] | Codex | Step 1 inspection of public datasets (UT-HAR and NTU-Fi) | [state what was verified independently] |
| 2026-12-06 | Codex | Read-only inspection of the local SenseFi UT-HAR files and upstream loader; drafted a read-only UT-HAR loader and synthetic loader tests | Loader and provenance edits retained. The SenseFi source does not establish the numeric class-ID-to-name mapping, so no semantic mapping was encoded. |
| 2026-12-07 | Codex | Checked the upstream UT-HAR converter, SenseFi paper and repository issues; added an explicitly UNVERIFIED provisional class-order constant and training-split summary, then moved its calculations into the package for importable tests | Source excerpts and limitations are documented; metrics are descriptive only and do not confirm class IDs. |
