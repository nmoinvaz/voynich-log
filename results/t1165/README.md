# T1165: independent recount of T575

**Verdict: supported.** Every exact value matches (layout, Voynich B, seed 0 of (a)) and every
draw-based value is inside the plan's tolerance. Controls pass and +.0132 sits inside (b)'s
P5 to P95 [+.0043, +.0175], so T575's "explained by topic" follows from its stated rule once the
parse conventions in the table below are taken from the reviewed code.

Runner: surface-laptop-4, Python 3.10.0, standard library, one process at below-normal priority.
Branch `runs/i768-t1165`. Plan: `plan.md` (committed first). Every row: `checks.csv` (58 rows, 0 FAIL).

## Results

| Check | T575 | Recount |
|---|---|---|
| B pages / paragraphs / tokens / max | 82 / 478 / 22,996 / 368 | 82 / 478 / 22,996 / 368 |
| Latin books / chapters / verses | 66 / 1,189 / 31,211 | 66 / 1,189 / 31,211 |
| Voynich B across / within pairs | 281 / 913 | 281 / 913 |
| Voynich B JSD across / within | .1988 / .1857 | .1988 / .1857 |
| Voynich B effect, p | +.0132, .0023 | +.0132, .0023 |
| Seed 0 of (a): pairs, effect, p | 303/1209, +.0014, .3255 | 303/1209, +.0014, .3255 |
| Control (a): p < .05 on at most 2 of 20 | 1/20 | 1/20 |
| Control (b): p < .05 on at least 10 of 20 | 12/20 | 12/20 |
| (a) mean, P5, median, P95 | -.0000, -.0048, +.0004, +.0051 | -.0000, -.0048, +.0004, +.0051 |
| (b) mean, P5, median, P95 | +.0116, +.0043, +.0122, +.0175 | +.0116, +.0043, +.0122, +.0175 |
| (b) p < .05, p < .01 | 12/20, 9/20 | 12/20, 9/20 |
| Exploratory (b2) mean, P5, median, P95, p < .05 | +.0116, +.0034, +.0113, +.0212, 13/20 | the same |
| Sections H, B, S, T, C (pages, pairs, effect, p) | README table | all five rows equal |

The judged set uses the plan's seeds (`random.Random(575+s)`, null seed 453). My conventions for the
draw order and the shuffle match the reviewed code's, so the draw-based values equal T575's to four
decimals. That is agreement of method and stream, not an independent draw. The independent check is
the replicate comparison below.

### Independent draw check (extra, not in the plan's rule)
Forty reseeded 20-seed sets per arm (`random.Random(575 + s + 1000 r)`, r = 1..40, effects only).
T575's value against the replicate mean, in replicate SDs:

| Arm | Mean | P5 | Median | P95 |
|---|---:|---:|---:|---:|
| (a) | z +0.90 | z +1.35 | z +1.09 | z -0.14 |
| (b) | z +0.57 | z -0.26 | z +1.15 | z -0.28 |

All eight are inside 3 SD. Across the 40 sets (b)'s pooled P5 and P95 are +.0048 and +.0180, and
+.0132 lies inside them as well. Tolerances in the main table are plan.md's: 3 SE, with SE from
my 20 effects (means), the spread over the 40 sets (percentiles, min, max) or a binomial
(counts, p). The wider reading (SE x sqrt 2) passes every row too (`checks.csv` notes).

### Disagreements with T575's text
- Median paragraph size: the plan says 38. The 478 sizes have middle pair 37 and 38, so the median
  is 37.5. Reported as 38 by taking the upper middle. No other value is affected.
- The plan says section C has 4 pages; its README table and the data have 3.
- None of the numbers in T575's README disagrees with the recount.

## How independent

- Blind pass (`blind_layout.txt`, committed before any reviewed script was read): B layout from the
  plan text alone. It got pages 82, median and max right, and paragraphs 478 only by starting a
  paragraph at the two `@P0` lines that carry no `<%>`. It did not reach 22,996 tokens under any
  comma, gap, bracket, brace, `@NNN;`, `?` or apostrophe handling tried (23,149 nearest by plan).
- Before writing plan.md I read `results/t556/plan.md` (a document). No script was read before the
  blind pass.
