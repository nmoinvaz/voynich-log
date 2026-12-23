# T1320 plan: recount of T194

Written before any count. Sources read: issue #923, results/t193_200.md lines 15-21, the T194 row of
tasks.csv, F196 in findings.csv, and the head of dl/ivtff/ZL3b-n.txt (format only).

## What is counted

For Currier language A and B (page header `$L`): lines that are not paragraph-final and whose last
word ends in `m`. For each, the glyphs before that word, against the mean over the paragraph's other
non-final lines of the glyphs before their last word. A sign-flip test on the difference.

## Parse (primary reading)

1. Input dl/ivtff/ZL3b-n.txt (SHA-256 bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc).
2. Page header `<fNx>` gives `$L`. Pages without `$L` are skipped.
3. Keep loci whose type starts with P (P0, P1, Pt, Pb, Pc).
4. `<%>` opens a paragraph and `<$>` closes it. A paragraph does not cross a page. The line holding
   `<$>` is paragraph-final and is left out, both as a test line and as a comparison line. A P locus
   outside any `<%>`...`<$>` span belongs to no paragraph and is skipped.
   (Added after the first script run stopped on such a line, before any count was produced.)
5. `<->` and `<~>` become a word break. All other `<...>` markup is removed.
6. `[a:b]` takes the first option. Braces and apostrophes are removed. `@nnn;` is one glyph. `?` is
   one glyph.
7. `.` and `,` split words. Empty words are dropped.
8. Glyphs: `cth ckh cph cfh ch sh` count one each, every other EVA character one each.
9. A test line needs at least one other non-final line in its paragraph. Comparison lines include the
   other final-m lines.
10. Columns: n = test lines; "Glyphs before it" = mean over test lines; "Other lines" = mean over test
    lines of each line's comparison mean; Change = first mean / second mean - 1.
11. Sign-flip: unit is the test line, difference d = own count - comparison mean, statistic |sum d|
    (two-sided), 10000 draws, random.Random(1320), p = (hits + 1) / (draws + 1).

## Listed readings

Each step may take any option. A reading is one option per step. The first option is primary.

| Step | Options |
|---|---|
| glyph | benched (step 8); eva (every character); runs (benched, and a run of `i` or of `e` is one) |
| uncertain | first; second |
| comma | split; join |
| drawing | break; join |
| unknown `?` | count; drop the character |
| title lines Pt | keep; remove, and the last remaining line becomes paragraph-final |
| one-word lines | keep (0 glyphs before); remove |
| comparison lines | all other non-final; only those not ending in `m` |
| change | ratio of means; mean of per-line ratios (comparison mean > 0 only) |
| flip unit | line; paragraph (sum of its d); page (sum of its d) |
| sides | two; one (in the direction of the observed sum) |
| p estimator | (hits+1)/(draws+1); hits/draws |

The last three touch only p. p is computed for the primary reading and for every reading whose eight
count and change values all match.

## Tolerances

- n: exact.
- Means: equal T194's value at one decimal (half-unit of the printed digit).
- Change: equal at one decimal of a percent.
- p: |p - T194| <= 3 * sqrt(p(1-p)/10000), with my p, plus half a unit of T194's last printed digit
  (0.00005 in the table, 0.0005 for F196's .065, 0.005 for F196's .37).

## Deciding rows

- The ten table values of results/t193_200.md lines 19-20: n, glyphs before, other lines, change and p
  for A and B.
- F196's four restatements: A change and p, B change and p.
- The stated verdict: neither language reaches squeeze (>= +5% with p < 0.01) or filler (<= -5%).

## Decision rule

- supported: one listed reading matches every deciding value.
- refuted: some deciding value fails under every listed reading; a concrete case is given.
- undecided: a check cannot run. Also if every value matches under some reading but no single reading
  matches all of them, since the issue's rule does not cover that case.
- A tolerance that proves too tight is still reported as a failure and is not changed.
