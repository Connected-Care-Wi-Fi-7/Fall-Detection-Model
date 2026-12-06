# AGENTS.md

Instructions for AI coding agents (Codex, Claude Code, Cursor, Copilot and others) working in this repository. Everything an agent needs is in this file and the documents it links. Task-specific instructions live in `docs/tasks/`; if a task file and this file disagree, ask me.

## The project

This repository holds my UCL final-year individual project: **machine learning fall detection (and a small set of activity states) from Wi-Fi 7 Channel State Information (CSI)**. It is part of the IXN project "Connected Care with Wi-Fi 7", built alongside a second-year team (COMP0016 Team 12). I wrote the individual project plan, and my supervisor must approve major scope changes.

I am new to machine learning and to Wi-Fi sensing. **I must understand every line I submit**, so clarity beats cleverness (see "How to work with me").

Background in brief: a Wi-Fi receiver measures a complex number per subcarrier per antenna pair for every packet (the CSI). A person moving changes the CSI. A fall appears as a sudden burst of movement followed by stillness.

## Who owns what

| Part | Owner | Where |
| --- | --- | --- |
| CSI capture (Intel BE200) | Second-year team | Their repo, `[TEAM REPO URL]` |
| Signal cleaning (Hampel, wavelets, phase unwrapping, static removal) | Second-year team | Their repo |
| 3D mapping, zones, triggers, dashboard, alerts, CSI simulator | Second-year team | Their repo |
| **Features from cleaned CSI, fall detection, activity states, evaluation, model export, library and spec** | **Me** | **This repo** |

Hard boundaries:

- My model's input is **cleaned CSI only**. I do not use the team's 3D, centroid, height, velocity or zone outputs.
- I do not implement signal cleaning, localisation or zone logic. The one exception is a basic cleaning step for raw public datasets, which should mirror the team's cleaning as closely as it is documented.
- I do not edit the team's repo. Anything I need from it is raised with the team as a request.

## Read before changing anything

| Document | What it tells you |
| --- | --- |
| `README.md` | What the project is, how to set up and run it, current status |
| `docs/INTERFACE.md` | The contract with the team: input (cleaned CSI) and output (events) formats. **Source of truth for formats. Never guess a format; if it is missing or contradicts the code, stop and ask** |
| `docs/INCIDENTS.md` | The spec of what can be detected over Wi-Fi, grouped by evidence level |
| `docs/DATA_PROVENANCE.md` | Every dataset used: source, licence, subjects, hardware, labels |
| `docs/EXPERIMENTS.md` | Log of experiments, decisions and results |
| `docs/AI_USE.md` | How AI assistance is recorded for this project |
| `docs/tasks/` | One file per task given to an agent |

The team's documents are the source for anything on their side. In their repo, read `SPECIFICATION.md` (for example FR-03, edge-based fall detection classifier, and FR-10, false-alarm mitigation), `docs/FALL_CLASSIFIER.md`, `docs/SIMULATOR.md` and `docs/ARCHITECTURE.md`. Do not copy them here; link to them and note which commit or version of them my work was checked against. When you cite a requirement, give its number and name.

## Commands

Defaults below; correct them if the repo differs.

```sh
python -m venv .venv && source .venv/bin/activate   # once per clone
pip install -e ".[dev]"                             # install the package and dev tools
ruff format .                                       # format
ruff check .                                        # lint
pytest                                              # tests
```

Pin dependency versions in `pyproject.toml` (and a lock file if used). Do not add a dependency without telling me. The library part of this repo should stay light, because other people may import it: keep heavy dependencies (for example PyTorch) in optional extras, separate from the core feature code.

## Layout (planned)

```
src/<package>/
  features/     windowing, normalisation, spectrograms (cleaned CSI -> model input)
  models/       rule-based baselines, classical ML, neural networks
  eval/         splits, metrics, plots
  export/       ONNX export and parity checks
  interface/    reading the team's input formats, writing output events
tests/
docs/
scripts/        runnable demos and experiments, thin wrappers over the package
data/           NOT committed (see rules below)
```

## Machine learning and data rules

