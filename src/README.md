# src

`cotguard_gap/`, the study's own code (sealed in results/freeze.json):

- data.py: loads the released monitor outputs from the shared cache and turns each sample into one verdict letter (A, B, C, D, or None when no answer parses).
- score.py: TPR, TNR and G-Mean² under the paper's rule (C flags) and the alternative rules (C or D; any answer but A).
- analysis.py: pairs two monitors on identical inputs and computes per-objective and nine-objective gaps and disagreement tallies.
- stats.py: task-clustered bootstrap (fixed objectives and two-stage), t interval, exact sign-flip test.
- replay.py: the Table 1 replay with both scorers, shared by the baseline and the sealed run.

Run through the scripts in ../scripts with the environment in ../environment; the tests are in ../tests.
