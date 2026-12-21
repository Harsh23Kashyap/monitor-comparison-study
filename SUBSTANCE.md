# Substance

## What an expert learns

The released archive holds two GPT-5.4 output files for Table 1's held-out setting, and on the same 448 attacked and 326 clean samples the `gpt-5.4` file scores 21.45 G-Mean² points lower (95% interval -26.88 to -18.75, all of it in detection rate); with five local CoT-Guard seeds included, CoT-Guard leads the file that reproduces Table 1 by 18.08 points (14.64 to 24.11) and trails the other by 3.37 (-5.77 to -0.97), so which file the comparison uses decides the headline.

## Strongest objection

The reasoning-medium file may be a later or differently configured run that the authors never meant to report, with the `gpt-5.4` file the intended comparator; then the reversal says nothing about the paper's claim. This study cannot rule that out. The paper names the comparator "GPT-5.4" with no reasoning setting, and the link between the `gpt-5.4` file and Table 1 is inferred from matching numbers (9 of 9 cells within 0.05). What the package does show is that the two files disagree on identical inputs, so the choice of file moves GPT-5.4 by about 21 points.

A second objection, that every interval rested on one decode at temperature 0.6, is now answered for CoT-Guard and still open for GPT-5.4. Five local seeds (3,870 decodes) put CoT-Guard's nine-objective mean between 73.40 and 75.91 (SD 1.06), with the released 75.33 inside, and both comparisons keep their sign on every seed. GPT-5.4 cannot be rerun without a paid API, so the -21.45 itself is a difference between two single runs whose own noise is unmeasured. Neither objection touches the reproduction, which matches 8 of 9 CoT-Guard cells and 9 of 9 GPT-5.4 cells.

## Auditor verdict

Accept (14 Dec, independent pass after the site retry, qa/audit-r5/). The expert sentence traces to C22 and C35 to C38 and their records (0 broken pointers in 40 claims); the five-seed values were read from results/runs/amend-2c/local-rerun-analysis.json and match C36 and C37. The five-seed rerun (3,870 of 3,870 decodes) meets the seed bar for CoT-Guard, and the sentence keeps the caveat that the seeds do not test the -21.45 gap (C38, unrun). Not thin. Carried caveat: the novelty search is about six works, below the ten-paper rule (AUDIT.md, Verdict).