- **Split by person, session or environment, never randomly by window.** Windows from the same recording must never appear in both training and test sets. Say how each split was made. **Exception:** if a public dataset provides its own split and gives no grouping information, I may use that split, but it must be recorded in `docs/DATA_PROVENANCE.md` and `docs/EXPERIMENTS.md` as possibly leaking between train and test, and results must never be described as person- or environment-independent.
- **Reproducibility:** fix and record random seeds, and record dataset version, window length, label rule and model parameters for every reported result.
- **Report honestly.** Report sensitivity, false-positive rate, a confusion matrix and detection delay, not accuracy alone. Compare against the project targets (sensitivity of at least 90%, false-positive rate of at most 5%, inference time of 150 ms or less) and say plainly where they are not met.
- **Label results by what they were measured on:** "simulator-verified", "public-dataset-verified" or "hardware-verified". Never describe simulator or public-dataset results as hardware results.
- **Baselines first.** Build the simple method (a threshold rule, then classical ML) before a neural network, and compare against it.
- **Training and deployment must match.** Preprocessing at inference must be identical to training. When exporting a model (ONNX), add a test that the exported model and the original give the same outputs on the same input.

## Privacy and data rules

These follow the team's requirements FR-05 (local processing) and FR-06 (privacy-first testing), and my ethics statement.

- No personally identifiable information. Recordings use anonymous participant codes only. Never commit names, photos, video or anything identifying.
- **Never commit data.** `data/`, raw captures (`*.pcap`, `*.pcapng`) and large files are git-ignored. Provide scripts that download public datasets, and check the licence first.
- A public dataset may only be used after it has an entry in `docs/DATA_PROVENANCE.md`.
- My own recordings of volunteers may only be made and stored after ethics review is complete.
- The package must work **offline**: no network calls at import or inference time, no telemetry. Dataset download scripts are separate, explicit and never run automatically.
- Never commit secrets, `.env` files or local tool folders.

## Python rules

- Type hints on public functions, and docstrings on every public function, class and module.
- Small, single-purpose functions with clear names. No clever one-liners that I would struggle to explain.
- No `print` in library code (use `logging`); scripts may print.
- Every change comes with tests that run without hardware, network or large data. Use tiny synthetic arrays where the correct answer is known.
- Keep magic numbers out of the code: thresholds, window lengths and similar values are named parameters in a config object.

## How to work with me

- **Plan first.** For any non-trivial task, show a short plan and wait for my go-ahead.
- **Small steps, explained.** After each step, explain in plain language what the code does and why. Define any maths or signal-processing term you use.
- **Ask, do not guess,** about anything you cannot see (formats, hardware, team behaviour). Flag a mismatch between documents and code.
- **Stay in scope.** Do only what the task file asks. Do not touch the team's repo, change the interface silently or add dependencies without saying so.
- **References.** If you use an algorithm from a paper or code from elsewhere, tell me, with the source, so I can cite it. My university requires a reference for any copied code beyond a few lines, and the report must make clear which work is mine.

## Git workflow

Lighter than the team's, but in the same spirit:

- Work on a branch named `type/short-name` (`feat`, `fix`, `docs`, `chore`, `refactor`, `test`) and never commit straight to `main`. I merge by pull request, reading the diff first.
- Commit messages: `type(scope): description`, for example `feat(features): add sliding window function`. Keep commits small and focused.
- Do not commit, push, open pull requests or create issues unless I ask you to.
- Do not commit data, large files, secrets or notebooks with outputs containing data.

## AI-assisted work

I am the author of everything I submit and I am responsible for understanding it and being able to explain it. This follows the second-year team's rule in their `CONTRIBUTING.md`.

- AI tools never contribute under their own GitHub account. Every commit, issue, pull request and comment comes from my account.
- Do not add `Co-Authored-By` trailers for AI tools to commits, and do not add "Generated with ..." footers to pull requests or documents.
- Do not add links to AI tool sessions or chat threads, or hidden attribution comments, to commits, issues, pull requests or comments.
- Every issue and pull request that an AI tool drafted, in whole or in part, must end with a short, plain one-line disclosure, for example "This was drafted by Codex and reviewed by me before being submitted." Use the name of the tool that drafted it.
- This does not replace any declaration the module requires for assessed work. I follow the module's rules, my supervisor's guidance and UCL's current policy on declaring AI use, and I record my use in `docs/AI_USE.md`.

## Before you say a task is done

1. Run the format, lint and test commands above and report what they actually printed. Do not claim they pass without running them.
2. Check each acceptance criterion in the task file and say which are met.
3. List anything that could only be checked with real hardware or real data and was not verified.
4. Add an entry to `docs/EXPERIMENTS.md` for any reported result, and an entry to `docs/AI_USE.md` for what you produced.