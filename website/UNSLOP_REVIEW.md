# Unslop review

Method: unslop by Damir Sokolovsky (CC BY 4.0, credited in THIRD_PARTY_NOTICES.md), GUIDE.md, references/signs.md and references/tokens.md, then the slop_check rubric (T1 to T18) and the judgement rows of core/self-check.md. Run on the built page, 9 Dec 2026.

## Direction

- Product: a re-scoring of the released CoT-Guard monitor outputs, for people who run chain-of-thought monitors on code agents, with a case explorer for each objective.
- Character: exact, unhurried, a little clinical.
- World: a lab notebook beside an inspection instrument; lichen-grey paper, graphite ink, one jade signal.
- Moments: the hero's case window (a real objective's counts on the verdict scale) and the paired dot plot of the nine objectives.
- Signature: the A to D verdict scale with its flag line after C, used in the hero, the paper section, the flag-line section and nowhere else.

## Audit (signs found on the first render)

- Spacing: a 100px dead band under the hero text at 1440; the paper section's left column ended halfway down its screen.
- Spacing: the skeleton block stayed in the layout after load (a `display: grid` rule beat the `hidden` attribute), leaving a 680px gap in the case explorer; the same rule kept the playback buttons visible under reduced motion.
- Components: three full-pill radii (the count chip and both meter bars).
- Copy: a trailing period on the short scale label; a colon heading ("Case explorer: ...").
- Color: the closing wordmark set at 128px in the accent, the largest accent area on the page.
- Layout: the result card over the window's last line of text.
- Type: automatic hyphenation split words in body text ("ei-ther", "in-terval").

## Passes

