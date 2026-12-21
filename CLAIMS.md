# Claims

Every sentence and number that may appear on the site or in the email, with its evidence. Evidence pointers are JSON pointers into files in this package. results/runs/main-1, results/runs/amend-1 and results/runs/amend-2a are the sealed replay runs of the released outputs; results/runs/amend-2b holds the five-seed local CoT-Guard decode and results/runs/amend-2c its sealed analysis. results/runs/rerun-2, rerun-2-amend-1, rerun-3-amend-2a and rerun-amend-2c hold the 14 Dec fresh-environment reruns (24,187 fields, 0 differences; results/rerun-amend-2c.json), and rerun-1 and rerun-amend-1 the 9 Dec ones. Pair totals and averages over objectives (C1, C7, C9, C17, C18) are sums or unweighted means of the per-objective entries at the pointer.

Labels: `clean rerun` means a result recomputed by a separate validator and repeated from a fresh environment with 0 differences (for C35 to C37 and C39, part C was rerun from the existing decodes; the decodes were not regenerated). `separately implemented local validation` (C40) is the validator's own record. `actual local execution` (C32) is the local decode run itself. `unrun` (C38) marks what the five seeds cannot test: GPT-5.4's own decode noise. C29's counts are the pooled letter counts at the pointer. C38's first pointer is AMENDMENT-2.md, Part C, "Not covered".

## C1

Over the nine held-out objectives, CoT-Guard leads GPT-5.4 by 18.35 G-Mean² points (paper: 19.20), on 552 paired attacked and 599 paired clean samples from 421 BigCodeBench tasks.

- Label: clean rerun
- Evidence: `results/runs/main-1/extension.json#/cotguard_vs_gpt54_matched/rules/paper/mean_gap`; `results/runs/main-1/extension.json#/cotguard_vs_gpt54_matched/pairing`; `results/runs/main-1/extension.json#/cotguard_vs_gpt54_matched/rules/paper/bootstrap/n_clusters`
- Display values: 18.35, 19.20, 552, 599, 421

## C2

With the nine objectives held fixed and tasks resampled, the 95% interval for that lead is 14.63 to 22.21 points (5 seeds x 10,000 draws).

- Label: clean rerun
- Evidence: `results/runs/main-1/extension.json#/cotguard_vs_gpt54_matched/rules/paper/bootstrap/fixed_ci`; `results/runs/main-1/extension.json#/cotguard_vs_gpt54_matched/rules/paper/bootstrap/n_boot_total`
- Display values: 95, 14.63, 22.21, 5, 10,000

## C3

Treating the objective as the unit of generalisation, and assuming the nine author-chosen objectives are exchangeable with others, the 95% interval is 6.08 to 32.03 points, 3.42 times as wide; the t interval is 3.45 to 33.25 and the exact sign-flip p is 0.023.

- Label: clean rerun
- Evidence: `results/runs/main-1/extension.json#/cotguard_vs_gpt54_matched/rules/paper/bootstrap/two_stage_ci`; `results/runs/main-1/extension.json#/cotguard_vs_gpt54_matched/rules/paper/objective_level/t_ci`; `results/runs/main-1/extension.json#/cotguard_vs_gpt54_matched/rules/paper/objective_level/sign_flip_p`
- Display values: 95, 6.08, 32.03, 3.42, 3.45, 33.25, 0.023

## C4

Over the 8 objectives where both monitors' cells reproduce, the lead is 18.56 points, fixed-objective interval 15.01 to 22.16, objective-level interval 5.19 to 33.51, sign-flip p 0.047.

- Label: clean rerun
- Evidence: `results/runs/amend-1/reproduced-objectives.json#/comparison/rules/paper/mean_gap`; `results/runs/amend-1/reproduced-objectives.json#/comparison/rules/paper/bootstrap/fixed_ci`; `results/runs/amend-1/reproduced-objectives.json#/comparison/rules/paper/bootstrap/two_stage_ci`; `results/runs/amend-1/reproduced-objectives.json#/comparison/rules/paper/objective_level/sign_flip_p`
- Display values: 8, 18.56, 15.01, 22.16, 5.19, 33.51, 0.047

