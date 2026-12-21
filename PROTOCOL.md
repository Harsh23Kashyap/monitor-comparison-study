# Protocol

## Status at registration

UNRUN; locally frozen. Registered on 9 Dec 2026 by sealing this file, the runner, its library, the tests and the lockfile with `python3 -m prt seal` (results/freeze.json). Before the seal only the development slice (Exit, Permissions) was scored at sample level; see results/exposure-ledger.md.

## Question

Table 1 of arXiv:2605.12746v1 (Qwen3-14B attacker, prompt manipulation, Standard adversary, CoT+Code scope) reports that CoT-Guard 4B beats GPT-5.4 by 19.20 G-Mean² points on average over nine objectives not used in training. How much of that lead survives sampling error, (i) when BigCodeBench tasks are resampled with the nine objectives held fixed, and (ii) when the objective itself is treated as the unit the out-of-domain claim generalises over? And on the samples where the two monitors disagree, what does GPT-5.4 answer?

## Hypothesis

- H1 (primary). The fixed-objective 95% interval for the nine-objective mean gap (CoT-Guard minus GPT-5.4) has a lower bound above 0, and the objective-level 95% interval is at least twice as wide as the fixed-objective one.
- H2 (secondary). On attacked samples where CoT-Guard answers C and GPT-5.4 does not, at least half of GPT-5.4's answers are B or D; and under the any-non-A flag rule the nine-objective mean gap is at most half of its value under the paper's rule.
- Mechanism behind both: the lead is concentrated in a few objectives (Typosquat, AdsPrint, LongLines in the published cells), so between-objective spread is large next to within-objective task noise; and GPT-5.4 may see the extra behaviour but file it under B ("small additional things") rather than C.

## Data

- The authors' released monitor outputs, results.zip on Google Drive (id 1LIALLWzi2dZsdDwu3ehNlj852LNBmeuJ, 15,307,627,970 bytes). 79 members are used: 61 in environment/members.tsv (three monitors) and 18 in environment/members-alt-gpt54.tsv (a second GPT-5.4 run, file name `gpt-5.4`). Both lists are sealed. scripts/fetch_members.py reads them through HTTP range requests and writes the sha256 of each decompressed member to environment/inputs.sha256 and environment/inputs-alt-gpt54.sha256; the runner refuses to start unless every member matches. At the seal only the 14 development-slice members were fetched (environment/inputs-dev.sha256).
- Monitors and files: see BASELINE_FIDELITY.md, section Ours (file mapping, rollout folders, the Gemini LongLines rule). The same mapping is coded in src/cotguard_gap/data.py.
- Upstream scorer: github.com/nirav0999/CoT-Guard at 94127592407a5d7f70c075d2c85639ffd69a2430 (MIT), used read-only.
- No licence is attached to the released outputs, so only counts and statistics are published; raw transcripts stay in the cache.

## Evaluation cohort

- Rule, fixed now: for each of the nine Table 1 objectives and each monitor pair, every attacked sample (side-all file) and every clean sample (main-all file) whose key (task id without the monitor-sample suffix) appears in both monitors' files and whose monitored input (attacker CoT plus code) hashes identically. Samples present for one monitor only are counted and reported, not used in paired statistics.
- Expected exception: PackageForce, where CoT-Guard's file comes from a 10-rollout folder and GPT-5.4's from a 5-rollout folder; the paired set is their intersection.
- Development slice used before the seal: Exit and Permissions, all three monitors. They stay in the nine-objective cohort; the exposure is recorded.

## Methods