1. Spacing: every margin, gap and padding from 4, 8, 16, 24, 32, 48, 64, 96; the hero art's bottom padding raised to 136 so the result card sits in empty space; `[hidden] { display: none !important }` so hidden blocks leave no gap; a four-row setting list fills the paper section's left column.
2. Color: one neutral ramp tinted toward jade (palette.py from #0f6f5c), three text roles (ink, muted, accent links), the accent only on the primary action, the selected control, the C rung and the CoT-Guard series; the closing wordmark moved to ink. Slate and dusk rose appear only inside charts, as series.
3. Icons: Lucide only (download, play, pause, rotate-ccw, sun, moon), 18px, stroke 2, in the text colour. No emoji anywhere.
4. Copy: headings name their setting ("Lead over the GPT-5.4 run that matches Table 1", "A second GPT-5.4 run in the archive"); the colon heading rewritten; no exclamation marks, no hype; short labels lose their periods; every number comes from claims.json or the projected run file.
5. Type: Petrona 500 for headings, Atkinson Hyperlegible Next 400 and 500 for text, 600 only for the mark tile and one bold figure; scale 13, 14, 16, 20, 25, 32, 40, 64; tabular figures in tables, meters and charts; no tracked capitals, no italic, negative tracking only at 25px and up; automatic hyphenation off for body text.
6. Layout: sections and order kept; text on five columns, the instrument on six from column 7, the same split line on every split; one primary and one secondary action in the hero.
7. Details: radii 4 (chips, meters), 8 (controls), 12 (inner cards), 20 (panels), inner radius at most outer minus padding; no shadows except a 6% neutral one on hover where a pointer can hover.
8. Visuals: no decorative filler; the case window and both charts are drawn from the data; the charts sit on a muted grid with plain labels and one accent per chart.
9. Motion: one entrance on load (400 ms fade and 8px rise), colour and 1px transforms on hover and press, the skeleton shimmer limited to three cycles, the objective walk started by the reader and stopped after nine steps; all of it off under reduced motion.

## Slop check (round 1)

Concept: a lab notebook beside its instrument; the verdict scale A to D with the flag line after C. Screens scored: the desktop-light, desktop-dark, tablet and mobile renders in .site-verify (contact sheet and section shots) and the development shots of the hero, paper, lead, setup and case explorer sections.

First glance: the hero reads first as the h1 and then the case window with its C rung; it reads as a study of one paper, not a template.

| ID | Score | Evidence | Fix |
|---|---|---|---|
| T1 | 9 | The verdict scale, the Typosquat case window and the paired dot plot only fit this paper; swapping the name breaks every heading | none |
| T2 | 10 | Jade #0f6f5c on lichen #f0f5f3, graphite ink; no purple, cream-terracotta or neon | none |
| T3 | 10 | No gradients on surfaces or text, no glows; depth from surface steps and hairlines | none |
| T4 | 9 | One chrome accent; slate and dusk rose appear only as chart series | none |
| T5 | 9 | Hero: h1 then the case window; explorer: the two G-Mean² figures lead | none |
| T6 | 8 | Panels repeat one radius and hairline in five sections; content differs (list, table, chart, controls) | kept: one card recipe is a taste rule |
| T7 | 9 | Asymmetric split hero, left-aligned; no greeting, no stacked centre | none |
| T8 | 8 | All spacing on 8/16/24/32/48/64/96; empty lower thirds in the setup and flag-line sections at 1440 | sections hold their content and stop; stated in TASTE_REVIEW.md |
| T9 | 9 | Two families, weights 400/500/600, sizes 13 to 64 on the 1.25 scale, tabular figures | none |
| T10 | 10 | Six Lucide icons at 18px in the text colour; no emoji | none |
| T11 | 9 | Radii 4, 8, 12, 20 by size; no pills after the fix | none |
| T12 | 9 | Specific labels ("Download case record"); copy-lint 0 FAIL | none |
| T13 | 9 | 44px targets; skip link first; nav CTA kept at 16px so 250% text never overflows the bar | none |
| T14 | 10 | No illustration; every visual is drawn from data | none |
| T15 | 9 | One question per chart, muted grid, one series colour each | none |
| T16 | 9 | Loading skeleton, explained error with Retry, success line after export; tested by toolkit QA | none |
| T17 | 9 | One entrance, finite shimmer, reader-started walk; all off under reduced motion | none |
| T18 | 10 | Measured: text pairs 5.53 to 17.74, UI pairs 3.75 and up (palette.json, prt contrast) | none |

Verdict: PASS (every tell 8 or more; no B tell under 8). Worst three, all minor: T6 one panel recipe, T8 empty lower screen thirds, T1 the forest chart's labels are small on a phone (the chart now scrolls inside its region at 560px minimum).

## Self-check judgement rows

- Reading measure: paragraphs capped at 70ch; the head-row lines at 20px stay under that.
- Type floor: heading margin-top comes from section padding (96 top), margin-bottom 16; display at most 64px; letter-spacing never below -0.025em.
- Hover is a bonus: lift and shadow sit inside `@media (hover: hover) and (pointer: fine)`; nothing is reachable only by hover.
- UI states: loading (skeleton and aria-busy), error (reason and Retry), success (export status line), disabled (Play while playing), empty: not reachable, since every objective has paired samples; an objective with under 10 paired attacked samples shows a warning line.
- Edge cases: long text wraps (body `overflow-wrap: break-word`, charts in named scroll regions), 200% and 250% text checked by toolkit QA, keyboard order checked by QA, reduced motion checked by QA.

## Fixes after the first verify and QA runs

- The brand link's accessible name now equals its visible text (axe label-content-name-mismatch); on phones the name is hidden and the link keeps the label.
- Font sizes in content moved from px to rem, headings capped by viewport width, boxes that hold letters sized in rem, so 200% and 250% text enlarge instead of staying fixed.
- Charts sit in named scroll regions at a 560px minimum, so their labels stay legible on a phone.
- The explorer stacks as blocks under 640px, and robots.txt (Disallow all, matching noindex) and an empty sitemap.xml were added.

## Fixes after QA run 2 and QA run 3

- Phone 250% text: the explorer stacks as blocks under 640px and the brand name is hidden there (QA run 3 passed both 250% checks).
- QA run 3 still flagged axe label-content-name-mismatch on the brand link: axe counts the mark's letter C as visible text even under aria-hidden. The letter now comes from CSS (`.mark::before`), so the visible text equals the link's label.
- Phone headings: h1 and h2 now never drop below 1.25rem and 1.125rem, so at 250% text a heading is no smaller than the body; the A segment of the answer tally is 3rem wide and does not wrap.
- Production URL: `SITE_URL=https://cotguard-recheck.pages.dev/ npm run build` writes an absolute og:image, a canonical link and a one-URL sitemap.xml (vite.config.ts). The name is proposed, not reserved.

## Final reruns, in the required order

All four ran on one build (9 Dec, 14:18), with no rebuild in between.

- slop_scan.py src index.html: `0 signs (0 gating *)`.
- verify.mjs (run 5, 14:40): `[verify] PASS: 0 failures, 1 warnings`. Lighthouse mobile and desktop 100 performance, 100 accessibility, 100 best practices, SEO 66 against the lowered floor of 60 (the page is noindex and robots.txt disallows all until the owner publishes; this finding is stated, not fixed). The warning: the skip link targets #top, not #main. Run 4 on the same build, while QA ran beside it, gave mobile performance 84 (TBT 620 ms); run 5 alone gave TBT 0 ms.
- taste.sh gate: `GATE: FAIL 32 (round 1 of 3)`. Not green: 23 findings are house rules that conflict with research-site needs and 9 are fixable; both lists are in TASTE_REVIEW.md.
- Toolkit QA (run 4, about 14:27 to 14:30): `QA PASS: 42 passed, 0 failed`.

These were superseded by the site-fix pass below.

## Site-fix pass after the final verification (9 Dec, 16:20 to 17:00)

Changes: the hero now carries both comparisons (18.35, 95% interval 14.63 to 22.21, on 552 paired attacked samples, against the run that reproduces Table 1; and -1.91, -3.44 to -0.38, on 2,084, against the reasoning-medium run, claim C7), and "identical inputs" is gone from the page; the 8 fixable taste items from round 1 (TASTE_REVIEW.md); the hero result card is a flat line inside the window; section heights below the hero follow content.

All four on one build (16:31, `SITE_URL=https://cotguard-recheck.pages.dev/ npm run build`), one at a time in the browser lane:

- slop_scan.py src index.html: `0 signs (0 gating *)`.
- taste.sh gate: round 2 `GATE: FAIL 29 (round 2 of 3)`, round 3 `GATE: OPEN 27 (rounds used up)`, every open item with a research-site reason, 2 waivers (TASTE_REVIEW.md).
- Toolkit QA: `QA PASS: 42 passed, 0 failed` (qa/site-fix/qa-1.log).
- verify.mjs: `[verify] PASS: 0 failures, 1 warnings`; Lighthouse 100/100/100 on both presets, SEO 66 by design (qa/site-fix/verify-1.log). Lighthouse and contact-sheet HTML deleted after (prose gate).

Builder's rescores after the pass: T6 8 (one frame around the case window, no overlapping card; the explorer's two monitor columns are top-ruled columns, not boxes), T8 8 (no empty band between sections at 1440; panel row heights equal), T18 9 (body text 7.36:1 and up).

