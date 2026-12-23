# T1295 plan: independent recount of T563's measures

Issue #898. Written before any count.

## Read before the counts

`results/t563/{plan.md,t563.md,TEXTS.md}`, F641, the eight `h*_seed780.lines.jsonl` texts, and the plan.md of the tasks
that define the measures (T562, T456, T461, T546, T557, T515). Also seen, outside that list, and recorded here:

- A search of `findings.csv` for T448 printed the rows F538, F540, F541, F545, F546, F547, F551, F586, F588 and F600.
- A search of the plans also printed lines of `results/t448/t448.md`: the "Edge MI excess", "R (edge / within-word)"
  and "Line reset" rows for Voynich A and B and for other texts.

No t563 or t562 output beyond the list, and no code, has been read.

## What is counted

Words are lists of glyphs; a line is one JSON list. Generated symbols are taken as stored.

1. **Edge excess**: mutual information (bits) between the last glyph of a word and the first glyph of the next word in
   the same line, minus its mean when the second glyphs are shuffled among the pairs (T456: pair-shuffle excess).
2. **R**: edge excess divided by the same excess for adjacent glyph pairs inside words.
3. **Split share**: of word types written once, the share that cuts at a glyph boundary into two words each written
   five or more times (T515).
4. **Voynich A and B**: `dl/ivtff/ZL3b-n.txt`, paragraph loci, page variable $L. Glyphs: cth ckh cph cfh ch sh, else
   one EVA character. Words split at `.` and `,`.
5. **Rho**: Spearman, ties by mean rank, p_h against each measure over 20 (dose, seed) points per section.

## Steps

1. Blind pass: the three measures on the eight texts and on Voynich A and B, under the readings above, with 100
   shuffles assumed per estimate and 2,000 generator draws of my own (seed 1295) for mean and standard error. Commit
   and push.
2. Only then open `results/t563/t563.json`, `run.log` and the reviewed code. Each step the plan leaves unstated goes in
   `unstated.csv`; the deciding pass follows the reviewed convention.
3. Run the deciding pass twice and `cmp` the outputs.

## Tolerances

- **Exact**: counts match exactly. Split share is a ratio of counts: it must round to the printed figure (1e-9 where
  the stored value is unrounded).
- **Draw-based** (edge excess, R, when the reviewed code estimates the baseline with shuffles): my estimate from my own
  draws must be within 3 Monte Carlo standard errors of the printed value, plus half a unit of the last printed digit.
  With N the reviewed shuffle count, SE = sd x sqrt(1/N + 1/M), sd the spread of one-shuffle statistics over my M =
  2,000 draws. For R the spread is taken over estimates of N draws each, as sd_N x sqrt(1 + N/M).
- **Replay** (same rows): with the reviewed code's shuffle stream rebuilt from the standard library, the value must
  round to the printed figure (1e-9 where unrounded).
- **Rho**: exact from the table; must round to .969.

## Deciding rows

A draw-based row passes only if both the draw-based and the replay check pass.

- Edge, R and split share of the 8 seed-780 texts against `t563.json`.
- The seed-780 per-seed changes printed in `t563.md` (6 values) and whether seed 780 rises at every dose.
- F641's B p_h .2 seed 780 edge excess, .41082767539500226.
- Voynich A and B edge, R and split share as printed in `t563.md`.
- The six rho values for edge, R and split share, from the stored table with my seed-780 values put in.
- The 24 medians in `t563.md` and F641, from the same table. Seeds 781-784 are not on main, so their entries are the
  stored ones: this checks the aggregation, not those texts.
- F641's two statements that follow from the medians: every seed rises at every step, and the B values nearest Voynich B.

Not deciding: the T448 edge trait's rho; reader shares, classifier controls and byte reproduction of T546 and T557
(generator and reader, out of scope). A recount of seeds 781-784 from branch `sprite/t563`, if run, is exploratory.

## Verdict rule (issue #898)

supported if every deciding value matches; refuted if one fails under the reviewed convention, with a concrete case;
undecided if a check cannot run.
