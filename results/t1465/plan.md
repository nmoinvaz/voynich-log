# T1465 plan: does an independent recount reproduce T418d's and T418d2's squeezed-space test?

Written before any count. Sources used for the rule: results/t418d/t418d.md, results/t418d2/t418d2.md, T418's task row, F452, and the T1465 task text. Nothing else.

## Question

Scribe process: did the scribe squeeze words together nearing the right margin, read from where the transcriber marked a doubtful space (a comma in ZL)? The recount asks whether the reports' values follow from their stated rules.

## What the reports state

- Gaps are the spaces between adjacent words of non-final paragraph lines (a paragraph's last line is left out of the scored rows).
- Positions: k1 = the space before the line's last word, k2 = the space one word earlier, mid = other spaces of the line.
- An uncertain space is a ',' in the ZL line text. IT2a has no such marks after its locus.
- Statistic: Mantel-Haenszel (MH) odds ratio of 'uncertain' for k1 (and k2) against mid gaps. T418d strata: context only (left last glyph x right first glyph x right word length), pages pooled. T418d2 strata: the same context inside each page.
- Interval: pages resampled (T418d docstring 1000 draws, control runs 500; T418d2 draw counts not stated).
- Also: hi / lo fill (k1 OR in fuller against less full lines) and its ratio with interval; short paragraph-final lines apart.
- Controls: T418d negative = marks shuffled within page and context stratum, 10 runs, "supported" in 3. T418d2: negative, squeeze plant, position-only plant, 10 runs each, per transcription; bars negative <= 1, squeeze plant >= 8, position-only <= 2.

## Unstated steps (my initial conventions; the unstated-steps table in README.md records what each turned out to be)

Fixed before counting, in this order of preference. Where a logged count (gaps 19,465 ZL; A 4,834; B 14,631; short paragraph-final lines 825; IT2a 18,836 / 4,389 / 14,447 / 755) does not come out, I step down the list one variant at a time and say so. Selecting a variant on the logged counts is a fit to the target and is labelled as such.

| Step | First choice | Variants tried in order |
|---|---|---|
| Lines | locus type starting with P, in pages with $L=A or B (pages with other/no $L left out) | include all P lines |
| Paragraph-final line | line ending in `<$>` | line whose start marker is '=' |
| Comments `<!..>`, `<%>`, `<$>` | removed | |
| Alternatives `[a:b]` | first alternative | second |
| `{..}` | letters deleted (T418-era loader per task text) | letters kept |
| `@NNN;` | one glyph | |
| `?` | one glyph (word kept) | word dropped |
| `'` | deleted | one glyph |
| Glyph units | cth ckh cph cfh ch sh as single units | plain letters |
| `<->`, `<~>` | break: words either side stay separate, no gap formed across it | plain space gap; |
| Comma | an uncertain space between the words it joins | |
| Minimum words per line | 5 (so k1, k2, first and a mid gap exist) | 4, 3 |
| First gap of a line | left out of mid | kept |
| k2 | the gap before the penultimate word | |
| Right word length stratum | exact glyph length capped at 8 | cap 6, cap 10, bins 1-2/3-4/5-6/7+ |
| Fill (hi / lo) | line glyph count (including separators) at or above the median of the page's scored lines = hi | mean, paragraph median |
| Plants | see Controls | |

## Rows and what decides

Deciding rows (follow from the stated rules, not exploratory):

1. IT2a carries no uncertain-space marks (comma count after the locus; zero) and ZL carries them (count printed in the reports: 2,749).
2. Gap counts per text and group where the reports print them (ZL 19,465 / A 4,834 / B 14,631; IT2a 18,836 / 4,389 / 14,447; short paragraph-final 825 / 755). Exact.
3. Control outcomes: T418d negative reading count (3 of 10, bar <= 1); T418d2 negative 0, squeeze plant 7, position-only plant 0 of 10 (ZL), and IT2a 10/10 degenerate "supported" (inf rows); the control-failed call.
4. The call: control-failed, so ZL's scored rows are exploratory.

Exploratory rows (checked, do not decide): ZL OR k1 2.24 (1.68 to 3.01), k2 1.03 (.78 to 1.32), A 2.66 (1.40 to 5.82) / B 2.16 (1.58 to 3.02), rates .070 / .076 / .130, hi / lo fill 2.44 / 1.87 ratio 1.30 (.56 to 2.91), paragraph-final lines .08 to .09 against .13, T418d negative OR range 1.38 to 1.57, hi / lo ratio range 1.16 to 1.44, control table rows by run.

## Tolerances

- Exact: counts, rates, shares, odds ratios to their last printed digit (MH OR is deterministic for fixed strata).
- Draw-based interval ends: my SE_own from 5 reruns of the same estimate with different seeds at the same draws (500 draws for control rows, 1000 for the Voynich rows, as the reports state). SE_target = SE_own x sqrt(own draws / target draws) with the target at the stated draws (T418d docstring 1000, controls 500). Tolerance = 4 x sqrt(SE_target^2 + SE_own^2) + 0.005 (half the last printed digit, .01).
- Control counts over 10 runs: pooled-p rule: pbar = (hits_target + hits_own + 1) / (n_target + n_own + 2), SE_diff = sqrt(2 x pbar(1-pbar)/10) for 10 vs 10; tolerance 4 SE_diff + .05. This is very loose at n = 10. To make the call meaningful I also run 200 draws of each control (labelled extra) and judge the call by whether my rate makes "negative <= 1/10" fail or the plant "8+/10" fail, as logged.
- Reading rule (supported / undecided): supported when OR k1 interval excludes 1 from below and the hi / lo ratio interval excludes 1 from below; the reports do not state it, inferred from their tables.
- Rows depending on Monte Carlo draws: all intervals, all control counts. Odds ratios and counts are exact.

## Controls (run first, output kept)

- T418d negative: ZL, shuffle marks within page x context stratum (all scored gaps), score with context-only strata (pages pooled), 10 runs, 500 draws, seeds from Random(1465).
- T418d2 negative: same shuffle, page x context strata.
- Squeeze plant (size not in the reports; mine): after the shuffle, unmarked k1 gaps in hi-fill lines get a mark with probability d, d set so the expected hi-fill k1 odds ratio matches the logged Voynich hi value (2.44). Position-only plant: the same d on every k1 gap regardless of fill.
- IT2a rows: no marks, so every OR is degenerate; report that.

## Verdict rules

supported if every deciding value matches under the above and the control-failed call follows; refuted if a deciding value fails under that reading, with the concrete case; undecided if a check cannot run. If a logged value reproduces only under the older loader (`{..}` deleted), judged under it and the committed-loader values reported beside.

## Run

`cd <scratch> && nice -n 10 python3 -I -B -u scripts/t1465_recount.py <ivtff dir> <out dir>`; Python 3 standard library only; one process; two runs byte-identical (sha256 of outputs compared). Solver not used.
