# Amendment 3

Written on 10 Dec 2026 at about 03:28 (+0530), in the restart of stage 9 after the network outage, before any step of AMENDMENT-2.md part B after the download had run. No sealed file is changed. Sealed with `python3 -m prt seal` under the label `amendment-3` (results/freeze-amend-3.json).

## Why

1. The download. scripts/fetch_cotguard_model.py starts a shard again from byte zero after any error. Shard 3 of 4 (4,996,758,848 bytes) failed four times: a sha256 mismatch (attempt 1), read timeouts at 188,743,680 bytes (attempt 2, 02:03) and at 1,690,304,512 bytes (attempt 3, 03:21, after the speed fell to 1.1 to 2.7 MB/s), and attempt 4 was stopped 7 s after it started, with the chain that ran it, once these failures were clear. At those speeds shard 3 alone needs 31 to 76 minutes without a stall, so the sealed script may never finish.
2. The conversion check. AMENDMENT-2.md (part B, step 2) and scripts/convert_bf16.py accept the bfloat16 copy only if every tensor's relative rounding error is at most 2^-9. That bound is wrong. bfloat16 keeps 8 significant bits (7 stored and 1 implicit), so round-to-nearest has relative error up to 2^-8, reached just above a power of two: 0.03137207 rounds to 0.03125, an error of 0.00389. Measured before this seal with the package's MLX 0.32.5 on 2,000,000 draws from a normal distribution with SD 0.02: the largest relative error was 0.0038911 on the GPU and on the CPU, against 2^-9 = 0.0019531. The sealed check would therefore reject a correct copy, after writing it and its manifest. Also measured, on 10 single values: on normal values and zeros MLX's conversion equals round-to-nearest-even bit for bit on both devices; on the GPU it flushes float32 subnormals to zero (4 of 4), on the CPU it does not.

## Change

1. scripts/fetch_cotguard_model_a3.py replaces step 1. Same files, pinned commit, sha256 values and manifest (it imports the sealed script's tables). After an error it continues from the bytes already on disk with an HTTP Range request, up to 60 tries per file with growing pauses. A finished file whose sha256 does not match is deleted and downloaded once more from zero; a second mismatch stops it. Checked before this seal on tokenizer.json (11,422,654 bytes) in a scratch folder: 1,000,000 bytes fetched first, the rest by a resumed request (HTTP 206), sha256 equal to the Hub's.
2. Step 2 runs as sealed and its log is kept (results/logs/amend-2/convert.log). If it exits 0, or exits with "conversion check failed" after writing a complete copy (config.json present), the copy goes to the new check; any other ending stops part B.
3. scripts/check_bf16_a3.py, run id amend-3-bf16, through prt heavy with PRT_HEAVY_GB=4, uses numpy only and reads the safetensors files directly. It passes only if both manifests match the files; the copied tokenizer, template and index files are byte-identical; config.json differs only in dtype and torch_dtype; every tensor listed in the index (398) keeps its name and shape, with all 4,022,468,096 values checked; and every bfloat16 value is the round-to-nearest-even of its float32 value. A float32 subnormal input may instead be a zero of the same sign; these are counted and reported. A NaN or infinite input fails the check. The record also gives the largest relative error over normal values, which must be at most 2^-8. Checked before this seal on a synthetic pair of files converted on the GPU: the correct copy passed (3 subnormals flushed and counted, largest relative error 0.0038911); the same copy with one mantissa bit flipped failed.
4. If the check passes, the decode loads that copy (scripts/local_cotguard.py, unchanged, reads the same folder) and AMENDMENT-2.md part B steps 3 and 4 and part C run as sealed. results/logs/amend-2/part-b-chain-4.sh runs everything in order and replaces part-b-chain-2.sh and part-b-chain-3.sh, which were stopped before either had started a conversion, pilot or decode.

## Exposure

No step of part B after the download has run, and no local decode exists. The measurements above use random numbers, ten single values and one tokenizer file; no checkpoint weights were read.

## Unchanged

Everything else in AMENDMENT-2.md: the cohort, decode settings, sampling seeds, task order, decode cap, memory budget, outputs, restart rule, the part C estimand, intervals and decision rules.