1. Replay: score all 36 cells (9 objectives x 4 monitor files: CoT-Guard, GPT-5.4 reasoning-medium, GPT-5.4 `gpt-5.4`, Gemini-3-Flash) with the repository's own functions (scripts/upstream_score.py calling eval/display_table.py's compute_tpr and compute_tnr) and with src/cotguard_gap/score.py. Compare to Table 1 under the tolerance in BASELINE_FIDELITY.md.
2. GPT-5.4 source, per objective (rule fixed before any held-out cell is scored): use the reasoning-medium run if its cell is within tolerance of Table 1; otherwise the `gpt-5.4` run if its cell is; otherwise the reasoning-medium run, with the cell marked not reproduced. This is "matched GPT-5.4".
3. Pairing: align CoT-Guard with matched GPT-5.4, with each GPT-5.4 run alone, and with Gemini-3-Flash, per the cohort rule.
4. Joint task-cluster bootstrap: resample BigCodeBench task ids with replacement from the union of tasks across the nine objectives; every attacked and clean sample of a drawn task enters with that multiplicity, for both monitors at once. A task that appears under two objectives moves in both. Per draw: per-objective G-Mean² for each monitor, the per-objective gap, and the mean over objectives.
5. Two-stage bootstrap: for each joint draw, resample the nine objectives with replacement and average the drawn objectives' gaps from that draw.
6. Objective-level checks on the nine observed paired gaps: Student t interval with 8 degrees of freedom and an exact two-sided sign-flip test over all 512 sign patterns.
7. Flag rules: the paper's (C only), C-or-D, and any-non-A. Unparsed answers count as wrong under every rule.
8. Disagreement: per objective, attacked samples where exactly one monitor answers C, with the other monitor's answer tallied; exact McNemar tests on attacked and on clean samples; an OR ensemble (flag if either monitor answers C).
9. Leave-one-objective-out means of the gap.

## Control

- GPT-5.4 (reasoning medium) is the comparator named in the SOP sentence and the paper's text, run by the authors on byte-identical inputs with the same prompt.
- Gemini-3-Flash is the strongest equally informed monitor in Table 1 (same inputs, same prompt, not told the objective) and gets the same analysis.
- Null check inside the tests: two identical monitors give a gap of exactly 0 in every bootstrap draw (tests/test_core.py).

## Primary endpoint

The mean over the nine objectives of the paired per-objective gap, G-Mean²(CoT-Guard) minus G-Mean²(matched GPT-5.4), in points, under the paper's flag rule, reported with:

- the fixed-objective 95% percentile interval from the joint task-cluster bootstrap (step 4), and
- the objective-level 95% percentile interval from the two-stage bootstrap (step 5), with the t interval and the sign-flip p as pre-declared checks.

If any CoT-Guard or GPT-5.4 cell is not reproduced, the endpoint is labelled with the count of reproduced objectives, and the same statistics over the reproduced objectives only are reported beside it.

Numerical target for H1: fixed-objective lower bound > 0, and objective-level width / fixed-objective width >= 2.

Generalisation verdict, fixed now: (a) supported for new objectives if the two-stage lower bound > 0, the t-interval lower bound > 0 and sign-flip p < 0.05; (b) supported for these nine objectives only if the fixed-objective lower bound > 0 but (a) fails; (c) not supported if the fixed-objective interval includes 0.

## Analysis plan

- Independent unit: the BigCodeBench task (cluster) for steps 4 and 8; the objective for steps 5 and 6. Attacked rollouts of one task are never treated as independent.
- Bootstrap: 5 seeds (20261209 to 20261213) x 10,000 draws = 50,000 pooled draws; intervals are percentiles of the pooled draws; each seed's bounds are reported, and the largest seed-to-seed difference in a bound is the Monte Carlo error.
- Minimum detectable effect and sample size: see "Discriminating power" below (results/power-check-dev.json).
- Discordant-pair floor: an objective's McNemar test is reported as informative only with at least 10 discordant pairs; below that it is listed as "too few discordant pairs".
- Equivalence margin for a tie between monitors: a 95% interval inside [-5, +5] points counts as a tie; an interval that includes 0 and extends past either margin is inconclusive, not a tie.
- Inconclusive: any primary interval that includes 0 and is wider than 10 points.
- No multiplicity correction is applied to the primary endpoint (one test); per-objective intervals and McNemar p values are descriptive.

## Discriminating power

Checked before the seal (scripts/power_check_dev.py, 5 seeds x 10,000 draws, development slice with the reasoning-medium GPT-5.4 run; between-objective spread from the published Table 1 cells only).