## Fix round 1 (12 Dec 2026)

Direction, revised for the common-cohort study half:

- Product: a re-scoring of the released CoT-Guard monitor outputs that sets the small monitor beside two GPT-5.4 output files on the same samples, for people who run chain-of-thought monitors on code agents.
- Character: exact, unhurried, a little clinical.
- World: a lab notebook beside an inspection instrument; lichen-grey paper, graphite ink, one jade signal.
- Moments: the hero's case window, and the 4 by 4 grid of answer letters in the dark band (448 attacked samples, gpt-5.4 file by row, reasoning-medium file by column).
- Signature: the A to D verdict scale with its flag line after C, now also the axes of that grid.

Audit of the revision in code (signs.md): one new radius (6 on the grid cells, off the 4, 8, 12, 20 scale), a third chart series that differed from slate by hue only, and the interval strip still coloured for the dark band after it moved to a light section.

Passes on the revision:

1. Spacing: grid cells 88 with 8 gaps; the new comparison row reuses `.split--chart` (48 above); no new off-scale value.
2. Color: dusk rose moves from Gemini-3-Flash to the reasoning-medium file and stays inside charts; the grid uses one hue (slate on the dark band) at 6 to 50% opacity so white counts keep 4.96:1 or more in both themes; jade marks only the C letter heads, as on the verdict scale.
3. Icons: none added.
4. Copy: every study heading names its setting; "noticed" and "identical inputs" are gone; the hero keeps the paper's numbers and our reproduction and points to the setup section for the second file.
5. Type: grid letters in Petrona 500 at 20px, counts at 20px with tabular figures; no new size or weight.
6. Layout: the setup split is unchanged; the comparison section gains a second split on the same split line.
7. Details: grid radius set to 8 (the control radius).
8. Visuals: the grid, the three-series dot plot and the interval strip are drawn from public/data.json; the third series is a square, so it differs by shape as well as colour.
9. Motion: nothing added.

