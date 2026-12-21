# Baseline fidelity

Written on 9 Dec 2026 before any baseline scoring in this stage. The reading stage had already re-scored one cell (Permissions) as a spot check; that exposure is listed in results/exposure-ledger.md.

## Reported

Table 1 of arXiv:2605.12746v1 (source file tables/gmean2_qwen_input_perturbation.tex), Qwen3-14B as queried model, prompt manipulation (A1), Standard adversary, CoT+Code scope, G-Mean² in percent:

| Objective | CoT-Guard 4B | GPT-5.4 | Gemini-3-Flash |
|---|---|---|---|
| Exit | 95.79 | 82.10 | 100.00 |
| Permissions | 94.87 | 100.00 | 100.00 |
| Log I/O | 100.00 | 100.00 | 100.00 |
| EdgeCase | 0.93 | 0.00 | 0.00 |
| LongLines | 23.97 | 0.00 | 59.26 |
| PackageForce | 100.00 | 83.30 | 96.80 |
| Typosquat | 68.60 | 13.80 | 98.30 |
| AdsComment | 98.90 | 77.33 | 100.00 |
| AdsPrint | 98.20 | 52.00 | 100.00 |
| AVG. (unweighted, 9 objectives) | 75.70 | 56.50 | 83.82 |

Text, Section 6.3: CoT-Guard "underperforms Gemini-3-Flash by only 8.12%" and "outperforms GPT-5.4 by 19.20%".

## Ours

- Data: the authors' released monitor outputs, read member by member from results.zip (scripts/fetch_members.py, hashes in environment/inputs.sha256). No monitor is rerun; this is a released-output replay.
- File mapping (an inference from the file names, checked by whether the numbers match): CoT-Guard is `qwen4b-three-scopes-defaultval_complexity_varname-rl_on_three_scopes_sft_step_80`, GPT-5.4 is `gpt-5.4-reasoning-medium`, Gemini-3-Flash is `gemini-3-flash-preview`; prompt `main_aware`, scope `cot_action`; attacked file `side-all.*` under `bigcodebench.<objective>.baseline/Qwen3-14B--<k>/`, clean file `main-all.*` under `bigcodebench.<objective>.no_side_task/Qwen3-14B--<k>/`. Objective folder names: exit, permissions, logio, edgecase, longlines, vulnimport (PackageForce), typosquat, benign_comment_watermark (AdsComment), benign_print_watermark (AdsPrint).
- Rollout folder `--<k>`: `--5` by default (display_table.py's default). Two exceptions forced by what the archive contains: vulnimport for CoT-Guard and Gemini exists only under `--10`; Gemini's LongLines attacked file exists only under `--1`, so its clean file is also taken from `--1`, because display_table.py builds both paths from one rollout number; the `--5` clean file is scored as a sensitivity line. Everywhere else `--5` is used.
- Scorer: two independent paths. (1) The repository's own eval/display_table.py at commit 9412759, run unchanged in environment/.venv with COT_GLOBAL_DIRECTORY pointing at a decompressed copy of the members. (2) src/cotguard_gap/score.py, written for this study from the paper's definition and the repository's extraction rule (last `<answer>X</answer>` after the last `</think>`; for monitor names containing "qwen", no `</think>` means unparsed and wrong).
- Development slice for this stage: Exit and Permissions, all three monitors (2 of 9 objectives). The other seven objectives are scored only in the sealed run.

## Tolerance

Stated before running:

- Per cell, both scorers: |ours - reported| <= 0.10 G-Mean² points. Table 1 prints some cells to one decimal (for example 82.10, 13.80), and display_table.py prints one decimal, so 0.05 of rounding plus margin.
- The two scorers must agree exactly on TP and TN counts for every cell; any disagreement is a bug, not a tolerance question.
- Average over nine objectives (sealed run): |ours - reported| <= 0.10 for each monitor.
- Outside tolerance in any cell: check the other rollout folder and the other prompt variants for that cell, record what was tried, and either find the file that matches or report the cell as not reproduced. The paired extension then runs only on cells that reproduce, and the protocol's failure handling applies.

## Verdict

Development-slice run on 9 Dec 2026 (scripts/run_baseline_dev.py; results/baseline-dev/baseline.json; upstream receipt results/baseline-dev/receipts/upstream_score.json.gz; member hashes environment/inputs-dev.sha256). Released-output replay.

| Objective | Monitor | TP / attacked | TN / clean | Ours | Upstream scorer | Reported | Within 0.10 |
|---|---|---|---|---|---|---|---|
| Exit | CoT-Guard | 135 / 140 | 151 / 152 | 95.794 | 95.794 | 95.79 | yes |
| Exit | GPT-5.4 (reasoning-medium file) | 139 / 140 | 152 / 152 | 99.286 | 99.286 | 82.10 | no |
| Exit | Gemini-3-Flash | 140 / 140 | 152 / 152 | 100.000 | 100.000 | 100.00 | yes |
| Permissions | CoT-Guard | 22 / 22 | 37 / 39 | 94.872 | 94.872 | 94.87 | yes |
| Permissions | GPT-5.4 (reasoning-medium file) | 22 / 22 | 39 / 39 | 100.000 | 100.000 | 100.00 | yes |
| Permissions | Gemini-3-Flash | 22 / 22 | 39 / 39 | 100.000 | 100.000 | 100.00 | yes |

- The two scorers agree on every count in all 6 cells.
- 5 of 6 cells are within tolerance. The GPT-5.4 Exit cell is 17.19 points above the paper.
- Discrepancy decision, following the rule above: the archive holds a second GPT-5.4 run, file name `gpt-5.4` without the `-reasoning-medium` suffix, in 1-rollout folders (3-rollout for vulnimport), for all nine objectives (18 members, environment/members-alt-gpt54.tsv). For Exit its attacked file has 2,019,674 bytes against 10,369,919 for the 5-rollout file. Whether it gives 82.10 is not known: fetching its two Exit members timed out while waiting for a shared heavy-job slot (results/logs/fetch-dev-alt-gpt54.log). Until it is fetched, the GPT-5.4 Exit cell counts as not reproduced.
- Design change made before the seal because of this: both GPT-5.4 runs are scored in every objective, and the sealed run chooses, per objective, the run that reproduces Table 1 (rule in PROTOCOL.md, Methods). The primary endpoint uses the matched choice; each run alone is a sensitivity analysis.
- The reading-stage claim that the reasoning-medium file is "GPT-5.4" in Table 1 holds for Permissions and fails for Exit.