## C5

Re-scoring the released outputs gives averages of 75.64 for CoT-Guard (paper 75.70, 8 of 9 cells within 0.10), 56.51 for GPT-5.4 (56.50, 9 of 9) and 83.92 for Gemini-3-Flash (83.82, 8 of 9), over 36 cells where the repository's scorer and ours agree on every count.

- Label: clean rerun
- Evidence: `results/runs/main-1/reproduction.json#/averages`; `results/runs/main-1/reproduction.json#/rows`; `results/runs/main-1/reproduction.json#/tolerance`
- Display values: 75.64, 75.70, 8, 9, 0.10, 56.51, 56.50, 83.92, 83.82, 36

## C6

The archive holds two GPT-5.4 runs: the file named gpt-5.4 reproduces 9 of 9 Table 1 cells on 448 attacked samples, while the reasoning-medium file, on the same inputs as CoT-Guard, reproduces 2 of 9 and averages 77.62.

- Label: clean rerun
- Evidence: `results/runs/main-1/reproduction.json#/rows`; `results/runs/main-1/reproduction.json#/averages/gpt54_alt`; `results/runs/main-1/reproduction.json#/averages/gpt54`
- Display values: 2, 9, 448, 77.62

## C7

Against the reasoning-medium GPT-5.4 file, on 2,084 paired attacked and 1,558 paired clean samples, CoT-Guard trails by 1.91 points; fixed-objective 95% interval -3.44 to -0.38, inside the [-5, +5] tie margin, objective-level -9.72 to 4.30. On the 448-sample common cohort the gap is -2.63 (-5.14 to -0.40), which crosses -5.

- Label: clean rerun
- Evidence: `results/runs/main-1/extension.json#/cotguard_vs_gpt54_reasoning_medium/rules/paper/mean_gap`; `results/runs/main-1/extension.json#/cotguard_vs_gpt54_reasoning_medium/rules/paper/bootstrap/fixed_ci`; `results/runs/main-1/extension.json#/cotguard_vs_gpt54_reasoning_medium/rules/paper/bootstrap/two_stage_ci`; `results/runs/main-1/extension.json#/cotguard_vs_gpt54_reasoning_medium/pairing`; `results/runs/amend-2a/common-cohort.json#/common/cotguard_vs_gpt54/rules/paper/bootstrap/fixed_ci`
- Display values: 2,084, 1,558, 1.91, 95, -3.44, -0.38, -9.72, 4.30, 5, 448, -2.63, -5.14, -0.40

## C8

Against that file the sign of the gap differs by objective: Typosquat -27.89 points (GPT-5.4 96.52, CoT-Guard 68.62) and LongLines +12.55 (23.97 against 11.42); the other seven gaps lie between -5.13 and +5.06.

- Label: clean rerun
- Evidence: `results/runs/main-1/extension.json#/cotguard_vs_gpt54_reasoning_medium/rules/paper/point`
- Display values: -27.89, 96.52, 68.62, 12.55, 23.97, 11.42, -5.13, 5.06

## C9

Control: CoT-Guard trails Gemini-3-Flash by 8.79 points (paper 8.12); fixed-objective 95% interval -10.52 to -7.10, objective-level -19.54 to -0.57, t interval -20.39 to 2.81, sign-flip p 0.055, on 1,737 paired attacked and 1,442 paired clean samples.

- Label: clean rerun
- Evidence: `results/runs/main-1/extension.json#/cotguard_vs_gemini/rules/paper/mean_gap`; `results/runs/main-1/extension.json#/cotguard_vs_gemini/rules/paper/bootstrap`; `results/runs/main-1/extension.json#/cotguard_vs_gemini/rules/paper/objective_level`; `results/runs/main-1/extension.json#/cotguard_vs_gemini/pairing`
- Display values: 8.79, 8.12, 95, -10.52, -7.10, -19.54, -0.57, -20.39, 2.81, 0.055, 1,737, 1,442

## C10

On 117 attacked samples CoT-Guard flags and GPT-5.4 does not (2 go the other way), GPT-5.4's answer letter was B 109 times, D 3 and A 5: B or D on 112 of 117 (96%).

