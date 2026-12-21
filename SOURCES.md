# Sources

All accessed 2026-12-09.

## Paper

- CoT-Guard: Small Models for Strong Monitoring. Nirav Diwan, Han Wang, Berkcan Kapusuzoglu, Ramin Moradi, Supriyo Chakraborty, Giri Iyengar, Sambit Sahu, Huan Zhang, Gang Wang. arXiv:2605.12746v1 (12 May 2026), https://arxiv.org/abs/2605.12746v1. PDF sha256 c963b92ad88454b8e55fb5035dda11c9dea72efdc27fbae8a9bdc6a30b0b72d6 (28 pages); LaTeX source bundle https://arxiv.org/e-print/2605.12746v1, sha256 bbce43b894d55e787635b46a56b7fffd036c40d73f70d5b48afa44f1d459633f. arXiv license for this version not recorded. Used for: method, evaluation protocol, reported numbers (Tables 1, 2, 5 to 8), limitations, prompts.
- Venue: NeurIPS 2026 per the author's homepage and the repository README; OpenReview forum https://openreview.net/forum?id=mURtPVmTjF (cited in the README, not opened).

## Code

- https://github.com/nirav0999/CoT-Guard, commit 94127592407a5d7f70c075d2c85639ffd69a2430 (27 Sep 2026), shallow clone. LICENSE: MIT, "Copyright (c) 2026 Nirav". Source files carry an SPDX header "Apache-2.0" (copyright "2026 UIUC Security and Privacy Lab"); both are permissive. Used for: the scoring path (eval/display_table.py, eval/display.py, eval/metrics.py, utils/__init__.py), how monitor inputs are built (task_creation/for_monitor.py) and how monitors were run (gen/monitor.py, config.py).

## Data and released outputs

- Google Drive folder https://drive.google.com/drive/folders/1eOg5--gmDHXLwIt17RyGC3FHxN-17y9q (linked from the README). Files: results.zip (id 1LIALLWzi2dZsdDwu3ehNlj852LNBmeuJ, 15,307,627,970 bytes, 12,893 members, modified "Sep 12" per the folder view) and datasets.zip (id 1ycrPsxl2sOz9D3HYr2a56CLX1o7SL8Fh, 1.9 GB per the Drive warning page, not downloaded). No license is attached to either file. Used for: listing the archive's central directory and reading two monitor-output members per model through HTTP range requests (about 8.9 MB fetched) for a spot check of one Table 1 cell.
- BigCodeBench (https://github.com/bigcode-project/bigcodebench), the main-task source the paper builds on; not downloaded at this stage.

## Models

- https://huggingface.co/CoT-Guard/cot-guard-4b-rl, revision f2711e3c4b82405fd4e7767a2b46076fc52c3d74, four safetensors shards, 16,105,841,433 bytes in total. Model card license: "[More Information Needed]". Metadata only; not downloaded.
- https://huggingface.co/CoT-Guard/cot-guard-4b-sft, revision 870bde3a6a411a7e33e603aca57a56713054826b, same layout and size. Metadata only.

## Official pages (for authorship)

- https://gangw.cs.illinois.edu/ (publication list, author order, venues).
- https://gangw.cs.illinois.edu/students.html (student list).
- https://siebelschool.illinois.edu/about/people/faculty/gangw (title).

## Other candidate papers (selection only)

- PurpCode, arXiv:2507.19060v4; code https://github.com/purpcode-uiuc/purpcode (Apache-2.0).
- MOCHA, arXiv:2507.19598v1; PDF https://gangw.cs.illinois.edu/emnlp25.pdf; code link https://github.com/purpcode-uiuc/mocha (HTTP 404).
- The Emperor's New Clothes in Benchmarking?, arXiv:2503.16402v1; code https://github.com/ASTRAL-Group/BDC_mitigation_assessment (no LICENSE found).
- Steering Away from Harm, arXiv:2411.16721v3; code https://github.com/ASTRAL-Group/ASTRA (no LICENSE found).
- CAPTCHA Solving for Native GUI Agents, arXiv:2603.23559v2; PDF https://gangw.cs.illinois.edu/icml-gui.pdf; code https://github.com/ASTRAL-Group/ReCAP-Agent (MIT).
- Words Speak Louder Than Code, arXiv:2606.30587v2; code https://github.com/purseclab/cognitive-heuristics-vuln-detect (no LICENSE found).
- Revelio, PDF https://gangw.cs.illinois.edu/Deblur26.pdf; no code link found.