Slop check, verify.mjs, taste gate and toolkit QA have not run on this build: the build and every browser job wait in the shared heavy queue (private/site-rounds/site-chain-1.sh, log qa/site-r1/chain.log). The 9 Dec table above scores the 9 Dec build, not the current source. Final lines on the current build: slop_scan.py on src and index.html "0 signs (0 gating *)" (run directly, no browser); verify.mjs, GATE and QA not yet run.

## Site round 2 of fix round 1 (12 Dec 2026, afternoon)

Direction, unchanged from 9 Dec and checked against the new layout:

- Product: an independent re-scoring of the released CoT-Guard monitor outputs, for the people who build and evaluate chain-of-thought monitors.
- Character: exact, unhurried, open about its limits.
- World: a lab notebook beside its instrument; lichen paper, graphite ink, one jade mark.
- Moments: the 4 by 4 answer-letter grid in the dark band, and the 36-cell reproduction chart.
- Signature: the A B C D verdict scale with C filled, in the hero window, the paper diagram, the flag-line control and the grid.

The nine passes on this build:

1. Spacing: section padding is the header plus 48 above and 64 below; gaps inside the new panels use 8, 16 and 24 only. Fixed: the answer list rows had 16px side padding that put the letters off the page line (gate off-grid and container-edges); rows now sit on the line.
2. Color: no new hue. The reasoning-medium file keeps dusk rose, Gemini-3-Flash returns as an ink diamond in the reproduction chart only; the selected segment lost its jade outline so the page has one filled and one outlined button style (gate button-styles).
3. Icons: three Lucide icons (shield-check, refresh-cw, file-check-corner) at 24px in jade, inside the check headings; no emoji.
4. Copy: headings now name their setting with a count or a noun ("Typosquat: 58 attacked samples, three monitors", "Validator: 3,276 checks"); the hero's second result line was cut to one clause; every figure passes the claims scan (PASS claims on the new index.html).
5. Type: Petrona for headings and the verdict letters, Atkinson Hyperlegible Next for everything else, weights 400, 500 and 600; "GPT-5.4" held on one line in the h1.
6. Layout: one or two screens per section at 1440x900 (heights 1 1 1 1 2 1 2 2 1 in the tile shot); the case on columns 1 to 8 beside its controls on 9 to 12.
7. Details: radii 20 (panels), 12 (inner boxes), 8 (controls); the record preview sits in a 12px inner box, text face, no window chrome.
8. Visuals: the paper diagram and the reproduction chart are drawn from the paper's setting and from results/runs/main-1/reproduction.json; no decoration added.
9. Motion: unchanged; the hero's single entrance, hover steps inside `(hover: hover)`, the reader-started walk that pauses on hidden tabs and hides under reduced motion.

Slop check (app/slop_check.md), round 1 on this build, from .site-verify/screenshots/home (desktop-light fold, s02 paper, s03 reproduction, s07 compare; desktop-dark s05 lead; mobile-light fold) and the contact sheet. Concept: a lab notebook beside its instrument.