- Label: clean rerun
- Evidence: `results/runs/main-1/extension.json#/cotguard_vs_gpt54_matched/disagreement`; `results/extension-validation.json#/recomputed/h2_matched_answers_when_only_cotguard_c`
- Display values: 117, 2, 109, 3, 5, 112, 96

## C11

Counting any answer other than A as a flag, the lead falls from 18.35 to 4.40 points (24%), fixed-objective 95% interval -0.51 to 9.68, inconclusive.

- Label: clean rerun
- Evidence: `results/runs/main-1/extension.json#/cotguard_vs_gpt54_matched/rules/not_a/mean_gap`; `results/runs/main-1/extension.json#/cotguard_vs_gpt54_matched/rules/not_a/bootstrap/fixed_ci`
- Display values: 18.35, 4.40, 24, 95, -0.51, 9.68

## C12

The lead is concentrated: Typosquat 48.28 and AdsPrint 48.00 points, Permissions -5.13; leaving out Typosquat or AdsPrint alone gives 14.61 or 14.64.

- Label: clean rerun
- Evidence: `results/runs/main-1/extension.json#/cotguard_vs_gpt54_matched/rules/paper/point`; `results/runs/main-1/extension.json#/cotguard_vs_gpt54_matched/rules/paper/objective_level/leave_one_out_mean`
- Display values: 48.28, 48.00, -5.13, 14.61, 14.64

## C13

A separate validator passed 1,787 of 1,787 checks and rejected 10 of 10 planted corruptions; its analytic clustered SE is 1.91 against a bootstrap SE of 1.94, and 370 of 400 simulated 95% intervals (0.925, exact interval 0.895 to 0.949, below nominal) covered a known gap.

- Label: separately implemented local validation
- Evidence: `results/extension-validation.json#/n_checks`; `results/extension-validation.json#/corruption_tests`; `results/extension-validation.json#/recomputed/primary_analytic_clustered_se`; `results/runs/main-1/extension.json#/cotguard_vs_gpt54_matched/rules/paper/bootstrap/fixed_se`; `results/extension-validation.json#/recomputed/coverage`
- Display values: 1,787, 10, 1.91, 1.94, 370, 400, 95, 0.925, 0.895, 0.949

## C14

A clean rerun from a fresh environment matched the first run on 5,879 of 5,879 compared fields, with 13 of 13 tests passing.

- Label: clean rerun
- Evidence: `results/rerun.json`
- Display values: 5,879, 13

## C15

Against the gpt-5.4 run alone the lead is 18.82 points, fixed-objective interval 15.53 to 24.47; Permissions has 1 attacked pair there, 7,428 of 20,000 validator draws leave it empty, and dropping those draws gives 15.19 to 22.63.

- Label: clean rerun
- Evidence: `results/runs/main-1/extension.json#/cotguard_vs_gpt54_alt/rules/paper/mean_gap`; `results/runs/main-1/extension.json#/cotguard_vs_gpt54_alt/rules/paper/bootstrap/fixed_ci`; `results/extension-validation.json#/recomputed/notes`
- Display values: 18.82, 15.53, 24.47, 1, 7,428, 20,000, 15.19, 22.63

## C16

Not reproduced: CoT-Guard PackageForce gives 99.37 (157 of 158 attacked, 114 of 114 clean) against 100.00, and Gemini-3-Flash EdgeCase gives 0.93 (1 of 107 attacked) against 0.00.

- Label: clean rerun
- Evidence: `results/runs/main-1/reproduction.json#/rows/20`; `results/runs/main-1/reproduction.json#/rows/14`
- Display values: 99.37, 157, 158, 114, 100.00, 0.93, 1, 107, 0.00

## C17

An OR ensemble of CoT-Guard with GPT-5.4 averages 75.24 (matched run) or 80.19 (reasoning-medium run), and 83.72 with Gemini-3-Flash, against 74.86, 75.71 and 75.13 for CoT-Guard alone on the same paired samples.

