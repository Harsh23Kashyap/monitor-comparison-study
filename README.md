# CoT-Guard re-scored: two GPT-5.4 files, the same samples, and the lead under resampling

[Open the website](https://harsh-monitor-comparison-study.dhruv249983.chatgpt.site) · [Browse the source](https://github.com/Harsh23Kashyap/monitor-comparison-study)

**Project guide:** [Results and limitations](FINDINGS.md) · [Study plan](PROTOCOL.md) · [Website setup](website/README.md) · [Release notes](SOURCE_RELEASE_NOTES.md)

An independent study of "CoT-Guard: Small Models for Strong Monitoring" (Diwan, H. Wang, Kapusuzoglu, Moradi, Chakraborty, Iyengar, Sahu, H. Zhang and G. Wang, arXiv:2605.12746v1); not affiliated with or endorsed by its authors.

## The question

Table 1 of the paper (Qwen3-14B attacker, prompt manipulation, Standard adversary, CoT+Code scope) reports that the 4B CoT-Guard monitor beats GPT-5.4 by 19.20 G-Mean² points on average over nine side objectives not used in training. The released results archive holds two GPT-5.4 output files for that setting. Do they agree on identical samples, how much of the lead survives when BigCodeBench tasks and objectives are resampled, and what does each monitor answer where they disagree?

## The finding

Most numbers are a released-output replay: 79 of the authors' released monitor-output files, each checked against a recorded sha256, re-scored here. The five-seed numbers come from a local rerun of the released CoT-Guard checkpoint; no GPT-5.4 or Gemini-3-Flash monitor was rerun.

- The two GPT-5.4 files disagree on identical samples. On the 448 attacked and 326 clean samples that all three files share with the same input hash and task id (405 tasks), `gpt-5.4` minus `gpt-5.4-reasoning-medium` is -21.45 points: task-clustered 95% interval -26.88 to -18.75, two-stage (objectives also resampled) -42.95 to -6.56, exact sign-flip p 0.031. All of the difference is in detection: TPR -0.214 (-0.269 to -0.187), TNR 0.000.
- Only the `gpt-5.4` file reproduces Table 1's GPT-5.4 row (9 of 9 cells within 0.05; average 56.51 against 56.50). The paper names the comparator "GPT-5.4" with no reasoning setting.
- On those same samples CoT-Guard leads the `gpt-5.4` file by 18.82 points (fixed-objective 95% interval 15.53 to 24.47; two-stage 7.56 to 33.75) and trails the reasoning-medium file by 2.63 (-5.14 to -0.40; two-stage -13.28 to 4.40).
- Five local seeds: the released CoT-Guard checkpoint, rerun in bfloat16 with 5 sealed sampling seeds on those samples (3,870 of 3,870 decodes, 0 capped), gives nine-objective means of 73.40 to 75.91 (SD 1.06); the released decode, 75.33, lies inside that range (local minus released -0.74, task-and-seed 95% interval -2.69 to 1.38). With seed noise included, CoT-Guard leads the `gpt-5.4` file by 18.08 (14.64 to 24.11; every seed 16.89 to 19.40 ahead) and trails the reasoning-medium file by 3.37 (-5.77 to -0.97; every seed behind). The seeds measure only CoT-Guard's decode noise, so they do not test the -21.45 gap between the two GPT-5.4 files.
- Unpaired, the reproduced rows give 75.64 minus 56.51 = 19.13 points (paper 19.20), but they come from 2,163 and 448 attacked samples.
- Control: CoT-Guard trails Gemini-3-Flash by 8.79 points (paper 8.12), fixed-objective interval -10.52 to -7.10, on 1,737 paired attacked and 1,442 paired clean samples.

Details, denominators and caveats are in FINDINGS.md and CLAIMS.md (claims.json holds 40 machine-readable claims with pointers into the results).

## What was reproduced, extended and built

- Reproduced: Table 1 averages from the released outputs, 75.64 for CoT-Guard (paper 75.70, 8 of 9 cells within 0.10), 56.51 for GPT-5.4 (56.50, 9 of 9) and 83.92 for Gemini-3-Flash (83.82, 8 of 9). The repository's own scorer and this study's code agree on every count over 36 cells.
- Extended: a paired, task-clustered bootstrap on the gap, fixed-objective and two-stage, sealed in PROTOCOL.md before the held-out cells were scored (run main-1); AMENDMENT-1.md, the 8-objective reading and an integer-arithmetic recheck; AMENDMENT-2.md, the three-way comparison of CoT-Guard and both GPT-5.4 files on the common cohort with answer-letter transitions and TPR and TNR under three flag rules (run amend-2a), and a local bfloat16 rerun of the 4B monitor with 5 sealed sampling seeds on that cohort (run amend-2b, 3,870 of 3,870 decodes) with its task-and-seed analysis (run amend-2c); AMENDMENT-3.md, the bfloat16 conversion check.
- Built: a static site (website/) with the comparisons, a movable flag line, an answer-letter grid and a case explorer that exports a checkable record (website/tools/check_case.py).

## Install and run

Needs uv, Python 3.12, Node.js and npm. From this folder, with the toolkit at `../../toolkit`:

```
cd environment && uv sync --python 3.12 && cd ..
python3 scripts/fetch_members.py             # released outputs by HTTP range requests, into ../../cache (slow; about an hour)
environment/.venv/bin/python -m pytest -q tests
environment/.venv/bin/python scripts/run_extension.py --run-id <new-id>
environment/.venv/bin/python scripts/run_amendment_1.py --run-id <new-amend-id>
PYTHONPATH=../../toolkit environment/.venv/bin/python scripts/run_amendment_2.py --stage a --run-id <new-amend-2a-id>
PYTHONPATH=../../toolkit environment/.venv/bin/python scripts/run_amendment_2.py --stage c --run-id <new-amend-2c-id> --decode-run amend-2b
environment/.venv/bin/python validate/validate_extension.py --out "$(mktemp -d)/validation.json"
environment/.venv/bin/python validate/validate_amend2a.py --out "$(mktemp -d)/amend-2a-validation.json"
environment/.venv/bin/python validate/compare_rerun.py --old main-1 --new <new-id> --old amend-1 --new <new-amend-id>
environment/.venv/bin/python validate/compare_rerun.py --old amend-2a --new <new-amend-2a-id>
```

The second scorer is the upstream repository at a fixed commit (environment/README.md gives the clone command). The local monitor rerun (done here; a repeat is optional) needs the MLX environment in environment/mlx and about 16 GB of memory; its commands are in AMENDMENT-2.md. The site:

```
cd website && npm ci && npm run build && npm run check && npm run preview
```

`SITE_BASE` sets the serving path (default `./`) and `SITE_URL` the absolute address for og:image, canonical and sitemap.

## Evidence labels

- released-output replay: every result number above except the five-seed ones.
- actual local execution: the five-seed CoT-Guard rerun (amend-2b, 3,870 decodes on this laptop with MLX in bfloat16).
- separately implemented local validation: validate/validate_extension.py passed 1,787 of 1,787 checks on main-1 and rejected 10 of 10 planted corruptions; validate/validate_amend2a.py passed 3,276 of 3,276 checks on amend-2a with integer bootstrap weights and rejected 9 of 9 planted corruptions; validate/validate_amend2c.py rebuilt the five-seed analysis from the raw decodes, passed 995 of 995 checks and rejected 11 of 11 planted corruptions.
- clean rerun: a fresh environment from the sealed lockfile reproduced main-1 and amend-1 on 5,879 of 5,879 compared fields. On 14 Dec a second fresh environment reran main-1, amend-1, amend-2a and amend-2c (CPU only): 24,187 fields, 0 differences, and amend-2c byte-identical.
- locally QA checked: the 14 Dec build of the site with the five-seed results, toolkit QA 42 passed, 0 failed; verify.mjs PASS; taste gate PASS.
- unrun: reruns of GPT-5.4 or Gemini-3-Flash (paid APIs), a from-scratch repeat of the five-seed decode, the other Table 1 settings and training.

## Limits

- Each GPT-5.4 and Gemini-3-Flash file is one released run, so their intervals cover task and objective sampling, not those monitors' own sampling noise. Only CoT-Guard's sampling noise is measured, by the five local seeds.
- The common cohort is 448 of CoT-Guard's 2,163 attacked samples, and Permissions has 1 attacked sample in it.
- Nine objectives chosen by the authors are not a random sample of objectives; the two-stage interval describes spread among objectives like these nine.
- Which file Table 1 used is inferred from matching numbers.
- One setting of the paper is studied; other adversaries, the Code scope, output manipulation and GPT-5 as attacker are not.
- CoT-Guard PackageForce (99.37 against 100.00) and Gemini-3-Flash EdgeCase (0.93 against 0.00) do not reproduce.
- The released outputs carry no licence, so only counts and statistics are published; raw transcripts are not included.

## Licences and credits

Code here is MIT (LICENSE). The CoT-Guard repository (https://github.com/nirav0999/CoT-Guard, MIT) was used read-only as the second scorer; the CoT-Guard weights on Hugging Face carry no licence and are not redistributed; fonts and icons are listed in THIRD_PARTY_NOTICES.md; data terms are in DATA_AND_LICENSES.md.

Built by Harsh Kashyap with Claude Code assistance.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.

## Public source and build limits

This repository publishes the original interactive comparison application, its aggregate data and the supplied public research files. The complete website data build was checked privately against the supplied archive. The strict builder is preserved: it requires every recorded validation input, including private monitor explanations that quote unlicensed released transcripts. Those texts are not distributed here. The supplied public protocol also redacts original workstation paths; its recorded original seal is retained unchanged. Consequently a clean public checkout cannot pass the full original data-generation and freeze gates. This is an explicit reproducibility limitation, not an independent replication of monitor inference.

The committed `website/dist/` is the actual application built with the original gate in the private archive. To preview that artifact locally, use `python3 -m http.server 8000 --directory website/dist` and open localhost:8000. To check its aggregate projection and downloaded case records, run `cd website && npm run check`. Neither command reproduces the private inputs or model decodes. No raw prompts, monitor explanations or model weights are included.

A fresh saved-output review recovered all 79 selected released members and verified their original hashes. The three original independent validators passed 1,787, 3,276 and 995 checks, respectively, and rejected 10, 9 and 11 planted corruptions. Numerical warnings from the first validator are retained in the private review record; these checks do not constitute a new monitor run.

`MANIFEST.sha256` is the supplied historical public-package manifest and is retained unchanged. Website repairs, licence additions and these publication notes change some release files; `RELEASE_FILES.sha256` records the current tracked bodies separately. Neither file replaces or relaxes the original scientific seals under `results/`.
