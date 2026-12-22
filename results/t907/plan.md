# T907 plan

Hypothesis: T889's S, L, D and p follow from its stated rule (tasks.csv T889, results/t889/plan.md,
README.md), recomputed without its code.

Independent reader: reads only the rule and the two T889 documents. T889's script is opened only after
the recount, and only to read off unstated parse steps.

## What is recomputed (own parser, scripts/t907_recount.py)

- Recipe pages: `$I=S` in the page header, ZL3b and IT2a.
- Paragraph: `<%>` to `<$>` over P loci. First reading of `[a:b]`. A rare-glyph code (`@254;`) is one unit.
- Head key: first two EVA units of the paragraph's first word, after dropping a leading single
  gallows (k t p f). A bench gallows (cth ckh cph cfh) is the unit `ch`. Drawing gaps are word spaces.
  The recount's own reading of unstated steps is fixed in the script header before the first count.
- Line-2 key: same function on the first word of line 2, for paragraphs that have a line 2.
- S: consecutive equal keys in file order. L: the same on line-2 keys.
- Expected: sum v(v-1) / n, exact.
- D = (S - E_S) - (L - E_L) * (n-1)/(m-1).
- Null: independent exchanges of head keys and line-2 keys. p_S is one-sided (>=); p_D one-sided (>=).
  Draws: 2,000,000 per reading (T889 used 100,000), so Monte Carlo error is about 1/4 of T889's.

## Checks (checks.csv)

Counts n, m, S, L must match exactly. E_S and E_L to 1 decimal. D to 1 decimal. p within Monte Carlo
error: |p_mine - p_T889| <= 3 * sqrt(p(1-p)/100000) + 3 * sqrt(p(1-p)/N_mine).

## Decision

- supported: every decisive number (n, S, E_S, p_S, L, E_L, D, p_D, both readings) reproduces, with
  unstated steps taken from T889's code and listed.
- refuted: a decisive number fails under that reading; the case is named with file:line.
- undecided: a check cannot run.

A plan gap in T889 is reported in the unstated-steps table. It is not a failing check.

## Calls that depend on Monte Carlo

p_S and p_D. E_S, E_L, n, m, S, L, D are exact. p_S is also cross-checked on a second seed.

## Controls

(1) Hand check of the key function on a fixed list of words (pchedal, cthar, ?ar, @254;ab, ...).
(2) A synthetic sorted list: the pair count must exceed the exchange mean at p < .001.
(3) Shuffled-key null: the mean of S over 20,000 draws must match E_S to 2 decimals.
Controls run first; the manuscript is scored only if they pass.

No head is read. No decoding.