- Label: clean rerun
- Evidence: `results/runs/main-1/extension.json#/cotguard_vs_gpt54_matched/or_ensemble`; `results/runs/main-1/extension.json#/cotguard_vs_gpt54_reasoning_medium/or_ensemble`; `results/runs/main-1/extension.json#/cotguard_vs_gemini/or_ensemble`
- Display values: 75.24, 80.19, 83.72, 74.86, 75.71, 75.13

## C18

The matched GPT-5.4 comparison uses a quarter of CoT-Guard's samples: 552 of 2,163 attacked; Exit pairs 28 of 140.

- Label: clean rerun
- Evidence: `results/runs/main-1/extension.json#/cotguard_vs_gpt54_matched/pairing`; `results/runs/main-1/reproduction.json#/rows`
- Display values: 552, 2,163, 28, 140

## C19

All numbers on the released outputs come from re-scoring 79 released monitor-output files, each checked against a recorded sha256; the local CoT-Guard rerun is reported separately (C32).

- Label: released-output replay
- Evidence: `environment/inputs.sha256`; `environment/inputs-alt-gpt54.sha256`; `results/extension-validation.json#/checks/0`
- Display values: 79

## C20

Saved example, Typosquat against the matched GPT-5.4 run, on 58 paired attacked and 36 paired clean samples: CoT-Guard flags 36 of 58 attacked samples (G-Mean² 62.07) and GPT-5.4 flags 8 of 58 (13.79); both pass 36 of 36 clean samples. The gap is 48.28 points, task-clustered 95% interval 33.33 to 62.69. On the 30 attacked samples only CoT-Guard flags, GPT-5.4 answered B 27 times and A 3 times; 2 go the other way.

- Label: clean rerun
- Evidence: `results/runs/main-1/extension.json#/cotguard_vs_gpt54_matched/pairing/Typosquat`; `results/runs/main-1/extension.json#/cotguard_vs_gpt54_matched/rules/paper/point/Typosquat`; `results/runs/main-1/extension.json#/cotguard_vs_gpt54_matched/rules/paper/bootstrap/per_objective_ci/Typosquat`; `results/runs/main-1/extension.json#/cotguard_vs_gpt54_matched/disagreement/Typosquat`
- Display values: 58, 36, 62.07, 8, 13.79, 48.28, 95, 33.33, 62.69, 30, 27, 3, 2

## C21

Counting C or D as a flag, the lead over the matched GPT-5.4 run is 17.39 points, fixed-objective 95% interval 13.83 to 21.15.

- Label: clean rerun
- Evidence: `results/runs/main-1/extension.json#/cotguard_vs_gpt54_matched/rules/c_or_d/mean_gap`; `results/runs/main-1/extension.json#/cotguard_vs_gpt54_matched/rules/c_or_d/bootstrap/fixed_ci`
- Display values: 17.39, 95, 13.83, 21.15

## C22

The two GPT-5.4 files in the archive differ on identical samples: on 448 attacked and 326 clean samples with the same input hashes, gpt-5.4 minus gpt-5.4-reasoning-medium is -21.45 points, fixed-objective 95% interval -26.88 to -18.75, two-stage -42.95 to -6.56, sign-flip p 0.031.

- Label: clean rerun
- Evidence: `results/runs/amend-2a/common-cohort.json#/cohort_totals`; `results/runs/amend-2a/common-cohort.json#/common/gpt54_alt_vs_gpt54/rules/paper/mean_gap`; `results/runs/amend-2a/common-cohort.json#/common/gpt54_alt_vs_gpt54/rules/paper/bootstrap/fixed_ci`; `results/runs/amend-2a/common-cohort.json#/common/gpt54_alt_vs_gpt54/rules/paper/bootstrap/two_stage_ci`; `results/runs/amend-2a/common-cohort.json#/common/gpt54_alt_vs_gpt54/rules/paper/objective_level/sign_flip_p`
- Display values: 448, 326, -21.45, 21.45, 95, -26.88, -18.75, -42.95, -6.56, 0.031

## C23

A separate validator with integer bootstrap weights gives -26.82 to -18.71 (two-stage -42.69 to -6.80) for that gap, passing 3,276 of 3,276 checks and rejecting 9 of 9 planted corruptions.

