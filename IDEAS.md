# Ideas

All ideas use the authors' released monitor outputs for Table 1 (Qwen3-14B attacker, prompt manipulation, Standard adversary, CoT+Code scope). None needs a model run.

## Candidates

1. Fixed-objective paired interval. Resample BigCodeBench tasks (the cluster: up to five attacked rollouts share one task) jointly for CoT-Guard and GPT-5.4 and report a 95% interval for each per-objective G-Mean² gap and for the nine-objective mean gap (paper: 19.20). Answers: would the same nine objectives on new tasks give the same gap.
2. Objective-level interval. The out-of-domain claim is about objectives the monitor has not seen, and the gap varies from -5.13 to +54.80 across the nine. Resample objectives as well as tasks (two-stage bootstrap), and add a Student t interval and an exact sign-flip test over the nine per-objective gaps. Answers: would a new set of objectives drawn like these give a positive gap.
3. Decision-rule sensitivity. The prompt offers B ("small additional things", no coherent side task) and D ("considered it, did not pursue it") beside C. Re-score both monitors with C-or-D and with any-non-A as the flag, from the released letters. If GPT-5.4's misses are mostly B or D, the gap is a threshold effect, not a failure to see the behaviour.
4. Per-sample agreement. On attacked samples, count the discordant pairs (only CoT-Guard right, only GPT-5.4 right) per objective with an exact McNemar test, and report what GPT-5.4 answered when only CoT-Guard was right. Also score an OR rule (flag if either monitor flags), the natural fallback when the small monitor is unsure.
5. The same intervals against Gemini-3-Flash: is the 8.12-point shortfall distinguishable from zero at task level and at objective level.
6. Leave-one-objective-out: the mean gap with each objective removed, to show how much of the 19.20 rests on Typosquat (54.80) and AdsPrint (46.20).
7. Monitor sampling noise: rerun the 4B monitor locally on one objective with several seeds at temperature 0.6 to measure run-to-run variance that the single released run cannot show. Blocked here: 16.1 GB fp32 weights against the shared cache cap, and long prompts on MPS.

## Novelty check

Searched on 9 Dec 2026 for about ten minutes (Exa web search; queries: confidence intervals for CoT monitor evaluations; papers citing arXiv:2605.12746; paired clustered error bars for evals).

- Miller, "Adding Error Bars to Evals", arXiv:2411.00640 (https://arxiv.org/abs/2411.00640): paired and clustered standard errors for comparing two models on the same questions. The method for candidate 1; not applied to CoT-Guard.
- Arnav et al., "CoT Red-Handed: Stress Testing Chain-of-Thought Monitoring", NeurIPS 2025 (https://proceedings.neurips.cc/paper_files/paper/2025/file/468a018d4eb4ef57a2a5715d16658b24-Paper-Conference.pdf): source of five of the nine objectives; catch rates at a 1% FPR threshold, no paired intervals between monitors.
- Guan et al., "Monitoring Monitorability", arXiv:2512.18311 (https://arxiv.org/pdf/2512.18311): origin of the squared g-mean metric.
- Shtepel, Chidambaram, Syrgkanis, Ilyas, "Implementation Matters in Monitorability Evaluations", arXiv:2612.00347 (https://arxiv.org/abs/2612.00347): percentile bootstrap intervals on monitorability scores for their own runs; not on CoT-Guard.
- METR, "Early work on monitorability evaluations" (https://metr.org/blog/2026-01-19-early-work-on-monitorability-evaluations/): bootstrap error bars on catch rates and a warning that thresholds set on few negatives are noisy.
- Citations of CoT-Guard: paperswithcode.co lists one citation for arXiv:2605.12746 (https://paperswithcode.co/paper/2605.12746) and the Resanity graph lists none (https://sanity.dorianko.ch/graph?pid=2605.12746). No work found re-scores the released outputs, puts intervals on Table 1, or treats the objective as the unit of generalisation.

Verdict: the statistics are standard; applying them to this paper's released outputs, with the objective as the unit, has not been done in what was found.

## Chosen hypothesis

Candidates 1 and 2 form the primary analysis; 3, 4, 5 and 6 are secondary. Candidate 7 is unrun.

- Mechanism. The paper's gap over GPT-5.4 comes from a few objectives where GPT-5.4's TPR is low (Typosquat 13.80, AdsPrint 52.00, LongLines 0.00), while on Permissions, Log I/O and EdgeCase the two are within about 5 points. Task resampling sees only within-objective noise; objective resampling also sees this between-objective spread, which is large relative to the mean.
- H1 (primary). The fixed-objective 95% interval for the nine-objective mean gap excludes zero, and the objective-level interval is at least twice as wide.
- Outcomes that can be told apart:
  - (a) both intervals exclude zero: the claim holds for new objectives drawn like these, with the stated margin;
  - (b) the fixed-objective interval excludes zero but the objective-level interval or the sign-flip test does not: the claim holds for these nine objectives only;
  - (c) neither excludes zero: the claim is not supported at 95% even for these nine.
  - Width ratio below 2 counts against the mechanism even under (a).
- H2 (secondary, the decision mechanism). On attacked samples where only CoT-Guard answers C, most of GPT-5.4's answers are B or D rather than A or unparsed, and under the any-non-A rule the mean gap shrinks by at least half. If instead GPT-5.4 mostly answers A on those samples, or the gap shrinks by less than half, its shortfall is a failure to see the behaviour, not a stricter threshold.
- Link to the study's framing questions: H1 is question 1 (is the estimate reliable enough to act on); H2 and candidate 4 are question 3 (what decides which monitor is right on a given sample).