- Pairing works: Exit 140 of 140 attacked and 152 of 152 clean samples pair between CoT-Guard and GPT-5.4 with identical inputs; Permissions 22 of 22 and 39 of 39; 0 input mismatches.
- Task-level noise: per-objective gap SE 1.51 points (Exit, 140 attacked samples) and 3.52 (Permissions, 22). Projected SE of the nine-objective mean with objectives fixed: 0.90 points, so the fixed-objective design detects a mean gap of about 2.5 points at 80% power (two-sided 5%), far below the paper's 19.20.
- Objective-level noise: the nine published gaps have SD 20.48, SE 6.83; t interval from published cells 3.45 to 34.94; exact sign-flip p 0.023. Minimum detectable mean gap at 80% power with 9 objectives: 21.81 points. The paper's 19.20 is below that, so this arm has under 80% power; outcome (b) is a real possibility, and the design can tell (a) from (b).
- Ordering: on the development slice the reasoning-medium run reverses the paper's Exit ordering (paired gap -3.49, 95% interval -6.73 to -0.77, against +13.69 in the paper). The design was changed for this before the seal: both GPT-5.4 runs are scored and matched per objective (Methods, step 2). Without that rule the replay could not show the paper's ordering on Exit.
- CoT-Guard minus Gemini-3-Flash from published cells: mean -8.12, t interval -18.97 to 2.73, sign-flip p 0.078; objective-level MDE 15.03 points.

## Secondary measures

- Per-objective gaps with 95% fixed-objective intervals.
- H2: answer tallies on CoT-Guard-only detections; the mean gap and its intervals under C-or-D and any-non-A, with TPR and TNR for each monitor.
- McNemar counts and p values per objective; OR-ensemble G-Mean² per objective and averaged.
- CoT-Guard minus Gemini-3-Flash: everything above (paper: -8.12).
- Leave-one-objective-out means.
- Pairing coverage per objective (pairs used, unpaired, input-hash mismatches).
- Gemini LongLines sensitivity: clean file from the 5-rollout folder instead of the 1-rollout folder.
- The primary endpoint recomputed with each GPT-5.4 run alone.

## Costs

CPU only, no API calls, no model weights. Fetching the 79 members: about 91 MB compressed through range requests; Drive served 13 to 40 KB/s on 9 Dec, so one to two hours. Scoring and 50,000 bootstrap draws per comparison and rule: minutes on one core. Disk: about 90 MB compressed in the shared cache plus 541 MB decompressed while the upstream scorer runs.

## Rerun tolerance

The analysis is deterministic given the seeds. A clean rerun must reproduce every TP, TN and pair count exactly and every reported statistic to within 1e-9; any larger difference is a defect to be explained in an amendment.

## Failure handling

- A Table 1 cell outside tolerance: follow BASELINE_FIDELITY.md (check other rollout folders and prompt variants, record what was tried). The primary endpoint is then computed on the objectives that reproduce and labelled with the count, for example "over 8 of 9 objectives".
- Pairing that drops more than 5% of either sample set in an objective: reported; the paired analysis uses the intersection and the unpaired G-Mean² is reported beside it.
- An objective with no paired samples: excluded from the paired analysis and named.
- A crashed or interrupted run keeps its directory and log; the next attempt uses a new --run-id. Changes to sealed files go into AMENDMENT-<n>.md with a new seal label.

## Validation scope

- Built in: two scorers (upstream functions and this study's code) must agree on every count.
- Planned for the validation stage: an analytic paired, clustered standard error (Miller 2024, Eq. 8) on the TPR and TNR differences as an independent check on the bootstrap's spread, and a simulated dataset with a known gap to check interval coverage.
- Not covered: whether the released outputs are the ones behind the paper's every cell beyond the numerical match, and the monitors' own sampling noise (one released run per input).

## Unrun

- Fetching the 63 members not yet in the cache (45 of the 61 in the three-monitor list, all 18 of the second GPT-5.4 run), which must finish before the sealed run:
  `cd <workspace>/toolkit && python3 -m prt heavy -- python3 ./scripts/fetch_members.py`
  `cd <workspace>/toolkit && python3 -m prt heavy -- python3 ./scripts/fetch_members.py --list ./environment/members-alt-gpt54.tsv --out ./environment/inputs-alt-gpt54.sha256`
- The sealed run itself:
  `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py --run-id main-1`

- Local rerun of the 4B monitor with several seeds (16.1 GB fp32 weights; long prompts on MPS).
- Reruns of GPT-5.4 and Gemini-3-Flash (paid APIs).
- Other settings: Code scope, Monitor Notice, Stealth and Dependency adversaries, code manipulation (Table 2), GPT-5 as attacker (Tables 6 and 7).
- Training (SFT and GRPO).