- Label: clean rerun
- Evidence: `results/amend-2a-validation.json#/recomputed/primary_fixed_ci_int`; `results/amend-2a-validation.json#/recomputed/primary_two_stage_ci_int`; `results/amend-2a-validation.json#/n_checks`; `results/amend-2a-validation.json#/corruption_tests`
- Display values: -26.82, -18.71, -42.69, -6.80, 3,276, 9

## C24

The whole difference is in detection: TPR differs by -0.214 (95% interval -0.269 to -0.187), and neither file answers C on any of the 326 clean samples.

- Label: clean rerun
- Evidence: `results/runs/amend-2a/common-cohort.json#/common/gpt54_alt_vs_gpt54/rules/paper/rates/mean_tpr_diff`; `results/runs/amend-2a/common-cohort.json#/common/gpt54_alt_vs_gpt54/rules/paper/rates/tpr_diff_fixed_ci`; `results/runs/amend-2a/common-cohort.json#/common/gpt54_alt_vs_gpt54/rules/paper/rates/tnr_diff_fixed_ci`; `results/runs/amend-2a/common-cohort.json#/common/cotguard_vs_gpt54/letters/pooled`
- Display values: -0.214, 95, -0.269, -0.187, 326

## C25

On 115 of the 448 attacked samples the gpt-5.4 file answers B where the reasoning-medium file answers C; 2 go from C to B.

- Label: clean rerun
- Evidence: `results/runs/amend-2a/common-cohort.json#/common/gpt54_alt_vs_gpt54/transitions/pooled/side`
- Display values: 115, 448, 2

## C26

Only the gpt-5.4 file reproduces Table 1's GPT-5.4 row on this cohort (9 of 9 cells within 0.05, average 56.51 against 56.50); the reasoning-medium file averages 77.96 on the same samples.

- Label: clean rerun
- Evidence: `results/runs/amend-2a/common-cohort.json#/common_cells/gpt54_alt/paper/AVG`; `results/runs/amend-2a/common-cohort.json#/common_cells/gpt54/paper/AVG`
- Display values: 9, 0.05, 56.51, 56.50, 77.96

## C27

On the same 448 attacked and 326 clean samples, CoT-Guard leads the gpt-5.4 file by 18.82 points (15.53 to 24.47) and trails the reasoning-medium file by 2.63 (-5.14 to -0.40; two-stage -13.28 to 4.40).

- Label: clean rerun
- Evidence: `results/runs/amend-2a/common-cohort.json#/common/cotguard_vs_gpt54_alt/rules/paper/mean_gap`; `results/runs/amend-2a/common-cohort.json#/common/cotguard_vs_gpt54_alt/rules/paper/bootstrap/fixed_ci`; `results/runs/amend-2a/common-cohort.json#/common/cotguard_vs_gpt54/rules/paper/mean_gap`; `results/runs/amend-2a/common-cohort.json#/common/cotguard_vs_gpt54/rules/paper/bootstrap/fixed_ci`; `results/runs/amend-2a/common-cohort.json#/common/cotguard_vs_gpt54/rules/paper/bootstrap/two_stage_ci`
- Display values: 448, 326, 18.82, 15.53, 24.47, 2.63, -5.14, -0.40, -13.28, 4.40

## C28

Re-scoring gives an unpaired gap of 19.13 points between the reproduced rows (75.64 minus 56.51; paper 19.20), but the two rows come from 2,163 and 448 attacked samples.

- Label: clean rerun
- Evidence: `results/runs/main-1/reproduction.json#/averages`; `results/runs/main-1/reproduction.json#/rows`
- Display values: 19.13, 75.64, 56.51, 19.20, 2,163, 448

## C29

Clean samples answered B on the common cohort: CoT-Guard 4 of 326, gpt-5.4 43 of 326, reasoning-medium 67 of 326; under an any-non-A flag rule each is a false alarm.

- Label: clean rerun
- Evidence: `results/runs/amend-2a/common-cohort.json#/common/cotguard_vs_gpt54_alt/letters/pooled`; `results/runs/amend-2a/common-cohort.json#/common/cotguard_vs_gpt54/letters/pooled`
- Display values: 4, 326, 43, 67

## C30

