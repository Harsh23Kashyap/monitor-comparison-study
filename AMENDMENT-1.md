# Amendment 1

Written on 9 Dec 2026 after the sealed run `results/runs/main-1` finished and before the run below. No sealed file is changed; the sealed modules are imported as they are.

## Why

1. PROTOCOL.md, Primary endpoint: "If any CoT-Guard or GPT-5.4 cell is not reproduced, the endpoint is labelled with the count of reproduced objectives, and the same statistics over the reproduced objectives only are reported beside it." In main-1 the CoT-Guard PackageForce cell is 99.367 (157 of 158 attacked, 114 of 114 clean) against 100.00 in Table 1, outside the 0.10 tolerance. scripts/run_extension.py computes the nine-objective statistics only, so the reproduced-objectives statistics are missing.
2. main-1 printed numpy RuntimeWarnings ("divide by zero", "overflow", "invalid value encountered in matmul") from the float matrix product in `stats.joint_bootstrap`. Weights and counts are small non-negative integers, so the product should be exact. The warnings could be spurious flags from the BLAS library or a real defect; this amendment checks which.

## Fidelity follow-up for CoT-Guard PackageForce (BASELINE_FIDELITY.md, Tolerance)

- Other rollout folders: the archive listing (12,893 members) holds the standard-prompt, CoT+Code CoT-Guard PackageForce files only under `Qwen3-14B--10`. Under `Qwen3-14B--5` there are only `binary`, `likert` and `scalar` prompt variants, which are different prompts from Table 1's.
- Those variants are not in the sealed member lists and are not fetched. The cell stays "not reproduced".
- Observation, not a test: on the 48 attacked and 37 clean samples that pair with the 3-rollout `gpt-5.4` run, CoT-Guard scores 100.00 (main-1, matched comparison, PackageForce gap 16.67 = 100.00 minus 83.33). Table 1 may have been computed on that subset. This is an inference from one matching number.

## What is run

`scripts/run_amendment_1.py --run-id amend-1`, a new run directory. It checks the seal and the 79 input hashes, then runs two parts, each as one subprocess with a gzip receipt:

- A. `analysis.compare` (sealed) for CoT-Guard against matched GPT-5.4 on the objectives where both cells reproduce (expected: the eight other than PackageForce), all three flag rules, the same 5 seeds x 10,000 draws.
- B. For the primary comparison (nine objectives, matched GPT-5.4, paper rule), each seed's joint bootstrap draws are recomputed with integer weights and integer counts from the same random generator state and compared with the float draws: positions of empty-objective draws (NaN), largest absolute difference, and the pooled fixed-objective and two-stage intervals, also against the values in main-1/extension.json.

## Decision rule, fixed now

- B passes if the NaN positions are identical and every interval bound matches main-1 within 1e-9 points (the protocol's rerun tolerance). If it fails, main-1's bootstrap intervals are reported as defective and the integer intervals replace them in a further amendment.
- A is reported beside the primary endpoint and does not change the verdict rule.

## Result

Run `amend-1`, 9 Dec 2026, 08:14:45 to 08:15:02 (+0530), exit 0, 2 receipts; inputs verified (79 members).

- B, bootstrap check: passes. In all 5 seeds the integer and float draws are identical (largest absolute difference 0.0) and the empty-objective draws sit in the same places (1, 3, 1, 3 and 1 of 90,000 objective draws per seed). Pooled intervals from integer arithmetic equal main-1's exactly: fixed-objective 14.634 to 22.212, two-stage 6.082 to 32.031. The matmul warnings in main-1 were spurious floating-point flags; main-1's intervals stand.
- A, reproduced objectives only (8 of 9; PackageForce excluded), CoT-Guard minus matched GPT-5.4, paper rule: mean gap 18.56 points; fixed-objective 95% interval 15.01 to 22.16; two-stage 95% interval 5.19 to 33.51 (width ratio 3.96); t interval 1.25 to 35.87; exact sign-flip p 0.047 (over 256 sign patterns). Under C-or-D: 18.00 (fixed 14.49 to 21.51; two-stage 4.56 to 33.09; sign-flip p 0.063). Under any-non-A: 3.60 (fixed -1.78 to 9.30; two-stage -17.47 to 24.98).
