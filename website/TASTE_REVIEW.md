# Taste review

Kit: tasteskill 2.5.1 (the /ui copy, `site/taste/`), kind tech, category "CoT-Guard reproduction study", main action "Compare the monitors". Gate armed before any markup on 9 Dec 2026 with `node $UI/site/taste/scripts/gate.mjs --start dist/index.html --root dist --kind tech --category "CoT-Guard reproduction study" --primary "Compare the monitors"`.

## Gate result

`GATE: OPEN 27 (rounds used up)` (9 Dec, round 3, on the 16:31 build `SITE_URL=https://cotguard-recheck.pages.dev/ npm run build`; log qa/site-fix/gate-3.log). Round 1 was `FAIL 32`, round 2 `FAIL 29` (qa/site-fix/gate-2.log).

Fixed between round 1 and round 2 (all 8 gone in round 2):

- text-contrast 3: muted text raised from #535d5a to #454e4b (7.80:1 on the ground, 8.25:1 on panels; dark theme #b4bdba); the hero control line, the dark band's source line and the flag-rule rows now use the ink.
- heading-scale: the explorer's monitor score is set at min(2rem, 9vw), never above the h2.
- container-edges: the explorer controls sit on two rows: objective on the container's left line, flag rule on the split line (column 7), the comparison buttons on their own row from the left line.
- row-lines: the case panel and the side panel stretch to one height.
- motion-layer: the unused `data-motion` mark is removed from `<html>` (the kit's rule allows both or neither; the site has its own hover and press styles).
- hero-enter: the head line from starter.html sets html.m-enter and m-enter-done; the hero's 400 ms entrance is keyed to it, so it stops after 700 ms.
- The hero result card no longer overlaps the window: it is a flat line inside the window (T6), and section heights below the hero follow their content, closing the empty bands at 1440 (T8, Spacing).

Waived in round 3 (2 of 5 allowed, .taste-skill/waivers.json):

- sample-label on the hero tally: the flagged lines are real denominators from the run file (claim C20), not example tags.
- moment-none: the page's moment is the reader-started objective walk; the dealt counter-rolls was declined because a figure mid-roll would show a value that is not its claims.json value.

Open, research-site reasons (27 findings, by check id): section-height 5, neighbour 5, section-tile 3, screen-short 2, one-section 2, one-heading 1, neighbour-ground 1 (all the one-section-per-screen house rule: sections hold claims with denominators, a working explorer and six disclosures, so heights follow content; forcing each to one or two full screens brings back the empty bands the final verifier scored down); hero-fold 1 and hero-screen 1 (the hero must carry both comparisons, 18.35 and -1.91, and the saved case, so on a phone it runs past one screen); no-visual 4 and text-only 1 (those sections carry tables, the verdict list, the flag-rule control and disclosures rather than pictures); copy-headings 1 (headings name the setting of their claims).

## Deal

- Hero `collage` (from `deal.mjs --type software --has ui`): text on five columns, a lit frame on six from column 7 holding the case window (Typosquat against the matching GPT-5.4 run, claim C20) and one result card. The kit's loop inside the card was not used: playback on this site must be started by the reader.
- Moment dealt by `moments.mjs`: `counter-rolls`. Not used, because figures that roll on scroll show wrong values in screenshots and to a reader mid-roll, and every figure here must read as its claims.json value. The page's moment is the reader-started objective walk in the case explorer (finite, pausable, stops on hidden tabs, hidden under reduced motion).
- Parts: nav-centre, footer-statement, close-word, rhythm dark-band (the setup section), buttons tonal, mark initial (a C tile).
- Palette and type from the /ui tools the stage card names (palette.py from #0f6f5c, fonts.md), not from `start.mjs`: jade on a lichen ground, Petrona with Atkinson Hyperlegible Next, self-hosted.
- Voice card: technical-dry. Exact, not cold; "we" for the study's work, "the paper" for the authors' claims; no humour; house words objective, attacked sample, clean sample, flag, G-Mean², paired, run.

## Checks that ran

- copy-lint (no browser), on dist/index.html: 0 FAIL, 2 WARN.
  - `copy-stat-strip` on "8 of 9 / 9 of 9 / 8 of 9": the reproduction table's cells-within-tolerance column. Kept: it is the reproduction evidence, from claim C5.
  - `copy-footer-signoff` on "Built by Harsh Kashyap with Claude Code assistance.": a line the package standard requires.

## House rules this site breaks on purpose

| House rule | Why it stays |
|---|---|
| One section per screen, exactly 1H or 2H | Sections hold claims with their denominators, a working case explorer and six required disclosures; heights follow content (at least one screen from 1024 up) so 200% and 250% text never overlaps. |
| No caption or description under a visual | Each chart carries a provenance line naming its source file and evidence label, a research-site requirement. |
| Headings name a product noun | Headings name the setting of their claims ("Lead over the GPT-5.4 run that matches Table 1"), so no claim sits under a heading about another condition. |
| Footer holds facts only | The footer carries the two required disclosure lines. |
| A dealt scroll moment | Replaced by a reader-started walk, as above. |

## Checks that ran on the final build (9 Dec, 14:43 to 15:16)

- taste.sh check: copy-lint 0 FAIL; consistency at 1440 (20 FAIL, 4 WARN) and 1024 (13 FAIL, 10 WARN); layout check exit 1; shots at 1440, 1024, 820, 768 and 390 in shots/; perf PASS (0 broken requests, 457 DOM nodes). Log .taste-skill/logs/check-2.log. The earlier ENOENT was avoided by creating dist/.taste-skill/consistency before the run.

## Not run

Nothing. Gate rounds 2 and 3 ran on 9 Dec (above). Taste scratch written into dist/.taste-skill by each round was moved to website/.taste-skill/dist-scratch/ (fix-round2, fix-round3) before verify.mjs and QA.

Earlier attempt (kept as history): the first `taste.sh check` at 12:58 failed in consistency.mjs with ENOENT under dist/.taste-skill/consistency and hit its 600 s timeout (log .taste-skill/logs/check-1.log).

## Fix round 1 (12 Dec 2026)

The study half moved onto the common cohort (UI-SPEC.md, Revision for fix round 1). The gate was armed again before the new build, from website/: `node $UI/site/taste/scripts/gate.mjs --start dist/index.html --root dist --kind tech --category "CoT-Guard reproduction study" --primary "Compare the monitors"` (printed "build started for dist/index.html (tech), 3 rounds"). The 9 Dec .taste-skill folder was no longer on disk, so the 9 Dec waivers are not carried over; each is re-entered only if round 1 raises it again.

Status at the end of this stage: no GATE line for the new build yet. The build and every browser check wait in the shared heavy queue (memory below the admission bar while swap is over 6 GB), so taste.sh check and gate have not run on this build. The chain that runs them, one browser job at a time, is private/site-rounds/site-chain-1.sh (log qa/site-r1/chain.log). The 9 Dec result above belongs to the 9 Dec build and does not describe the current source.

## Site round 2 of fix round 1 (12 Dec 2026, 15:25 to about 18:00)

Last gate line on the current build: `GATE: FAIL 5 (round 2 of 3)` (qa/site-r2/final-gate.log). Round 1 on the earlier build of this session was also `FAIL 5` (qa/site-r2/gate-1.log). One round is left; the gate is not closed, so this is not a PASS and not yet an OPEN.

What changed (UI-SPEC.md, revision for the site round): sections moved to the kit's section box (`--h` 1 or 2, `min-height` so enlarged text grows a section), two-screen sections as `.g2`, the hero's wrap holds one `.hero-text` as the kit's collage does, the paper section draws Table 1's setting as a diagram, the reproduction section has a chart of all 36 cells, the explorer shows a live preview of the record it downloads, the seven disclosures became plain text with icons, headings name their setting with a count or a noun, and the phone hero keeps a compact case window. Four quick gates (no round used) went 23, 8, 6, 2 FAILs before round 1 (qa/site-r2/quick-1.log to quick-4.log).

Waivers (2 of 5, .taste-skill/waivers.json), both re-entered from 9 Dec:

- sample-label on the hero lines: "attacked sample" and "clean sample" are the study's units, and every such line counts real samples from the run file (claims C20 and C33).
- moment-none: the page's moment is the reader-started objective walk; the dealt counter-rolls would show figures that are not their claims.json values while they roll.

Open after round 2, each with its research-site reason:

1. no-visual, section#checks at 1440 and 390. The section holds the validator result, the rerun status, the redaction note, the methods, limits, evidence labels and sources: required disclosures that are text by nature. A chart drawn only to fill a quarter of a two-screen section would be decoration.
2. screen-height, section#lead at 390 (2.57 screens). The phone stacks the headline result, the per-objective dot plot of three monitors and the interval strip; cutting either chart on a phone would drop the evidence for a claim shown in the same section.
3. screen-height, section#compare at 390 (3.55 screens). The working application (case, three controls, the nine-objective line, the walk and the record preview with its download) stacks into one column.
4. screen-height, section#checks at 390 (2.76 screens). Same text as item 1, at 342px wide.
5. neighbour, section#setup at 390: 123px of the next section shows in its last framed tile, because a phone section grows to its content (1.58 screens) instead of a fixed count. Setting it to exactly two screens moves the fault to section-gaps (tested in quick gates 2 and 3: gaps of 500 to 634px against a median near 150px).

Not open but worth naming: the 1024 and 820 widths of `taste.sh check` (qa/site-r2/taste-check.log, before rounds 1 and 2) list no-visual on the paper section at 1024, section-gaps and section-air around the comparison section, section-height on most sections at 820, and fold-action at 1024. The gate does not run those widths; they are not fixed.

taste.sh check on the build before round 1: copy-lint 0 FAIL (one INFO, copy rhythm); consistency 1440 2 FAIL (both later waived or listed above), 1024 4 FAIL, 820 16 FAIL; layout check 390 five findings (hero-fold, since fixed, three screen-height, one neighbour); shots at 1440, 1024, 820, 768 and 390 in shots/; perf PASS (0 broken requests, 628 DOM nodes).

Round 3 (about 18:00): one change on the page (the explorer's gap figure at 2rem in jade, from the slop check's T5) and a re-rendered share card, then the gate: `GATE: OPEN 5 (rounds used up)` (qa/site-r2/final-gate.log). The five open items are the five listed above, unchanged; waivers 2 of 5.


## Five-seed site round (14 Dec 2026, 14:00 to about 16:00)

The gate was armed again for this build at 10:10 (`gate.mjs --start dist/index.html --root dist --kind tech --category "CoT-Guard reproduction study" --primary "Compare the monitors"`, .taste-skill/build.json, 3 rounds). That earlier session added the #seeds section and patched the copy for claims C32 and C35 to C40, built and ran verify.mjs, then stopped before any taste check. This session fixed the seed strip legend, fitted every row-label chart to a phone frame, made #setup and #seeds two phone screens with one group each, and pointed the skip link at #main (UI-SPEC.md, revision for the phone and legend round). Logs: qa/site-r4/.

taste.sh check on the 14:25 build (qa/site-r4/taste-check-2.log; the first try at 14:06 hung in consistency.mjs because the build had removed dist/.taste-skill/consistency, so that folder is now made after every build): copy-lint 0 FAIL, one INFO (copy rhythm); consistency 1440 2 FAIL (sample-label, waived; no-visual on #checks, open), 1024 4 FAIL, 820 16 FAIL; layout check at 390 three findings (screen-height on #lead, #compare, #checks), down from five (the neighbour findings on #setup and #seeds are gone); shots at 1440, 1024, 820, 768 and 390 in shots/; perf PASS (0 broken requests, 729 DOM nodes).

Gate rounds on this build: round 1 `GATE: FAIL 5 (round 1 of 3)` (qa/site-r4/gate-1.log; the fifth was section-gaps between #setup and #lead at 390, 268px against a median of 143px, from the centred phone chart), round 2 `GATE: FAIL 4 (round 2 of 3)` after the phone charts moved to the foot of their second screen (qa/site-r4/gate-2.log), round 3 below.

Waivers, 2 of 5 (.taste-skill/waivers.json, unchanged): sample-label on the hero lines (attacked and clean samples are the study's units, real counts from the run file, claims C20 and C33) and moment-none (the reader-started objective walk is the moment; counter-rolls would show figures that are not their claims.json values).

Open items, each a conflict with a research-site requirement:

1. no-visual, section#checks at 1440 and 390. The section holds the two validators' results, the rerun record, the redaction note, the methods and limits, the evidence labels and the sources. These are required disclosures and are text by nature; a picture added only to cover a quarter of the section would be decoration.
2. screen-height, section#lead at 390 (2.68 screens). The phone stacks the lead result, the Typosquat case, the per-objective dot plot and the interval strip. Two phone screens cannot hold both charts at a readable size, and cutting either would drop the evidence for a figure printed in the same section.
3. screen-height, section#compare at 390 (3.55 screens). The working application (the case, three controls, the nine-objective line, the walk and the record preview with its download) stacks into one column.
4. screen-height, section#checks at 390 (2.92 screens). The same disclosures as item 1, at 342px wide.

Not gated, listed so they are not hidden: at 1024 no-visual on #paper and #checks, section-gaps between #lead and #seeds, fold-action; at 820 section-height on most sections, section-air between #lead and #seeds, one-section on #setup and #lead, empty-area in the closing footer, hero-screen. The gate runs 1440, 390 and the 320 walk only.

GATE line on the final build: see the end of this section.

## One-screen round (14 Dec 2026, 16:05 to about 19:00)

Gate state on entry: `GATE: FAIL 4 (round 2 of 3)` on the 14:57 build (qa/site-r4/gate-2.log); the 15:41 rerun of the unchanged page reused those results and was not a round. A stray Chrome profile left by an earlier `taste.sh check` (website/.taste-skill/chrome-check, 70 MB, the source of 3 prose-gate hits from a bundled licence file) was deleted; every check in this round uses a profile under /tmp.

What changed (UI-SPEC.md, revision for the one-screen round): #lead, #compare and #checks were split so each section holds one claim group and is one screen at 1440 and one or two on a phone (new #intervals, #record and #scope); #checks gained a check ledger and #scope a coverage figure drawn from claim C13; the sources line moved to the footer; the empty left column of the old #checks second row is gone. Quick checks that spend no round (qa/site-r5/layout-1.log and quick-1.log, after the first split): layout at 1440 and 390 had one finding (#scope 1.17 screens at 1440), fixed in the next build; consistency --quick had 7 FAIL (sample-label, waived; copy-headings on three new headings; visual-caption on the coverage figcaption; no-visual on #scope at 390; section-gaps at 390 after #lead, #record and #scope). The headings were renamed, the figcaption removed, a 20 by 20 phone version of the coverage figure added, and the two-screen phone sections given the #setup pattern (text on the first screen, the visual at the foot of the second).

Round 3 runs on the 3rd build of this round (qa/site-r5/build-3.log) inside private/site-rounds/final-r5.sh; its GATE line is recorded below once it has run.

Round 3 result on that build (qa/site-r5/final-gate.log): `GATE: OPEN 4 (rounds used up)`: section-gaps #compare / #record at 390 (293px against a median of 143px), sparse #intervals (47%), #record (49%) and #scope (50%) at 1440. All four were layout faults, not research-site conflicts, so the build was fixed instead of written up.

## Fill and seam round (14 Dec 2026, night)

The orchestrator approved a new build: `gate.mjs --start dist/index.html --root dist --kind tech --category "CoT-Guard reproduction study" --primary "Compare the monitors" --new` (3 rounds; waivers kept, 2 of 5).

Fixes, each at its cause (before copies in private/scratch/site-r6/):

1. sparse #intervals at 1440: the interval strip now prints each comparison's mean gap and fixed-objective interval beside its row (+18.82, 15.53 to 24.47; -2.63, -5.14 to -0.40; -21.45, -26.88 to -18.75, claim C27 and the common-cohort file), with taller rows; the panel fills the section's screen to about 58%.
2. sparse #record at 1440: the record preview is set at line height 2 with 24px padding, so its 12 to 13 lines read as a list; about 62%.
3. sparse #scope at 1440: the coverage figure is redrawn as 25 by 16 squares (still 400, 370 filled, claim C13; generator private/scratch/site-r6/coverage_svg.py) so it fills the panel width and height; about 76%.
4. section-gaps #compare / #record at 390: on a phone the explorer's controls now come first (also first in the DOM and in tab order) and the case they choose sits at the foot of the second screen, the pattern the other two-screen phone sections use. The gap is 204px now, a WARN.
5. QA squeeze at 250% phone text (p.monitor__name): the two monitor columns are `repeat(auto-fit, minmax(min(100%, 8em), 1fr))`, so enlarged text drops them to one column.

Quick look (not a round, qa/site-r6/quick-1.log): `GATE: QUICK 0`. Round 1 on the same build (qa/site-r6/gate-1.log):

    GATE: PASS

Waivers, 2 of 5, unchanged: sample-label on the hero lines (attacked and clean samples are the study's units, real counts from claims C20 and C33) and moment-none (the reader-started objective walk is the moment; counter-rolls would show values other than the claims.json ones mid-roll). 42 WARNs remain, none blocking; the ones worth naming are section-gaps at 1440 around #hero, #compare and the footer (24 to 38% off the median), section-air on #seeds (54.4% filled, the 55% aim), the 32px brand link as a phone tap target, and empty-area in the closing footer.
