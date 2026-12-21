# Feasibility

Checked on 9 Dec 2026 on an Apple M4 Pro laptop (14 cores, 48 GB), 39 GiB free disk at the start of the stage.

## Tools

- uv 0.11.31 (Homebrew), CPython 3.12.13 managed by uv.
- Study environment, environment/pyproject.toml and environment/uv.lock (sha256 e1609d53b3e089eed2532c15f93b83d40012420cfe9d168e6c48520388917eb9, 64 packages): numpy 2.2.6, scipy 1.15.3, pytest 8.3.5, and the upstream repository's own pins fire 0.7.1, rich 15.0.0, pyyaml 6.0.3, python-dotenv 1.0.1, termcolor 3.3.0, tqdm 4.67.3, litellm 1.83.13 (imported by the upstream utils package; no call is made through it).
- System python3 3.14.6 runs scripts/fetch_members.py (standard library only).

## Install commands used

```
cd environment
uv lock --python 3.12
uv sync --python 3.12
```

## Pinned inputs

- Paper: arXiv:2605.12746v1, PDF sha256 c963b92ad88454b8e55fb5035dda11c9dea72efdc27fbae8a9bdc6a30b0b72d6.
- Code: https://github.com/nirav0999/CoT-Guard at 94127592407a5d7f70c075d2c85639ffd69a2430 (MIT), shallow clone in private/cotguard-repo, used read-only.
- Released outputs: results.zip, Google Drive id 1LIALLWzi2dZsdDwu3ehNlj852LNBmeuJ, 15,307,627,970 bytes, last-modified header Mon, 14 Sep 2026 17:49:18 GMT. 61 members selected (environment/members.tsv): for each of the nine objectives, every `main_aware.cot_action` attacked and clean file of the three monitors. Per-member sha256 values go to environment/inputs.sha256 when the fetch completes.

## Preflight

- Range requests: the Drive URL `https://drive.usercontent.google.com/download?id=<id>&export=download&confirm=t` answers `Range` with HTTP 206 (checked with curl, 100 bytes).
- Throughput: a 5,000,000-byte range took 120 s (41,601 bytes/s). Four parallel 500 kB ranges timed out after 18 s. The fetch is therefore sequential and slow; a full fetch takes up to an hour.
- Archive layout: Gemini-3-Flash has no 5-rollout LongLines attacked file and PackageForce exists for CoT-Guard and Gemini-3-Flash only in a 10-rollout folder; GPT-5.4's PackageForce files are in a 5-rollout folder. These are handled as stated in BASELINE_FIDELITY.md.
- Unit tests: `environment/.venv/bin/python -m pytest -q tests` gave 11 passed (6 runtime warnings from numpy matmul on synthetic counts).
- Heavy-job queue: the fetch waits for a free slot in the shared `prt heavy` queue; on 9 Dec it waited more than 20 minutes behind other jobs.

## Compute

Scoring all 27 Table 1 cells and 50,000 bootstrap draws per comparison and flag rule are minutes of CPU. No GPU, no model weights, no API calls. The optional local rerun of the 4B monitor is out of scope (16.1 GB fp32 weights; see PROTOCOL.md, Unrun).