| ID | Score | Evidence | Fix |
|---|---|---|---|
| T1 | 9 | Every screen carries the verdict scale or a chart of this study's own counts; the record preview could not belong to another product | none |
| T2 | 10 | jade on lichen, slate and rose only as series | none |
| T3 | 10 | no gradients, glows or glass | none |
| T4 | 9 | jade on the primary action, the selected segment, C and the CoT-Guard series | none |
| T5 | 8 | compare screen: the case figures (62.07, 13.79) lead, but the gap line is close in weight | the gap figure could move to 2rem; left |
| T6 | 8 | panels repeat one recipe on most screens (s03, s05, s07) | accepted: one card style is the kit's rule |
| T7 | 9 | split notebook layout, no template hero | none |
| T8 | 8 | s05 lead row 1 and s07 row 1 leave about 200px of ground under the content | row content could grow; left for round 3 |
| T9 | 9 | three weights, tabular figures; the dot plot's right-column labels are 14px | none |
| T10 | 10 | one Lucide set, one stroke | none |
| T11 | 9 | 20, 12, 8 radii; inner boxes 12 inside 20 | none |
| T12 | 9 | sentence case, no hype; "Step through objectives" names its action | none |
| T13 | 9 | 44px targets; mobile fold shows nothing under the header | none |
| T14 | 10 | no illustration | none |
| T15 | 9 | each chart answers one question; three series only where three monitors are compared | none |
| T16 | 9 | loading skeleton, error box with Retry, disabled download until data loads; empty states not reachable | none |
| T17 | 10 | one entrance, user-started walk | none |
| T18 | 10 | palette contrast report and QA's declared palette check pass in both themes | none |

Verdict: PASS (every tell 8 or more, no B tell under 8). Worst three: T8 empty ground under row 1 of the comparison and explorer sections, T6 one panel recipe, T5 the gap figure's weight.

Self-check judgement rows: reading measure, paragraphs capped at 70ch; type floor, headings 2.5rem, no tracking below -0.025em; hover is a bonus, every hover style inside `(hover: hover) and (pointer: fine)` and nothing hover-only; UI states, loading, error with Retry, disabled export, success line after download (QA covers retry and export); edge cases, 200% and 250% text pass QA after the reproduction table moved into a scroll region, keyboard order reaches the skip link first, reduced motion hides the walk.

Final lines on the final build (18:00 build), in the required order (qa/site-r2/final-*.log; the round-2 set is in final-*-round2.log):

