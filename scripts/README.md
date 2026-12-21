# scripts

Run from the package folder with `environment/.venv/bin/python`.

- fetch_members.py: reads the members listed in environment/members.tsv out of the released results archive by HTTP range requests and writes their sha256 to environment/inputs.sha256 (slow; about an hour at the speeds seen on 9 Dec 2026).
- run_baseline_dev.py: the development-slice baseline (Exit, Permissions).
- power_check_dev.py: the power check on the development slice.
- run_extension.py `--run-id <id>`: the sealed run (Table 1 replay and the paired gap analysis); refuses to start if the seal does not match or the run folder exists.
- run_amendment_1.py `--run-id <id>`: AMENDMENT-1.md, the 8-objective reading and the integer bootstrap recheck.
- upstream_score.py: scores cells with the CoT-Guard repository's own functions, used as the second scorer.
- run_amendment_2.py `--stage a --run-id <id>`: AMENDMENT-2.md part A, the three monitors on the common hash-identical cohort (transitions, TPR and TNR under each flag rule, the three comparisons); `--stage c --run-id <id> --decode-run amend-2b` analyses the local rerun. Needs the toolkit on PYTHONPATH (`PYTHONPATH=../../toolkit`), because it checks the seals.
- fetch_cotguard_model.py and fetch_cotguard_model_a3.py (resumable, AMENDMENT-3.md): download the CoT-Guard 4B checkpoint at a pinned Hugging Face commit into the shared cache and check every sha256 (16.1 GB, float32).
- convert_bf16.py: writes the bfloat16 copy one shard at a time (peak about 8 GB); check_bf16_a3.py checks it bit for bit against round-to-nearest-even (AMENDMENT-3.md).
- local_cotguard.py `--run-id <id> [--resume]`: AMENDMENT-2.md part B, the bfloat16 MLX rerun of CoT-Guard with 5 sealed seeds on the common cohort. Run it with environment/mlx/.venv/bin/python through `prt heavy` with `PRT_HEAVY_GB=16`; it resumes from the last complete sample.
