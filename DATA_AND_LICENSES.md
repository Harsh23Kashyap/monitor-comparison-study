# Data and licences

## What this study uses

| Item | Source | Licence | What is published here |
|---|---|---|---|
| Released monitor outputs | results.zip linked from the CoT-Guard README (Google Drive id 1LIALLWzi2dZsdDwu3ehNlj852LNBmeuJ, 15,307,627,970 bytes) | none stated | Counts and statistics only. The 79 members read (by HTTP range requests) and their sha256 are listed in environment/members.tsv, environment/members-alt-gpt54.tsv, environment/inputs.sha256 and environment/inputs-alt-gpt54.sha256; the members themselves stay in the local shared cache. |
| CoT-Guard code | https://github.com/nirav0999/CoT-Guard at 94127592407a5d7f70c075d2c85639ffd69a2430 | MIT LICENSE file (source files carry Apache-2.0 SPDX headers) | Nothing copied. Its scorer functions are called read-only from a local checkout. |
| The paper | arXiv:2605.12746v1 | arXiv licence of the submission | Quoted numbers and short quotes with citation. |
| CoT-Guard weights | Hugging Face CoT-Guard/cot-guard-4b-rl at commit f2711e3c4b82405fd4e7767a2b46076fc52c3d74 (float32, about 16 GB; converted locally to bfloat16 for the rerun in AMENDMENT-2.md part B) | none stated (the model card's licence field reads "[More Information Needed]") | Nothing. The weights stay in the local shared cache; their sha256 are in environment/cotguard-model-fp32.sha256 and environment/cotguard-model-bf16.sha256. |
| BigCodeBench tasks | inside the released outputs | as above | Task ids only, as cluster labels. |

## Not used

- datasets.zip from the same Drive folder (1.9 GB), not needed for re-scoring.

## This study's own outputs

Code, results JSON, claims and the site are MIT (LICENSE). Derived numbers from the released outputs are published as counts and statistics with their source file named.