- After the blind pass I read `t575_topic.py`, `scorecard.py`, `t130_133.zl_lines`, `t492_swaps.py`,
  `t453_disk.py`, `t459_hands.py`, `t448_abbreviated_latin.norm`, `song_check.TOK` and
  `slot_types.bible`. `scripts/t1165_recount.py` is my own code of those semantics. It imports none
  of them. The parse, window, wrap and null conventions below are therefore taken from the reviewed
  code, not independently confirmed. The measure (JSD across minus within) and the arms were not
  blind either: the plan names helper functions rather than defining them.
- The headline reproduces under the convention the reviewed code uses. It is not stable under
  every reading (see rows 1, 2, 5 and 9): drop the word filter and Voynich B falls to +.0091,
  p .0682.

## Unstated steps

Each row: what the plan leaves open, what I took (from the reviewed code), and the measured effect of
the other reading (`unstated.csv`; the Voynich and seed-0 columns use 10,000 draws).

| # | Step | Taken | Other reading: effect |
|---|---|---|---|
| 1 | Which words count | whole word matches `[a-z]+`; drops `?`, `'`, `@NNN;` words | keep all: tokens 23,143, within 956, Voynich +.0091 p .0682, seed 0 -.0028 |
| 2 | `@` locus marker | starts a paragraph | not: 475 paragraphs, pairs 282/919, +.0141 p .0012 |
| 3 | `{...}` | content kept | dropped: tokens 23,039, +.0135 |
| 4 | `<->` | word break | glued: tokens 22,782, Voynich same, seed 0 +.0027 |
| 5 | `,` | word break | not: tokens 19,927, +.0093 p .0596 |
| 6 | `[a:b]` | first reading | second: tokens 22,980, +.0141, seed 0 -.0014 |
| 7 | JSD base | 2 | natural log: +.0091, seed 0 +.0010 |
| 8 | Latin `norm` | lowercase, j to i, v to u, drop non a-z, then k,y,z to c,i,s | no j/v map: seed 0 +.0018 |
| 9 | Width scale | 1.1448 = mean Latin word length (first 20,000) / mean B word glyphs | none: seed 0 pairs 342/1527, -.0022 |
| 10 | Null draw | `random.sample` per mixed page, seed 453 | shuffle: Voynich p .0037 (draw noise) |
| 11 | p formula | (1 + hits) / (draws + 1) | hits / draws: .0022 |
| 12 | Paragraph median | 37.5 | plan prints 38 |
| 13 | Window | 30 glyphs (ch/sh/cth/ckh/cph/cfh as one); across = last 30 of the previous paragraph's lines after the first against first 30 of this paragraph's lines after the first; within = last 30 up to line a vs first 30 from line a+2; paragraphs of 3 or more lines, both windows full | not toggled; counts 281/913 and 303/1209 pin it |
| 14 | Skeleton and wrap | per paragraph (tokens, mean glyphs of non-final lines); greedy fill at that width x scale | not toggled |
| 15 | Draws | (a) `randrange(0, len - need + 1)`; (b) paragraphs by size descending then page order, `choice` over sorted eligible unused chapters | replicates (40 sets) give the spread |
| 16 | Section of a page | `$I` of the page header (H, B, S, T, C) | not toggled |

Row 1 is the largest. My blind token count disagreed with 22,996 because of it.

## What ran
All stages exit 0 (`layout` 14 s, `judged` 201 s, `explore` 121 s, `reps` 342 s, `toggles` 188 s).
Commands, from the worktree:

    py -3.10 -I -B scripts/t1165_recount.py DL OUT {layout|judged|explore|reps|toggles}
    py -3.10 -I -B scripts/t1165_compare.py results/t1165/run1 results/t1165

Raw output: `results/t1165/run1/`. Second run, same commands into another folder: all five files byte-identical (`cmp`). SHA-256 prefixes:

    bffefe0c6bed5927  layout
    447aaa4066c9aae1  judged
    f30053c8927f9632  explore
    9345bd7ecea26bd8  reps
    73198d79dc2f23a3  toggles

An earlier pair of runs differed in the last float digit (set order in the JSD sum under hash randomization). `jsd` now sorts its keys, and both runs above are from that fix; the earlier outputs were discarded.
