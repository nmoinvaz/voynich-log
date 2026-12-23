# T1323: recount of T219 (issue #926)

## Verdict: supported, at T219's 4,000-pair subsample

All 14 deciding values match within 3 Monte Carlo standard errors. Both off beats first off by
at least 0.3 in A and B, with and without near-copy pairs.

The margin depends on the subsample size, which the report does not state. With all pairs, B's
margin is 0.03 and A's is 0.27.

## Values

`Mine` pools 200 runs of the reviewed procedure with my own seeds (10 subsamples of 4,000 pairs,
5 shuffles each). SE is the spread of one run. All rows are in `checks.csv`; none fails.

| Value | Section | Published | Mine | SE |
|---|---|---:|---:|---:|
| whole excess (bits) | A | +0.057 | +0.0595 | 0.0027 |
| whole excess | B | +0.078 | +0.0799 | 0.0031 |
| first off | A | 2.11 | 1.99 | 0.08 |
| first off | B | 1.83 | 1.81 | 0.05 |
| last off | A | 1.75 | 1.66 | 0.05 |
| last off | B | 1.41 | 1.36 | 0.03 |
| both off | A | 2.96 | 2.63 | 0.13 |
| both off | B | 2.37 | 2.30 | 0.08 |
| first two off | A | 2.76 | 2.42 | 0.13 |
| first two off | B | 1.95 | 1.87 | 0.08 |
| no copies: both off | A | 2.08 | 2.04 | 0.12 |
| no copies: both off | B | 2.13 | 2.19 | 0.07 |
| no copies: first off | A | 1.67 | 1.68 | 0.07 |
| no copies: first off | B | 1.73 | 1.76 | 0.05 |

| Margin, both off - first off | Published | Mine | SE | Runs under 0.3 |
|---|---:|---:|---:|---:|
| A | 0.85 | 0.64 | 0.08 | 0 of 200 |
| B | 0.54 | 0.49 | 0.05 | 0 of 200 |
| A, no near copies | 0.41 | 0.37 | 0.08 | 38 of 200 |
| B, no near copies | 0.40 | 0.43 | 0.05 | 1 of 200 |

- The published A figures are high draws. Seed 2 puts both off and first two off 2.6 SE above
  the mean over seeds.
- A's margin without near copies clears 0.3 on average, but 19% of seeds would not.

## Exact checks

- With seeds 2 and 0-4, my code prints all 20 published Voynich figures to their last digit.
- It equals `scripts/t219_core.py`, replayed on the same file, to within 1e-9.
- Words, pairs and every line's glyph tuples are equal.

| Section | Words | Pairs | Pairs, no near copies |
|---|---:|---:|---:|
| A | 11,194 | 9,637 | 9,034 |
| B | 22,996 | 20,530 | 19,539 |

## Subsample size

30 runs each with my own seeds (`sample_2000.json`, `sample_all.json`); the 4,000 rows are the
200 runs above.

| Pairs per estimate | Section | Whole excess | First off | Both off | Margin |
|---|---|---:|---:|---:|---:|
| 2,000 | A | 0.036 | 2.46 | 3.72 | 1.26 |
| 4,000 | A | 0.060 | 1.99 | 2.63 | 0.64 |
| all 9,637 | A | 0.100 | 1.58 | 1.86 | 0.27 |
| 2,000 | B | 0.048 | 2.12 | 3.11 | 0.99 |
| 4,000 | B | 0.080 | 1.81 | 2.30 | 0.49 |
| all 20,530 | B | 0.191 | 1.29 | 1.32 | 0.03 |

The whole-word excess grows with the number of pairs, faster than the cut-down excess, so every
ratio falls toward 1. No B run with all pairs reaches 0.3; A reaches it in 8 of 30, and in 0 of
30 without near copies. With all pairs, both off still leads first off, by less than the bar.

## Unstated steps

Neither `results/t219.md` nor T219's task row states these. Each adopted value is the reviewed
code's. Each alternative is changed alone and run with seeds 2 and 0-4. Columns count the 14
deciding values that still print as published, and those outside 3 SE. Full values are in
`unstated.csv`.

| Step | Adopted | Alternative | As printed | Outside 3 SE |
|---|---|---|---:|---:|
| glyph unit | EVA units (`ch`, `sh`, `cth`...) | single letters | 2 | 4 |
| pages | `f<n>r/v` only | fRos too | 8 | 0 |
| drawing gap `<->` | splits words | joins | 0 | 0 |
| drawing gap `<~>` | removed, joins words | splits | 7 | 0 |
| comma | splits words | joins | 0 | 7 |
| word with other marks | dropped, neighbors pair up | breaks the pair | 0 | 1 |
| word with other marks | dropped | marks stripped | 0 | 3 |
| pair reach | within a line | within a paragraph | 0 | 2 |
| empty cut-down word | one shared value `-` | pair dropped | 2 | 10 |
| near copy | equal or one glyph edit | equal only | 10 | 1 |
| near copy | equal or one glyph edit | none removed | 10 | 3 |
| pairs per estimate | 4,000 | 2,000 | 0 | 14 |
| pairs per estimate | 4,000 | all | 0 | 12 |
| subsamples | 10 | 1 | 1 | 2 |
| shuffles | 5 | 20 | 5 | 0 |
| shuffle scope | second words within the subsample | same page | 0 | 5 |
| shuffle scope | within the subsample | same line | 0 | 13 |
| ratio | ratio of summed excesses | mean of ratios | 5 | 0 |

The MI estimator is the plug-in estimate in bits, minus the mean over shuffles of the second
words. "Shuffle scope: section" is in `unstated.csv` as a check: it equals the adopted scope.

Besides the subsample size, the margin also falls under 0.3 when empty cut-down words are
dropped, and when the shuffle stays inside the line.

## How independent

- The plan was pushed (7d612621) before any count.
- The blind pass (aa551812, `blind.json`) used only the published text. It matched A's words and
  pairs exactly. B differed by 32 pairs: fRos and `<~>`.
- Its guessed baseline, a shuffle of words within the page, was wrong. It gave negative
  whole-word excess (-0.19 A, -0.15 B).
- I then read `scripts/t219_core.py` and its helpers, and committed the adopted counts (0f5161dd)
  before running them. The conventions above are fitted to that code, not found independently.
- Departures from the plan: 200 runs instead of the minimum 100; the margin field and the
  sample-size runs were added after first results. The tolerance and the call are unchanged.
- The negative control (single-letter glyphs) differs from the replay in all 8 values it compares.

## Run

```sh
python -I -B scripts/t1323_recount.py ZL3b-n.txt results/t1323/recount.json
python -I -B scripts/t1323_recount.py ZL3b-n.txt results/t1323/sample_all.json --reps 30 --set sample=all
python -I -B scripts/t1323_recount.py ZL3b-n.txt results/t1323/sample_2000.json --reps 30 --set sample=2000
python -I -B scripts/t1323_compare.py ZL3b-n.txt results/t1323/recount.json <voynich-research> results/t1323
```

Python 3.10.0, one process, below-normal priority, all exit 0. A second run of each gave
byte-identical JSON and CSV. `blind.json` is from the script at aa551812.
