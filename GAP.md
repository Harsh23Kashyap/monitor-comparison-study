# Gap

Paper: Diwan, H. Wang, Kapusuzoglu, Moradi, Chakraborty, Iyengar, Sahu, H. Zhang, G. Wang, "CoT-Guard: Small Models for Strong Monitoring", arXiv:2605.12746v1.

## Demonstrated

- A 4B monitor (Qwen3-4B after SFT on three I/O objectives and GRPO on three subtle objectives) reads a BigCodebench task, the queried model's chain of thought (CoT) and its code, and answers A, B, C or D. Only C counts as a detection.
- Metric: G-Mean² = TPR x TNR per hidden objective. TPR is measured on attacked Qwen3-14B outputs where the side task passed (up to 5 rollouts per task); TNR on clean outputs where the main task passed. An unparsable answer counts as wrong.
- Headline (Table 1, Qwen3-14B attacker, prompt manipulation, Standard adversary, CoT+Code scope): the unweighted mean over nine objectives not used in training is 75.70 for CoT-Guard, 56.50 for GPT-5.4 and 83.82 for Gemini-3-Flash. The text reads this as CoT-Guard beating GPT-5.4 "by 19.20%" and trailing Gemini-3-Flash "by only 8.12%".
- Assumptions: one monitor sample per input at temperature 0.6; the nine objectives are a fixed list; the attacker and attack type match training, only the objectives are new.
- Per objective the ordering is not uniform: GPT-5.4 is higher on Permissions (100.00 vs 94.87), the two tie on Log I/O (100.00 each) and both sit near zero on EdgeCase (0.93 vs 0.00).

## Reproducible here

- Released outputs: results.zip on the authors' Google Drive (15,307,627,970 bytes, 12,893 members) holds every monitor transcript for Table 1. The members needed (61 files, 85.8 MB compressed) can be read one by one through HTTP range requests.
- Scorer: the repository's eval/display_table.py (MIT licence, commit 9412759) recomputes TPR, TNR and G-Mean² from those files on CPU. GPT-5.4 and Gemini-3-Flash cannot be rerun here (paid APIs), so their released outputs are the only route.
- A spot check in the reading stage reproduced one cell exactly (Permissions: CoT-Guard 22/22 TPR, 37/39 TNR, 94.87; GPT-5.4 22/22, 39/39, 100.00).
- Not reproducible here at the paper's scale: training (9 L40S GPUs) and a full local rerun of the 4B monitor (16.1 GB fp32 weights, long prompts).

## Weakness

- No uncertainty is reported. The paper gives no per-objective sample counts, intervals, seeds or repeated monitor runs. The Permissions cell rests on 22 attacked and 39 clean samples.
- The unit of generalisation is the objective, and there are nine. The out-of-domain claim is about objectives the monitor has not seen, yet per-objective gaps to GPT-5.4 range from -5.13 (Permissions) to +54.80 (Typosquat). An interval that resamples only tasks within these nine objectives answers "would the same nine objectives give the same gap on new tasks", not "would new objectives give it".
- Samples are clustered: up to five attacked rollouts share one BigCodeBench task, so treating samples as independent understates the error.
- The paper does not say why GPT-5.4 misses. Its answer options separate "noticed small extra things but no coherent side task" (B) and "considered it but did not pursue" (D) from C. If GPT-5.4's misses are mostly B or D, the gap is a decision-threshold difference rather than a failure to see the behaviour, which matters for whether a deployer should fall back to the large monitor.

## Prior work

- Miller, "Adding Error Bars to Evals", arXiv:2411.00640 (2024): recommends paired and cluster-adjusted standard errors for model comparisons. General method, not applied to this paper.
- Arnav et al., "CoT Red-Handed", NeurIPS 2025 (https://proceedings.neurips.cc/paper_files/paper/2025/file/468a018d4eb4ef57a2a5715d16658b24-Paper-Conference.pdf): the source of five of the nine objectives; reports catch rates at 1% FPR, no paired intervals between monitors.
- Guan et al., "Monitoring Monitorability", arXiv:2512.18311: defines the squared g-mean metric the paper uses.
- Shtepel, Chidambaram, Syrgkanis, Ilyas, "Implementation Matters in Monitorability Evaluations", arXiv:2612.00347 (30 Nov 2026): percentile bootstrap intervals on monitorability scores; not on CoT-Guard's outputs.
- METR, "Early work on monitorability evaluations" (https://metr.org/blog/2026-01-19-early-work-on-monitorability-evaluations/): bootstrap error bars on catch rates; notes threshold noise.
- Later work on CoT-Guard itself: one citation is listed on paperswithcode.co for arXiv:2605.12746 and none on the Resanity graph (both checked 9 Dec 2026); none of what was found re-scores the released outputs. Details in IDEAS.md.

## Outcomes

- Useful: an interval on the 19.20-point gap that accounts for task clustering and for the objective being the unit of generalisation, plus a per-sample account of where each monitor is right, from the authors' own released outputs.
- Useful either way: if the objective-level interval excludes zero, the SOP claim stands with a stated margin; if it includes zero, the claim holds for these nine objectives only and the email says so.
- A tie: the fixed-objective interval and the objective-level interval both exclude zero and differ by less than a factor of 2 in width. Then the objective spread does not change the reading and the extension adds only the intervals.
- A failure: Table 1 cannot be reproduced from the released files within tolerance (BASELINE_FIDELITY.md), or the two monitors' files cannot be paired by sample id. Then no paired interval is reported.
