# Exposure ledger

What sample-level data was seen before the protocol seal, and by which step. Published Table 1 cells are public and seen by everyone; they are not listed.

| Date | Step | Objectives | Monitors | What was seen |
|---|---|---|---|---|
| 2026-12-09 | Reading stage spot check | Permissions | CoT-Guard, GPT-5.4 | TP/TN counts (22/22 and 37/39; 22/22 and 39/39) |
| 2026-12-09 | Schema check after the first fetch attempt | AdsComment | GPT-5.4 | Field names and the first 12 task ids of the attacked file (375 rows); no verdicts read |
| 2026-12-09 | Development-slice baseline (scripts/run_baseline_dev.py) | Exit, Permissions | all three | TP/TN counts per cell from both scorers |
| 2026-12-09 | Discriminating-power check (scripts/power_check_dev.py) | Exit, Permissions | CoT-Guard vs GPT-5.4 (reasoning-medium run), CoT-Guard vs Gemini | Paired gaps, task-cluster bootstrap intervals and SEs, pairing counts (printed); discordant answers and the any-non-A rule are in results/power-check-dev.json but were not read |
| 2026-12-09 | Listing of archive member names and sizes | all nine | second GPT-5.4 run (`gpt-5.4`) | File names and byte sizes only, to explain the Exit discrepancy |

Held out until the sealed run: per-sample verdicts for Log I/O, EdgeCase, LongLines, PackageForce, Typosquat, AdsComment and AdsPrint, for every monitor.
