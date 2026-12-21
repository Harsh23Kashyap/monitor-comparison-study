# Paper selection: Gang Wang (UIUC)

Checked 2026-12-09. Candidates are papers from 2023 on that list Gang Wang as an author on his official publication page (https://gangw.cs.illinois.edu/). Author order is from arXiv metadata or the official page. Affiliation lines were read on the title page only for the papers whose PDF was opened (CoT-Guard, MOCHA, CAPTCHA, Words Speak Louder, Revelio). License status comes from reading a LICENSE file at raw.githubusercontent.com on the two common default branch names ("main" and the older default); "none found" means no LICENSE, LICENSE.md or LICENSE.txt on either.

The study plan fixed CoT-Guard in advance. It was considered first and is chosen because it passes the feasibility gate; the other candidates are scored so the choice can be checked.

Feasibility gate: authorship verified, open access, artifact with a readable license, public data, fits a CPU-only Apple laptop with free tools, and the effect still shows at the scale the laptop can run.

## 1. CoT-Guard: Small Models for Strong Monitoring (chosen)

- Venue, year: NeurIPS 2026 (per his homepage and the repository README); arXiv:2605.12746v1, 12 May 2026.
- Authors: Nirav Diwan, Han Wang, Berkcan Kapusuzoglu, Ramin Moradi, Supriyo Chakraborty, Giri Iyengar, Sambit Sahu, Huan Zhang, Gang Wang. Gang Wang is last author (9 of 9). Title page affiliations: UIUC (Diwan, H. Wang, H. Zhang, G. Wang) and Capital One (the other five). Diwan is his PhD student per his students page.
- Open access: https://arxiv.org/abs/2605.12746 (PDF and LaTeX source).
- Code: https://github.com/nirav0999/CoT-Guard, commit 94127592407a5d7f70c075d2c85639ffd69a2430 (27 Sep 2026). LICENSE file: MIT ("Copyright (c) 2026 Nirav"). Source files carry SPDX headers reading Apache-2.0; the LICENSE file governs reuse, and the header mismatch is noted.
- Data and results: a public Google Drive folder linked from the README holds results.zip (15,307,627,970 bytes, 12,893 members) and datasets.zip (1.9 GB per the Drive page). No license file is attached to the Drive folder; treat the released outputs as data used for analysis, not redistributed. The zip serves HTTP range requests, so single members can be read without downloading 15 GB.
- Models: Hugging Face CoT-Guard/cot-guard-4b-rl and cot-guard-4b-sft, 16.1 GB each (four fp32 safetensors shards), base Qwen3-4B. Model card license field: "[More Information Needed]". Weights stay out of any public file.
- Gate: authorship pass; access pass; artifact pass (MIT); data pass (public download, per-member access confirmed); compute fit pass for re-scoring released monitor outputs on CPU (pure Python over JSONL); rerunning the 4B monitor locally is optional and limited by the 16 GB fp32 download against the shared cache cap; scale pass, because re-scoring uses the paper's full evaluation sets.
- Spot check already run (released-output replay, 1 of 18 headline cells per monitor): Permissions, Standard adversary, CoT+Code scope, Qwen3-14B attacker. CoT-Guard file `qwen4b-three-scopes-defaultval_complexity_varname-rl_on_three_scopes_sft_step_80` gives TPR 22/22, TNR 37/39, G-Mean² 94.87; the `gpt-5.4-reasoning-medium` file gives 22/22 and 39/39, G-Mean² 100.00. Both match Table 1 exactly. The cell rests on 22 attacked and 39 clean samples.
- Scores: scientific value 25/30, centrality 24/25, headroom 17/20, scale invariance 14/15, application and fit 9/10. Total 89/100.

## 2. PurpCode: Reasoning for Safer Code Generation

- Venue, year: NeurIPS 2025; arXiv:2507.19060v4.
- Authors: Jiawei Liu, Nirav Diwan, Zhe Wang, Haoyu Zhai, Xiaona Zhou, Kiet A. Nguyen, Tianjiao Yu, Muntasir Wahed, Yinlin Deng, Hadjer Benkraouda, Yuxiang Wei, Lingming Zhang, Ismini Lourentzou, Gang Wang (last, 14 of 14).
- Code: https://github.com/purpcode-uiuc/purpcode, LICENSE: Apache License 2.0.
- Data: Hugging Face org purpcode (license not checked).
- Gate: authorship pass; access pass; artifact pass; compute fit fails for the main result (RL alignment of a 32B coding model); evaluation of released generations might fit, not checked.
- Scores: 22, 20, 12, 6, 6. Total 66.

## 3. MOCHA: Are Code Language Models Robust Against Multi-Turn Malicious Coding Prompts?

- Venue, year: EMNLP 2025; arXiv:2507.19598v1.
- Authors: Muntasir Wahed, Xiaona Zhou, Kiet A. Nguyen, Tianjiao Yu, Nirav Diwan, Gang Wang (6 of 8), Dilek Hakkani-Tür, Ismini Lourentzou.
- Code: the PDF links https://github.com/purpcode-uiuc/mocha, which returned HTTP 404 on 2026-12-09.
- Gate: authorship pass; access pass; artifact fails (link dead); compute fit unknown.
- Scores: 18, 14, 12, 6, 5. Total 55.

## 4. The Emperor's New Clothes in Benchmarking? A Rigorous Examination of Mitigation Strategies for LLM Benchmark Data Contamination

- Venue, year: ICML 2025; arXiv:2503.16402v1.
- Authors: Yifan Sun, Han Wang, Dongbai Li, Gang Wang (4 of 5), Huan Zhang.
- Code: https://github.com/ASTRAL-Group/BDC_mitigation_assessment (redirects; README present, LICENSE none found).
- Gate: authorship pass; access pass; artifact unlicensed (private use only); compute fit weak (fine-tuning and evaluating several LLMs).
- Scores: 22, 12, 14, 7, 6. Total 61.

## 5. Steering Away from Harm: An Adaptive Approach to Defending Vision Language Model Against Jailbreaks

- Venue, year: CVPR 2025; arXiv:2411.16721v3.
- Authors: Han Wang, Gang Wang (2 of 3), Huan Zhang.
- Code: https://github.com/ASTRAL-Group/ASTRA (README present, LICENSE none found).
- Gate: authorship pass; access pass; artifact unlicensed; compute fit weak (activation steering on 7B-class VLMs, plus jailbreak image generation).
- Scores: 21, 12, 12, 7, 5. Total 57.

## 6. CAPTCHA Solving for Native GUI Agents: Automated Reasoning-Action Data Generation and Self-Corrective Training

- Venue, year: ICML 2026; arXiv:2603.23559v2.
- Authors: Yuxi Chen, Haoyu Zhai, Chenkai Wang, Rui Yang, Lingming Zhang, Gang Wang (6 of 7), Huan Zhang.
- Code: https://github.com/ASTRAL-Group/ReCAP-Agent, LICENSE: MIT.
- Gate: authorship pass; access pass; artifact pass; compute fit fails for the headline (training and running a GUI agent model); scale uncertain.
- Scores: 20, 13, 12, 5, 4. Total 54.

## 7. Words Speak Louder Than Code: Investigating Cognitive Heuristics in LLM-Based Code Vulnerability Detection

- Venue, year: IEEE S&P 2027; arXiv:2606.30587v2.
- Authors: Asif Shahriar, Hongyu Cai, Hadjer Benkraouda, Gang Wang (4 of 5), Z. Berkay Celik.
- Code: the PDF points to https://github.com/purseclab/cognitive-heuristics-vuln-detect (repository page loads; LICENSE none found on either default branch).
- Gate: authorship pass; access pass; artifact unlicensed; compute fit depends on hosted LLM APIs for the headline, which are paid.
- Scores: 21, 10, 14, 8, 7. Total 60.

## 8. Revelio: Blurred Images Can Still Disclose Your Identity

- Venue, year: IEEE S&P 2026 (official page PDF Deblur26.pdf; not found on arXiv by title).
- Authors: Haoyu Zhai, Shuo Wang, Pirouz Naghavi, Qingying Hao, Gang Wang (5 of 5).
- Code: no repository link found in the PDF text.
- Gate: authorship pass; access pass; artifact fails (none found); compute fit weak (image restoration and face recognition models).
- Scores: 20, 18, 10, 5, 3. Total 56.

## Why the winner won

CoT-Guard is his student's first-author paper with him as senior author, it sits in his current research direction (security of LLM coding systems), and it is the only candidate whose headline number can be recomputed exactly on this laptop: the released monitor outputs for every model, including GPT-5.4 and Gemini-3-Flash, sit in a public archive, and the paper's metric is a ratio of counts. The spot check above already reproduces two Table 1 cells to two decimals. The paper reports no intervals, and a headline cell rests on as few as 22 attacked samples, which leaves room for a result the authors do not have. The paper's claim that CoT-Guard beats GPT-5.4 holds for the nine-objective averages (Table 1: 75.70 vs 56.50 under prompt manipulation, CoT+Code scope; Table 2: 62.03 vs 34.95 under code manipulation), but not on every objective (Permissions: GPT-5.4 100.00 vs 94.87) and not against Gemini-3-Flash (83.82 in the same Table 1 cell).

Chosen paper: CoT-Guard: Small Models for Strong Monitoring (arXiv:2605.12746v1).