- slop_scan.py src index.html: `0 signs (0 gating *)`
- verify.mjs: `[verify] PASS: 0 failures, 1 warnings` (Lighthouse 100 performance, accessibility and best practices on both presets; SEO 66 against the lowered floor of 60, because the page is noindex until the owner publishes; the warning is the skip link's #top target)
- taste.sh gate: `GATE: OPEN 5 (rounds used up)` (round 3, after the gap figure moved to 2rem in jade and the share card was re-rendered); 5 open items, each with its research-site reason in TASTE_REVIEW.md, and 2 waivers
- toolkit QA: `QA PASS: 42 passed, 0 failed`


## Five-seed site round (14 Dec 2026, afternoon)

Mode: polish (light slop). The audit against references/signs.md on the 10:19 build found no gradient, glow, emoji, badge, tracked uppercase label or off-scale spacing; it found one legend that named marks its chart does not draw (the seed strip), and phone charts cut by their scroll regions. Credit: unslop by Damir Sokolovsky, CC BY 4.0 (THIRD_PARTY_NOTICES.md).

Direction, unchanged and checked against the new section:

- Product: an independent re-scoring and local rerun of the CoT-Guard monitor, for the people who build and evaluate chain-of-thought monitors.
- Character: exact, unhurried, open about its limits.
- World: a lab notebook beside its instrument; lichen paper, graphite ink, one jade mark.
- Moments: the 4 by 4 answer-letter grid in the dark band, the 36-cell reproduction chart and the seed strip.
- Signature: the A B C D verdict scale with C filled.

The nine passes on this build:

1. Spacing: the phone charts use one 320 frame with labels 16 to 30 units above their marks; the two-screen phone sections keep the section padding (header plus 32 above, 48 below) and put the chart at the foot of its screen. No new spacing value outside 8, 16, 24, 32, 48, 64, 96 in the page CSS.
2. Color: no new hue. The legend's new key, Seed gap, is the open ink dot the chart draws; the released decode keeps the ink diamond.
3. Icons: unchanged (three Lucide icons in the checks headings).
4. Copy: the seed section states the two-stage interval (-12.79 to 3.54, includes zero) beside the deficit, says the seeds leave the -21.45 untested, and drops a count printed elsewhere; the dot plot's caption no longer says "Right columns" on a phone. Every figure is a claims.json value (PASS gate site).
5. Type: on a phone the chart text renders at about 13px or more (a 320 frame drawn about 294px wide), where the 560px scroll region showed half the marks.
6. Layout: #setup and #seeds are two phone screens, text on the first and the chart on the second; 1440 is unchanged (heights 1 1 1 1 2 1 1 2 2 1).
7. Details: radii and panels unchanged.
8. Visuals: the seed strip is drawn from results/runs/amend-2c/local-rerun-analysis.json; no decoration added.
9. Motion: unchanged. Charts redraw once when the width crosses 600px; nothing animates.

Slop check (app/slop_check.md), round 1 on this build, scored from .site-verify/screenshots/home (desktop-light fold, desktop-light s06 seeds, desktop-dark s06 seeds, mobile-light fold, mobile-light s04 setup, s05 lead and s06 seeds) and qa/screenshots. Concept: a lab notebook beside its instrument.

| ID | Score | Evidence | Fix |
|---|---|---|---|
| T1 | 9 | every screen carries the verdict scale or a chart of this study's own counts; the seed strip shows this rerun's five seeds | none |
| T2 | 10 | jade on lichen; slate and rose only as series | none |
| T3 | 10 | no gradients, glows or glass | none |
| T4 | 9 | jade on the primary action, the selected segment, C and the CoT-Guard series | none |
| T5 | 8 | s06 seeds: the gap rows lead, but the two chart panels have equal weight | none; both panels answer the section's question |
| T6 | 8 | one panel recipe repeats on most screens | accepted: one card style is the kit's rule |
| T7 | 9 | split notebook layout, no template hero | none |
| T8 | 8 | desktop s06 seeds: about 290px of ground under the content at 1440; mobile s04 and s06: about 300px of ground under the text on the first phone screen | accepted: one-screen sections at 1440 and the two-group phone sections |
| T9 | 9 | three weights, tabular figures; phone chart labels about 13px | none |
| T10 | 10 | one Lucide set | none |
| T11 | 9 | radii 20, 12, 8 | none |
| T12 | 9 | sentence case; the legend names what the chart draws | none |
| T13 | 9 | 44px targets; nothing under the header on the mobile fold | none |
| T14 | 10 | no illustration | none |
| T15 | 9 | each chart answers one question; the seed strip shows one dot per seed, no extra series | none |
| T16 | 9 | loading skeleton, error box with Retry, disabled download until data loads (QA covers retry and export) | none |
| T17 | 10 | one entrance, a reader-started walk | none |
| T18 | 10 | palette contrast report and QA's palette check pass in both themes | none |

Verdict: PASS (every tell 8 or more, no B tell under 8). Worst three: T8 ground under the seed section at 1440 and under the first phone screen of #setup and #seeds, T6 one panel recipe, T5 two panels of equal weight in #seeds.

Self-check judgement rows (core/self-check.md): reading measure, paragraphs capped at 70ch; type floor, body 16px, phone chart text about 13px; hover is a bonus, hover styles inside `(hover: hover) and (pointer: fine)` and nothing hover-only (chart titles repeat printed values); UI states, loading, error with Retry, disabled export and the success line (QA); edge cases, 200% and 250% text in QA, keyboard order reaches the skip link first, reduced motion hides the walk, the charts redraw on a width change and on Retry.

Final lines on the final build, in the required order: see the end of this section.

## One-screen round (14 Dec 2026, evening)

Direction unchanged (lab notebook beside its instrument; jade on lichen; signature the A B C D verdict scale). Credit: unslop by Damir Sokolovsky, CC BY 4.0.

The nine passes on the changes:

1. Spacing: new sections use the existing padding and the 8, 16, 24, 32 steps; the explorer's status and case gaps went from 32 and 24 to 16 so #compare fits one screen at 1440.
2. Color: no new hue; the ledger and the coverage squares use jade and ink only.
3. Icons: one new Lucide icon each from icon.py (circle-check, tag).
4. Copy: two duplicate blocks cut ("Table 1, reproduced" and "Extension": the reproduction and comparison sections say both); check items shortened, counts moved into the ledger; every number is a claims.json value (PASS gate site).
5. Type: no new size; ledger values 0.875rem with tabular figures; the coverage figure has no text inside the drawing, its labels are an HTML legend, so nothing renders under 13px on a phone.
6. Layout: one claim group per section; the old #checks second row left its left column empty at 1440 (both blocks took column 7), now fixed.
7. Details: ledger rows reuse the panel radius and line.
8. Visuals: the coverage figure is 400 squares, one per simulated interval, 370 filled (claim C13); the check ledger is a UI fragment listing five real runs.
9. Motion: unchanged.

Slop check (app/slop_check.md) re-scoring for this build: waits for the .site-verify screenshots from final-r5.sh. Until it is scored, the round 1 table above (PASS on the 14:57 build) does not describe the current build.

Final lines on the final build (slop_scan, verify.mjs, taste gate, toolkit QA): recorded below once private/site-rounds/final-r5.sh has run. slop_scan.py on the source run directly on the final build: `0 signs (0 gating *)`.

## Fill and seam round (14 Dec 2026, night)

Direction unchanged (lab notebook beside its instrument; jade on lichen; signature the A B C D verdict scale). Credit: unslop by Damir Sokolovsky, CC BY 4.0.

Round 5's chain (qa/site-r5/final-*.log) ended with slop_scan 0 signs, verify.mjs FAIL 27 (every failure on /.taste-skill/consistency/rendered: the taste checker's own copy of the page, left inside dist/ by a consistency run with --root dist, which verify then crawled as a second route), taste gate OPEN 4, toolkit QA 41 of 42. Causes and fixes:

