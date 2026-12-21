# Amendment 2

Written on 10 Dec 2026, in the fix round after the first delivery, before any run below. No sealed file is changed; the sealed modules are imported as they are. Sealed with `python3 -m prt seal` under the label `amendment-2` (results/freeze-amend-2.json). Every earlier run directory and record stays as it is; the runs below use new run ids.

## Why

1. The two-run contrast in the first delivery (CoT-Guard ahead of the `gpt-5.4` file by 18.82 points, behind the `gpt-5.4-reasoning-medium` file by 1.91) changes the GPT-5.4 file and the paired sample set at the same time: 448 attacked and 326 clean pairs against 2,084 and 1,558. The run and the sample set have to be separated.
2. The 5 bootstrap seeds in PROTOCOL.md are resampling streams over one released decode per input. CoT-Guard is sampled at temperature 0.6, so every interval so far is conditional on that one decode. CoT-Guard's weights are public and a 4B model runs on this laptop in bfloat16, so its decode noise can be measured.
3. PROTOCOL.md, Secondary measures, promises TPR and TNR for each monitor under each flag rule; the first delivery reported G-Mean² only.
4. Corrections to sealed text, stated here because sealed files are not edited:
   - PROTOCOL.md, Control: "GPT-5.4 (reasoning medium) is the comparator named in the SOP sentence and the paper's text". Wrong. The SOP sentence and the paper (sections/6_experiment.tex, Baselines: "Large monitors (e.g., Qwen3-32B, GPT-5.4, and Gemini-3-Flash)"; every table row reads "GPT-5.4") name GPT-5.4 with no reasoning setting. "reasoning-medium" appears only in one released file name.
   - File counts: the runner hashes 79 members (61 in environment/members.tsv, 18 in members-alt-gpt54.tsv). The replay decompresses 72 of them: 9 objectives x 4 monitor files x 2 splits. The other 7 are Gemini-3-Flash files: the 5-rollout LongLines clean file, read compressed for the sensitivity line, and the 1-rollout attacked and clean files for Exit, Log I/O and EdgeCase, fetched for the BASELINE_FIDELITY.md folder check and not scored in main-1. Part A scores those six for the first time and recomputes the counts from the manifests.
5. BASELINE_FIDELITY.md, Tolerance, asks for the other rollout folder of a cell outside tolerance. For Gemini EdgeCase (0.935 against 0.00) the 1-rollout files were fetched but never scored. The prompt-variant listing needs the archive's central directory again (the listing file was not kept) and is not part of this amendment.

## Exposure before this seal

- Known from the first delivery: every number in results/runs/main-1 and amend-1. Among them, CoT-Guard against the `gpt-5.4` file on its 448 attacked and 326 clean samples (+18.82, fixed-objective 15.53 to 24.47): that sample set is the common cohort below, because every `gpt-5.4` sample pairs with identical input in the other two files.
- Not known: the `gpt-5.4` against `gpt-5.4-reasoning-medium` comparison and CoT-Guard against `gpt-5.4-reasoning-medium` on the common cohort; any local decode.
- Cohort sizes were counted before writing this (448 attacked, 326 clean, 0 input mismatches). The part A code was run once to check it completes, with its output sent to /dev/null and not read. The decode loop was tested only on a small unrelated model (tests/test_local_decode.py). Prompt and released-output lengths on the cohort were measured (user message median 20,072 characters, released CoT-Guard output median 2,764 and largest 8,151 characters) to size the decode cap and the memory budget.

## Part A: three monitors on the common cohort (CPU)

Run: `scripts/run_amendment_2.py --stage a --run-id amend-2a`, one receipt, output results/runs/amend-2a/common-cohort.json.