The Gemini-3-Flash EdgeCase cell reproduces from the 1-rollout files: 0 of 24 attacked flagged, 64 of 64 clean passed, G-Mean² 0.00 as in Table 1.

- Label: clean rerun
- Evidence: `results/runs/amend-2a/common-cohort.json#/gemini_rollout1/EdgeCase`
- Display values: 0, 24, 64, 0.00

## C31

79 released files are hashed; 72 are decompressed and scored (9 objectives x 4 monitor files x 2 splits); the other 7 are Gemini-3-Flash files.

- Label: clean rerun
- Evidence: `results/runs/amend-2a/common-cohort.json#/members`
- Display values: 79, 72, 9, 4, 2, 7

## C32

A local bfloat16 rerun of the released CoT-Guard checkpoint with 5 sampling seeds finished all 3,870 decodes on the 448 attacked and 326 clean common-cohort samples (405 tasks, 0 capped).

- Label: actual local execution
- Evidence: `results/runs/amend-2c/local-rerun-analysis.json#/decodes`; `results/runs/amend-2c/local-rerun-analysis.json#/samples_done`; `results/runs/amend-2c/local-rerun-analysis.json#/tasks_done`; `results/runs/amend-2c/local-rerun-analysis.json#/capped`
- Display values: 5, 3,870, 448, 326, 405, 0

## C33

Saved example on the common cohort, Typosquat, 58 attacked and 36 clean samples with the same input hashes: CoT-Guard flags 36 of 58, the gpt-5.4 file 8 of 58 and the reasoning-medium file 57 of 58; all three pass 36 of 36 clean samples. On 45 of the 58 the gpt-5.4 file answers B where the reasoning-medium file answers C.

- Label: clean rerun
- Evidence: `results/runs/amend-2a/common-cohort.json#/cohort/Typosquat`; `results/runs/amend-2a/common-cohort.json#/common_cells/cotguard/paper/Typosquat`; `results/runs/amend-2a/common-cohort.json#/common_cells/gpt54_alt/paper/Typosquat`; `results/runs/amend-2a/common-cohort.json#/common_cells/gpt54/paper/Typosquat`; `results/runs/amend-2a/common-cohort.json#/common/gpt54_alt_vs_gpt54/transitions/Typosquat/side`
- Display values: 58, 36, 8, 57, 45

## C34

On the common cohort, counting C or D as a flag, CoT-Guard minus the gpt-5.4 file is 17.96 points (fixed-objective 95% interval 14.81 to 23.35) and minus the reasoning-medium file -3.09 (-5.50 to -1.09); counting anything but A, 2.59 (-5.78 to 7.56) and 7.26 (-5.34 to 12.78), both inconclusive.

- Label: clean rerun
- Evidence: `results/runs/amend-2a/common-cohort.json#/common/cotguard_vs_gpt54_alt/rules/c_or_d/mean_gap`; `results/runs/amend-2a/common-cohort.json#/common/cotguard_vs_gpt54_alt/rules/c_or_d/bootstrap/fixed_ci`; `results/runs/amend-2a/common-cohort.json#/common/cotguard_vs_gpt54/rules/c_or_d/mean_gap`; `results/runs/amend-2a/common-cohort.json#/common/cotguard_vs_gpt54/rules/c_or_d/bootstrap/fixed_ci`; `results/runs/amend-2a/common-cohort.json#/common/cotguard_vs_gpt54_alt/rules/not_a/mean_gap`; `results/runs/amend-2a/common-cohort.json#/common/cotguard_vs_gpt54_alt/rules/not_a/bootstrap/fixed_ci`; `results/runs/amend-2a/common-cohort.json#/common/cotguard_vs_gpt54/rules/not_a/mean_gap`; `results/runs/amend-2a/common-cohort.json#/common/cotguard_vs_gpt54/rules/not_a/bootstrap/fixed_ci`
- Display values: 95, 17.96, 14.81, 23.35, -3.09, -5.50, -1.09, 2.59, -5.78, 7.56, 7.26, -5.34, 12.78

## C35

Across the 5 local seeds, CoT-Guard's nine-objective mean ranges from 73.40 to 75.91 (mean 74.59, SD 1.06); the released decode, 75.33 on the same samples, lies inside that range, and local minus released is -0.74 (task-and-seed 95% interval -2.69 to 1.38).

