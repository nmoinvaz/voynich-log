# T1641 plan: independent recount of T1624

Issue #1244. Written and pushed before any value is computed. "Choice" marks a step the reports leave
open. No decoding: positions of words are measured.

## What has been read

- T1624 `README.md` and `plan.md` (branch `runs/i1227-t1624`), T1607 `README.md` and `plan.md`
  (branch `runs/i1210-t1607`), and the T1607 and T1624 rows of `tasks.csv`.
- Issue #1244 itself.
- Data: the IT2a and GC2a files (first lines and character counts, no word positions) and the `GC`
  table of `results/t442/t442b_tables.json`, a data file both plans name as an input.
- No script of T1624 or T1607, nothing they import, no `results/t1600/` file, no other T1624 output.

So the twin rule of T1600, which the T1607 plan points to, has not been read. It is a choice below.

## Inputs

| File | SHA-256 |
|---|---|
| `dl/ivtff/IT2a-n.txt` | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `dl/ivtff/GC2a-n.txt` | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| `results/t442/t442b_tables.json` | `688e8b0a90b685a3cf8fcdd086b96de4847e9b897b7415c5ac370e8f253bc45f` |

All three match the hashes in the T1624 plan.

## Loader

- A line is one locus whose header is `<page.n,XTy>` with locator `X` in `@ +` and type `T` = `P`.
- Choice: every `<...>` item other than `<->` and `<~>` is removed before splitting (`<!...>`, `<%>`,
  `<$>`, `<@H=...>`). `<->` and `<~>` split words, as do `.` and `,`. Empty pieces are skipped.
- A word with `?` or `!` in its raw form is dropped.
- IT2a: the word is kept as written. It has no `[...]` or `{...}`, so the brace question does not arise.
- GC2a, choice: each `@nnn;` code is kept whole; every other character is replaced by its entry in the
  `GC` table; a character with no entry becomes `?`. A word whose rendering holds `?` is dropped.
- A dropped word leaves the line before positions are counted. A line needs 4 kept words.
- Rightwardness is i / (n - 1) for index i among n kept words. Mid-line words are i = 1 to n - 2.
- Glyph units: `cth ckh cph cfh ch sh`, one `@nnn;` code, else one character.

## Twin pairs

- Counts are of mid-line types over all kept lines. Both types of a pair need 30 or more tokens.
- Choice, ch/sh and t/k: A and B have the same number of glyph units and differ in exactly one unit,
  `ch` in A and `sh` in B (or `t` and `k`), at any position. `cth` and `ckh` are other units.
- Choice, o/qo: A starts with the unit `o` and B is `q` followed by A.
- A word in two twin pairs counts in both.

## Ending strata and D

- The previous word is the piece physically before the token in the line. If it was dropped, the token
  leaves the stratified test, the unstratified test and the endings table.
- Its stratum is its last glyph unit: `y n l r s m o`, else `other`.
- A cell is one twin pair after one stratum, used only if it holds both A and B tokens.
- Stratified D: sum over cells of w (mean A - mean B), over sum of w, w = the cell's token count.
- Choice: unstratified D uses the same tokens (those of used cells), merged per twin pair, weighted by
  that pair's token count.
- Share = stratified D / unstratified D.
- Choice: the "Tokens" column counts the tokens of used cells.

## Null

- 10,000 permutations of A/B labels within cells (stratified) or within twin pairs (unstratified),
  `random.Random(1624)` afresh for each null. p = (1 + permutations at or above D) / 10,001. A tie
  within 1e-12 counts as at D.
- Choice: cells and pairs are taken in sorted order, tokens in file order. A permutation draws the
  smaller label group with `random.sample`.

## Planted control (IT2a, computed before any observed IT2a D)

- s = mean over the tokens of a family's used cells of 1/(n - 1), or 0 for a token at i = n - 2.
  p = .03 / s. p above 1 fails the gate.
- Copy k = 0 to 19, planted: `random.Random("1624:planted:ch/sh:k")` (likewise `o/qo`, `t/k`). Choice:
  one generator per copy permutes the labels in each cell, then moves each A token that is not at
  i = n - 2 right by 1/(n - 1) with probability p.
- Unplanted copy k: `"1624:unplanted:<pair>:k"`, labels permuted only, scored against the manuscript's
  cell-label null.
- A copy passes if its p is below .01, that is at most 99 permutations at or above its D. A planted
  copy's null may stop at the 100th such permutation, which cannot change the outcome.
- Gate: at least 18 planted and at most 1 unplanted pass.
- The o/qo IT2a observed D is not computed: T1624 logs none, and its rule forbids it for a failed gate.

## Outcomes and call

As the T1624 plan: decidable = gate passed and unstratified D above 0 with p below .05. Habit of place:
stratified p below .01 and share .5 or more. Carried: share under .25 or p above .05. Else neither.
Supported if 2 or more pairs are habit of place; refuted if 2 or more carried; control-failed if fewer
than 2 are decidable and 2 or more failed the gate; else undecided if fewer than 2 decidable; else mixed.

## GC2a and other reported values

GC2a twin lists from its own counts; stratified and unstratified D, p and share for the three pairs; the
T1607 statistic (choice: D over twin pairs on all mid-line twin tokens, weighted by each pair's token
count) on GC2a; IT2a previous-ending shares by third `min(2, 3i // (n - 1))`; IT2a D within each of
`y n l r` for ch/sh and t/k; GC2a o/qo stratified null 99th percentile (choice: 9,900th smallest).

## Tolerances

| Kind | Values | Tolerance |
|---|---|---|
| Exact | line, word, token and pair counts, move probability, every observed D, share, ending share | equal to the last printed digit |
| p | every p (all logged at .0001) | 4 sqrt(2 pbar (1 - pbar) / 10,000) + .00005, pbar = (hits_target + hits_own + 1) / 20,002 |
| Planted or unplanted count of 20 | control table | 20 x 4 sqrt(SE_t^2 + SE_o^2) + 0.5; SE = sqrt(p(1-p)/20); if either count is 0 or 20, both SE from pbar = (hits_t + hits_o + 1)/42 |
| Mean planted D | control table | 4 sqrt(SE_t^2 + SE_o^2) + .00005, SE = sd of the 20 copies' D / sqrt(20); before T1624's code is read SE_t = SE_o |
| Single copy D, null quantile | o/qo misses, GC2a q99 | reported, not judged |

Draw counts are 10,000 permutations and 20 copies, as the plan states; they are checked against the
code after the blind table. Nothing here depends on set or dict order: every loop is over a sorted
list or file order. Runs are still repeated under `PYTHONHASHSEED` 0 to 4.

## Deciding rows

The verdict is decided by the IT2a rows: the control table (tokens, move probability, mean planted D,
both pass counts, gate), the IT2a result table for ch/sh and t/k (both D, both p, share, outcome), the
o/qo outcome, the counts 25,726 and 40, and the call. GC2a, the ending shares, the within-ending signs
and the T1607 statistic are reported and do not decide, as in T1624. A gate that turns on one draw is
judged by the count tolerance above.

## Departures from the issue's runner line

Run on macOS with Python 3.14, standard library, one process, `nice -n 10`.