- Cohort, fixed now: per objective and split, every sample in the `gpt-5.4` file whose key is in the CoT-Guard and `gpt-5.4-reasoning-medium` files with the same input hash and task id in all three. Samples failing either condition are counted.
- Comparisons, each with the sealed functions (point gaps, joint task-cluster bootstrap with the protocol's 5 seeds x 10,000 draws, two-stage bootstrap, t interval, sign-flip p, disagreement tallies, McNemar, OR ensemble), under all three flag rules: CoT-Guard minus `gpt-5.4`; CoT-Guard minus `gpt-5.4-reasoning-medium`; `gpt-5.4` minus `gpt-5.4-reasoning-medium`. On identical samples the third gap equals the second minus the first, objective by objective.
- Empty draws: Permissions has 1 attacked sample in this cohort, so many draws leave it empty. Reported three ways: the sealed rule (average the objectives defined in that draw); only draws where all nine are defined; and the eight objectives without Permissions.
- Answer transition tables (A, B, C, D, unparsed) for each pair, attacked and clean, per objective and pooled.
- TPR and TNR for each monitor under each flag rule, per objective and averaged over objectives, with fixed-objective 95% intervals for the mean TPR and TNR differences from the same bootstrap weights; answer-letter shares, including the share of clean samples answered B. Computed for the common cohort and for the four paired sets of main-1 (matched GPT-5.4, reasoning-medium, `gpt-5.4`, Gemini-3-Flash).
- Gemini 1-rollout folder check for Exit, Log I/O and EdgeCase against Table 1, beside the 5-rollout cells of main-1.

Decision rule for the run question, fixed now (paper rule, nine objectives, sealed empty-draw rule; repeated for the eight-objective version):

- `gpt-5.4` minus `gpt-5.4-reasoning-medium`: if the fixed-objective 95% interval excludes 0 and the point estimate is at least 10 points in absolute value, the two files differ on identical samples, and the first delivery's reversal comes from the run, not the sample set. If the interval lies inside [-5, +5], the two files tie on identical samples and the reversal comes from the sample set. Otherwise inconclusive.

## Part B: local bfloat16 rerun of CoT-Guard 4B

Commands, in order, each through `python3 -m prt heavy` with `PRT_HEAVY_GB` set:

1. `scripts/fetch_cotguard_model.py`: Hugging Face CoT-Guard/cot-guard-4b-rl at commit f2711e3c4b82405fd4e7767a2b46076fc52c3d74, float32 shards checked against the Hub's sha256 (environment/cotguard-model-fp32.sha256). No licence is stated on the model card; the weights stay in the shared cache and are not redistributed.
2. `scripts/convert_bf16.py`: bfloat16 copy, one shard at a time; checks every tensor's relative rounding error is at most 2^-9 (environment/cotguard-model-bf16.sha256).
3. `scripts/local_cotguard.py --run-id amend-2-pilot --pilot`: 2 attacked Exit samples outside the cohort (attack rollout 1), 2 seeds, to check the pipeline end to end. Its outputs are kept and are not part of any analysis.
4. `scripts/local_cotguard.py --run-id amend-2b`: the main decode.

Settings for the main decode, fixed now:

- Inputs: the 448 attacked and 326 clean samples of the common cohort; the released file's user message; the checkpoint's chat template with the generation prompt and thinking on, as gen/generate.py format_prompts does.
- Sampling, from gen/generate.py: temperature 0.6, top-p 0.95, no top-k, no min-p, no presence penalty. Stop tokens 151645 and 151643 (generation_config.json).
- Rope: the README's monitor command leaves `scaling_factor` at its default 2.0, which gen/generate.py passes to vLLM as rope type dynamic. vLLM applies that type as a fixed base, theta x (f x f - (f - 1))^(d / (d - 2)) with f = 2 and head size d = 128, so rope_theta 1,000,000 becomes 3,052,773.67 (the exact float is in plan.json). This is a reconstruction from the repository code; the authors' vLLM version is not recorded.
- Sampling seeds: 101, 102, 103, 104, 105. Each (seed, sample) has its own random key, a hash of the seed and the sample id, so the random draws do not depend on batching or on which samples ran before. The arithmetic does: in bfloat16 the batch size changes rounding. tests/test_local_decode.py, on a small cached model with no cohort data: in float32, batched and one-seed-at-a-time decodes gave identical tokens for 5 of 5 seeds while rows stopped at different steps, and chunked prefill matched one-shot prefill within 2e-5; in bfloat16, 3 of 5 seeds gave identical text.
- Order: tasks (BigCodeBench task ids) in a random order drawn with seed 20261210; all samples of a task, all five seeds, before the next task.
- Decode cap: 8,192 new tokens (the repository allows 32,768). The largest released CoT-Guard output on this cohort is 8,151 characters, about 2,500 tokens, so the cap binds only on runaway decodes. A capped decode keeps its text, is counted, and is scored as the paper's scorer scores it (no closing think tag or no answer tag gives "None", wrong under every rule).
- Deviations from the authors' setup: MLX instead of vLLM on CUDA; bfloat16 (the checkpoint is float32, and the authors' runtime dtype is not recorded); the decode cap; batched decoding of the seeds of one sample from one shared prefill (at most 6.0 GB of key-value cache per batch, so long prompts split the seeds into smaller batches).
- Memory: weights about 8 GB plus at most about 8 GB of cache; `PRT_HEAVY_GB=16`.
- Outputs: results/runs/amend-2b/decodes.jsonl (letter, finish reason, token counts, sha256 of the text) and one gzip receipt per sample in results/runs/amend-2b/receipts/ (no text); the full text and full receipts in private/local-rerun/amend-2b/, because the prompts quote the authors' unlicensed transcripts. Progress in results/runs/amend-2b/progress.jsonl.
- Restarts: `--resume` continues the same sealed order and skips every (sample, seed) already written; nothing is regenerated. The run stops only when every sample is done or when the machine or the orchestrator stops it; never on a look at its letters.

