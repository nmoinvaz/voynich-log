# T1349 · Recount of T709: plan

Issue #952. Written before any count. Solver at 73d38a1c (built, not used).

## Independence

Read so far: `results/t709/plan.md`, `README.md`, `tables.md`, T709's `tasks.csv` row, F797, issue
#952, and the raw IVTFF files. No `t709`, `t646`, `t637`, `t653` or `t369` script, log or report.

A Mac mini handover note in the agent's memory was read at start. It states parse conventions from
other recounts (T1324, T1325): ch, sh and benched gallows as one glyph, and P loci only.

The first pass uses the guesses below. It is committed and pushed before any reviewed code is read.
Misses are expected where the three allowed files leave a step open.

## What is counted

1. Three-way counts per section: ZL lines, missing, same, differ, same-to-differ, differ-to-same.
2. Per section, class and reading: pages, lines, words, ending link R.
3. GC−ZL and IT−ZL differences in R, with paired page intervals.
4. Boundary events on differing lines for the three reading pairs: total, exact, changed, split,
   merge, complex. Final glyphs of split and merged parts.

## Parse steps (first pass)

- Page language is ZL's `$L`. Keep A and B pages.
- A line is a locus whose type letter is P (any P subtype). Lines align by page and line number.
- Drop `<!…>`, `<%>`, `<$>` and `<@…>`. `<->` and `<~>` are word boundaries. So are `.` and `,`.
- `[a:b]` takes the first reading. `{…}` drops the braces. `'` is dropped.
- A ZL or IT2a token with any character outside a–z is unreadable. It keeps its slot in the count.
- GC2a: learn one EVA string (0 to 4 letters) for each v101 character or `@nnn;` code. Use a
  monotone alignment against ZL3b and IT2a tokens, on lines with equal token counts, repeated until
  stable. `?`, `*` and codes never seen in training make a token unreadable.
- Glyphs: cth, ckh, cph, cfh, ch, sh are one glyph each. Every other letter is one glyph.
- Counts agree when all three token counts are equal. Every other common line differs.
- T646's readable counts are read as ZL3b against GC2a, readable tokens only.
- Exact line: every token of both readings readable and the glyph sequences equal. Split the line at
  shared boundaries. 1 word to 2 is a split, 2 to 1 a merge, any other unequal or shifted part
  complex. Changed counts exact lines with at least one event.
- Internal is the last glyph of the first part, last is the last glyph of the second part, both in
  the reading that has two words.

## Ending link (first pass)

- Words are readable tokens. Neighbors are adjacent readable tokens on one line. A drawing gap or an
  unreadable token breaks the pair.
- Division: soft EM over the cut point, P(word) = sum of P(initial)·P(ending), cut 1 to n−1. A
  one-glyph word is its own initial with an empty ending. Fit on all readable words of the three
  readings per section, 30 iterations, random start. Then take each word's best cut.
- Drop neighbor pairs that are identical or one glyph edit apart.
- Link: mutual information between neighboring endings. Within: between initial and ending of a
  word. Each subtracts the mean over 20 shuffles of the second member within the page.
- R = link excess / within excess, mean over seeds 368–377.
- Bootstrap: whole pages with replacement per section and class, `random.Random(709)` restarted per
  cell, same multiplicities for the three readings. 2.5% and 97.5% linear percentiles.
  200 draws in the first pass, for cost.

The judged pass takes T709's convention for every step left open, and 2,000 draws.

## Tolerances

Exact values must match exactly: every count in items 1, 2 (pages, lines, words) and 4.

Draw-based values (R, differences, bounds) match when

    |T709 − mine| ≤ 4·sqrt(SE_target² + SE_own²) + half the last printed digit

The half digit is .0005 for F797 and .0000005 for `tables.md`.

- SE_perm: standard deviation of the point value over 10 independent replicates, each with new split
  seeds and new shuffles (first replicate is the reported one).
- SE_boot: standard deviation of an interval bound over 200 resamples of my own bootstrap draws.
- Point values: SE_own = SE_target = SE_perm.
- Bounds: SE_own² = SE_boot² + SE_perm². SE_target² = SE_boot²·(own draws / 2000) + SE_perm².

## Deciding rows

F797's numbers, judged under the reviewed convention:

| Section | Class | Quantity | F797 |
|---|---|---|---|
| A | agree | GC−ZL, low, high | +.011, −.009, +.032 |
| A | differ | GC−ZL, low, high | +.040, +.021, +.079 |
| A | differ | IT−ZL, low, high | −.018, −.043, +.016 |
| B | agree | GC−ZL, low, high | +.003, −.003, +.009 |
| B | differ | GC−ZL, low, high | +.024, +.016, +.035 |
| B | differ | ZL to GC splits, merges | 693, 62 |

The reading, also deciding:

- On agreeing lines the GC−ZL and IT−ZL intervals include 0, in A and B.
- On differing lines the GC−ZL interval lies above 0, in A and B.
- In A on differing lines the IT−ZL interval includes 0.
- T709's A rule gives spacing-dependent.

Everything else in `tables.md` is reported beside and does not decide. The frozen natural ranges are
quoted from earlier work and are not recomputed.

## Verdict

The issue's rule: supported if every deciding value matches and the reading follows. Refuted if one
fails under the reviewed convention, with a concrete case. Undecided if a check cannot run.

## Run

Python 3.14 standard library, `-I -B`, one process, `nice -n 10`. Self-checks on a split and merge
example, and on page-weighted mutual information against direct counting with a repeated page. Two
runs compared with `cmp`.
