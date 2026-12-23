# T1041 plan: independent recount of T922 (issue #644)

Committed before any count on the manuscript.

## Sources

Read: results/t922/README.md and plan.md, issue #525, results/t768/plan.md.

For unstated parse steps, also read before this plan: t328 `lines`, t348 `offsets`/`cover`, t357 `ok`/`same_para`/`collect`, t768_echo.py lines 1-110, vx `glyphs` and song_check `TOK`.

Not read: scripts/t922_gate.py, t922_score.py, results/t922/*.csv. They are read only after the recount is pushed.

## Model

Units: lower word k (from 0, not first, not last) with an upper word at index k and a width-one upper partner other than k.
At width w, a word starts at (glyphs before it) + (words before it) * w. The partner is the last upper word with L - U_j + (k - j) w >= 0.

- Moved: the partner at some w in [1/2, 3/2] differs from the partner at w = 1.
- Tied: at w = 1 the lower start equals an upper word start. Counted among moved units.
- Return: some w selects index k. Other: some w selects an index that is neither k nor the width-one partner.
- Outside: inside the upper span at w = 1, and at or past its end at some w.

## Parse (unstated in the plans, taken from the reviewed chain)

- Section is the page header's `$L`. Only `f<n>r/v` pages. Only P loci.
- `[a:b]` takes a. `{x}` keeps x. Other `<...>` tags are removed. `,` splits like `.`.
- A word is kept only if it is all a-z. Glyphs are cth, ckh, cph, cfh, ch, sh, else one letter.
- A `<->` excludes the line only when it falls between two kept words.
- Lines with no kept word are dropped. Line pairs are neighbors in the remaining list.
- A pair is one paragraph: same page, lower line has no `<%>` or `@` marker, upper has no `<$>`.

## Method

`scripts/t1041_recount.py`, standard library, one process, below-normal priority.

1. Exact: `Fraction` widths at every rational crossing, both ends, 1, and each interval midpoint.
2. Cross-check: integer partners at 1/2, 1, 3/2 (times two). The partner is monotone in w, so the two must agree unit by unit.
3. Invented fixtures for tie, off-grid crossing, repeated word, invariance and past end. A variant where a tie goes to the earlier word must fail them.
4. Each parse step is flipped alone to measure its effect.

## Checks

checks.csv holds one row per claim, with failing cases as file:line.
B cells: units, moved and tied must match exactly (7989/1294/1039 and 7686/1142/978). A cells: share to 1 decimal (15.8, 14.6).
Return, other, outside and page counts are reported beside and do not decide.

## Verdict

supported if every deciding check passes; refuted if one fails under this reading, with a concrete case; undecided if a check cannot run.