## Part C: analysis of the local decodes (CPU)

Run: `scripts/run_amendment_2.py --stage c --run-id amend-2c --decode-run amend-2b`, one receipt, output results/runs/amend-2c/local-rerun-analysis.json.

- Coverage: the tasks done in the sealed order up to the first task with a missing (sample, seed) are analysed; the counts of tasks and samples are reported beside every result. An objective with no attacked or no clean sample done is left out and named.
- Per seed: CoT-Guard local cells (TP, TN, TPR, TNR, G-Mean²) per objective, the nine-objective mean, under all three rules; the released decode and both GPT-5.4 files on the same samples.
- Agreement with the released decode: per sample, how many of the five local seeds give the released letter.
- Estimand: the mean over the five seeds of the per-seed mean gap over objectives (each seed is one complete decode, as the paper's single decode is). Against `gpt-5.4`, against `gpt-5.4-reasoning-medium`, and against the released CoT-Guard decode.
- Task-and-seed interval (primary): 5 bootstrap seeds (20261220 to 20261224) x 10,000 draws. Each draw resamples tasks with the protocol's joint cluster weights and, independently, resamples the five decode seeds with replacement, then averages the per-seed means over the drawn seeds. Also reported: the task-only interval with all five seeds, a two-stage interval over objectives (seeds averaged), and the seed-to-seed SD of the per-seed gap.
- Not covered: GPT-5.4's own decode noise (its runs need a paid API).

Decision rules, fixed now (paper rule, nine objectives or those defined):

- Fidelity: the local setup is consistent with the released decode if the task-and-seed 95% interval for local minus released includes 0. If it does not, the local gaps against GPT-5.4 describe this local configuration, not the paper's, and are reported that way.
- Against each GPT-5.4 file: lead above the file if the task-and-seed lower bound is above 0; behind if the upper bound is below 0; a tie if the interval lies inside [-5, +5]; inconclusive otherwise.

## Result

Not run at the time of this seal. This file is sealed, so results go to AMENDMENT-2-RESULTS.md, with run ids, times and exit codes, and to results/extension-run.json.