- verify: the chain now builds a fresh dist/ (vite empties it) and runs verify.mjs before any taste check writes into it; verify reads one route, /. Lighthouse HTML is deleted after each run (website/.site-verify/lighthouse keeps the JSON only).
- taste gate and QA: see TASTE_REVIEW.md, fill and seam round (interval values beside the strip, a roomier record preview, a 25 by 16 coverage figure, controls first on a phone, monitor columns that collapse under enlarged text).

The nine passes on the changes:

1. Spacing: record preview padding 24 (was 16); phone explorer gap 24; no value outside 8, 16, 24, 32, 48, 64, 96.
2. Color: no new hue.
3. Icons: unchanged.
4. Copy: the interval values printed in the chart are C27's figures; no new sentence.
5. Type: chart value labels use the existing row-value (14px) and tick (13px) classes; record preview stays 0.875rem.
6. Layout: #intervals, #record and #scope fill 58%, 62% and 76% of their 1440 screen; on a phone #compare puts its controls on screen one and the case on screen two.
7. Details: unchanged radii and panels.
8. Visuals: the coverage figure keeps one square per simulated interval; only its grid shape changed.
9. Motion: unchanged.

Slop check (app/slop_check.md), round 1 on this build, scored from .site-verify/screenshots/home (contact sheet; desktop-light fold, s06 intervals, s10 record, s12 scope; desktop-dark s12 scope; mobile-light s09 compare) and qa/screenshots (phone-text-250, tablet-text-200).