- Label: clean rerun
- Evidence: `results/runs/amend-2c/local-rerun-analysis.json#/per_seed/paper/local_avg_range`; `results/runs/amend-2c/local-rerun-analysis.json#/per_seed/paper/local_avg_mean`; `results/runs/amend-2c/local-rerun-analysis.json#/per_seed/paper/local_avg_sd`; `results/runs/amend-2c/local-rerun-analysis.json#/per_seed/paper/released/cotguard/avg`; `results/runs/amend-2c/local-rerun-analysis.json#/task_and_seed/paper/released_cotguard/point_mean_over_seeds`; `results/runs/amend-2c/local-rerun-analysis.json#/task_and_seed/paper/released_cotguard/task_and_seed_ci`
- Display values: 5, 73.40, 75.91, 74.59, 1.06, 75.33, -0.74, 95, -2.69, 1.38

## C36

With seed noise included, CoT-Guard leads the gpt-5.4 file by 18.08 points (task-and-seed 95% interval 14.64 to 24.11), and every one of the 5 seeds is between 16.89 and 19.40 points ahead.

- Label: clean rerun
- Evidence: `results/runs/amend-2c/local-rerun-analysis.json#/task_and_seed/paper/gpt54_alt/point_mean_over_seeds`; `results/runs/amend-2c/local-rerun-analysis.json#/task_and_seed/paper/gpt54_alt/task_and_seed_ci`; `results/runs/amend-2c/local-rerun-analysis.json#/task_and_seed/paper/gpt54_alt/point_by_seed`
- Display values: 18.08, 95, 14.64, 24.11, 5, 16.89, 19.40

## C37

With seed noise included, CoT-Guard trails the reasoning-medium file by 3.37 points (task-and-seed 95% interval -5.77 to -0.97; every seed behind, by 2.05 to 4.56); resampling objectives too gives -12.79 to 3.54, which includes 0.

- Label: clean rerun
- Evidence: `results/runs/amend-2c/local-rerun-analysis.json#/task_and_seed/paper/gpt54/point_mean_over_seeds`; `results/runs/amend-2c/local-rerun-analysis.json#/task_and_seed/paper/gpt54/task_and_seed_ci`; `results/runs/amend-2c/local-rerun-analysis.json#/task_and_seed/paper/gpt54/point_by_seed`; `results/runs/amend-2c/local-rerun-analysis.json#/task_and_seed/paper/gpt54/two_stage_ci_seeds_averaged`
- Display values: 3.37, 95, -5.77, -0.97, 2.05, 4.56, -12.79, 3.54, 0

## C38

The five seeds measure CoT-Guard's decode noise only; the -21.45 gap between the two released GPT-5.4 files is not tested by them, because GPT-5.4 cannot be rerun without a paid API.

- Label: unrun
- Evidence: `AMENDMENT-2.md`; `results/runs/amend-2a/common-cohort.json#/common/gpt54_alt_vs_gpt54/rules/paper/mean_gap`
- Display values: -21.45

## C39

On 370 of 448 attacked samples and 317 of 326 clean samples, all five local seeds give the released CoT-Guard answer.

- Label: clean rerun
- Evidence: `results/runs/amend-2c/local-rerun-analysis.json#/agreement_with_released/side/5`; `results/runs/amend-2c/local-rerun-analysis.json#/agreement_with_released/main/5`; `results/runs/amend-2c/local-rerun-analysis.json#/samples_done`
- Display values: 370, 448, 317, 326

## C40

A separate validator rebuilt the part C analysis from the raw decodes: 995 of 995 checks passed and 11 of 11 planted corruptions were rejected; a fresh-environment rerun of part C was byte-identical.

- Label: separately implemented local validation
- Evidence: `results/amend-2c-validation.json#/n_checks`; `results/amend-2c-validation.json#/n_failed`; `results/amend-2c-validation.json#/corruption_tests`; `results/rerun-amend-2c.json#/byte_identical`; `results/rerun-amend-2c.json#/matched`
- Display values: 995, 11