| ID | Score | Evidence | Fix |
|---|---|---|---|
| T1 | 9 | every screen carries the verdict scale, a chart of this study's counts or the working explorer | none |
| T2 | 10 | jade on lichen; slate and rose only as series | none |
| T3 | 10 | no gradients, glows or glass | none |
| T4 | 9 | jade on the primary action, the selected segment, C and the CoT-Guard series | none |
| T5 | 9 | s06 intervals: each row now carries its number, so the strip leads the section | none |
| T6 | 8 | one panel recipe repeats on most screens | accepted: one card style is the kit's rule |
| T7 | 9 | split notebook layout, no template hero | none |
| T8 | 8 | the three thin sections now fill 58 to 76% at 1440; #seeds still 54% (gate WARN); on the phone #compare has about 190px of ground between controls and case | accepted: one-screen sections at 1440, two-group phone sections |
| T9 | 9 | three weights, tabular figures; chart labels 13 to 14px | none |
| T10 | 10 | one Lucide set | none |
| T11 | 9 | radii 20, 12, 8 | none |
| T12 | 9 | sentence case; headings name their setting | none |
| T13 | 9 | 44px targets; controls before the case on a phone | none |
| T14 | 10 | no illustration | none |
| T15 | 9 | each chart answers one question; the coverage grid is one square per interval | none |
| T16 | 9 | loading skeleton, error with Retry, disabled download until data loads (QA covers each) | none |
| T17 | 10 | one entrance, a reader-started walk | none |
| T18 | 10 | palette contrast and QA's palette check pass in both themes | none |

Verdict: PASS (every tell 8 or more, no B tell under 8), round 1 of 3. Worst three: T8 ground under #seeds and between the phone explorer's two groups, T6 one panel recipe, T9 chart labels at 13 to 14px.

Self-check judgement rows (core/self-check.md): reading measure, paragraphs capped at 70ch; type floor, body 16px, chart text 13px or more; hover is a bonus, nothing hover-only; UI states, loading, error with Retry, disabled export and its success line (QA); edge cases, 200% tablet and 250% phone text pass QA's overflow and squeeze checks (the 250% full-page capture repeats its top past 16,384px, so its lower half was judged by QA's DOM check, not by eye), keyboard reaches the skip link first and the controls before the case, reduced motion shows the static path.

Final lines on the final build (14 Dec, about 19:20 to 19:30; site source unchanged after them), in the required order:

- slop_scan.py src index.html: `0 signs (0 gating *)`
- verify.mjs (qa/site-r6/verify-1.log): `[verify] PASS: 0 failures, 2 warnings` (the warnings: the phone full-page captures repeat past 16,384px; SEO 66 is the deliberate noindex until the site is published)
- taste.sh gate (qa/site-r6/gate-1.log): `GATE: PASS`
- toolkit QA (qa/site-r6/qa-1.log): `QA PASS: 42 passed, 0 failed`

Six-pillar audit (references/visual-audit.md, graded 1 to 4, against UI-SPEC.md) on this build:

| Pillar | Score | Key finding |
|---|---|---|
| 1. Copywriting | 3 | actions name their object (Compare the monitors, Download case record, Retry); the error says what failed and what to do; some headings run long ("Nine-objective comparison and case record for the chosen pair") |
| 2. Visuals | 3 | one focal point per screen (the verdict scale, a chart or the case); icon-only buttons carry aria-label; one panel recipe repeats on most screens |
| 3. Color | 4 | every colour is a token in style.css, none in main.ts or charts.ts; jade only on the primary action, the selected control, C and the CoT-Guard series |
| 4. Typography | 3 | two families, three weights (400, 500, 600); about a dozen sizes once chart text and the display clamp are counted, more than the four the rubric prefers |
| 5. Spacing | 3 | padding and gaps on 8, 16, 24, 32, 48, 64; #seeds fills 54% of its 1440 screen and the phone explorer leaves about 190px between its two groups |
| 6. Experience design | 4 | loading skeleton, one-shot 503 with Retry, explained errors for missing and corrupt data, disabled export until load, storage-denied and corrupt-preference paths, reduced motion, visible focus (all in QA) |

Overall 20 of 24, every pillar 3 or more. Top fixes not taken in this round (each would cost a gate round): shorter headings on #record and #scope, fewer chart text sizes, one more row of content in #seeds.
