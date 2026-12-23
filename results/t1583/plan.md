# T1583 plan: recount of T785

[Issue 1186](https://github.com/nmoinvaz/voynich-log/issues/1186). Written before any count.

## What is counted

The nine producers (T086, T127, T157, T201, T294, T363, T365, T373, T386), run unedited
through `scripts/t1583_run.py`, first with their own reader and then with a swapped one.
Beside them the producers of F123 (T126, `t123_126.py`) and F442 (T413f,
`t413f_head_decline.py`), which T785's rule names beside the nine.

## Parse steps

1. Data: `voynich_20261028/data/ZL3b-n.txt` of the research checkout (same bytes as
   `dl/ivtff/ZL3b-n.txt`). Other texts from `~/Source/voynich-log/dl`. WORK is `scripts/`.
2. Swapped reader. When a script opens `ZL3b-n.txt`, each `@ddd;` becomes one private-use
   character. `fullmatch([a-z]+)` admits that character, and the glyph tokenizer counts it
   as one glyph. Everything else stays: brackets take the first reading, `?` and apostrophe
   words still drop, braces are kept or deleted as each producer's own reader does.
3. This applies to every Voynich reader a producer calls (T328's, `zl_lines`, `vx.lines`,
   and the producers' own readers), not only T328's. Latin and other texts are untouched.
4. Logged-era reader: braces and their contents deleted from the file before reading.
   Used where the current reader does not reproduce a logged value.
5. T363 runs its `screen` phase only. F371 rests on it; no solver runs.
6. IT2a has no `@ddd;` code. Its identity under both readers is checked at loader level and
   on the T386 IT2a outputs that can be run in reasonable time.
7. Reproduction first: the own-reader output is compared with the logged result file.
8. Values that may depend on set order run with `PYTHONHASHSEED` 0 to 4.

## Verdict rule and deciding rows

Deciding rows:

- every "New" value in `results/t785/rows.md`, and its "Old" value against my own-reader run;
- the numbers in F882;
- each of the nine findings' verdict labels under its own rule, and the two calls
  (F203 A gap over 3 points; F415 test 4 control-failed in ZL);
- F123, F371 and F373 tables unchanged; IT2a unchanged;
- F442's three control and B values.

Not deciding: numbers in the F882 caveats added by later tasks (3.4, 28-29), values the
logged-era rule asks to report beside, and anything read in T785's report after this table.

supported: every deciding value matches, and gate outcomes and calls follow.
refuted: a deciding value fails, with the case named. undecided: a check cannot run.

## Tolerances

Line and token counts, shares of the text itself, exact expectations, O/E: match to the last
printed digit. Draw-based values: within `4 * sqrt(SE_target^2 + SE_own^2)` plus half the
last printed digit, with N the draw count the producer runs:

| Draw-based value | SE | N |
|---|---|---|
| p (shuffle or permutation) | sqrt(p(1-p)/N) | T127 200, T156/T157 200, T413f 5000, T126 200 |
| p or share at 0, 1 or 1/(N+1) in either run | pooled: pbar = (hits_t + hits_o + 1)/(N_t + N_o + 2) | as above |
| z against null draws | sqrt((1 + z^2/2)/N) | T373 10000, galen 200, planet 100 (Bible 40), abab 1000 |
| mean over random draws | sd/sqrt(N), sd from my run | T157 200, T386 draws and seeds as coded |
| share of random pairs (T294 chance) | sqrt(p(1-p)/n) | n random pairs |
| count of planted hits (abab) | sqrt(count) | one planting |
| bootstrap CI bound | 0.0845 * bootstrap sd | 1000 |

A gate decided by one draw uses the same rule; its outcome (pass or fail) must also match.
Where a value moves across hash seeds, it passes if the T785 value lies inside the range of
the five runs widened by the tolerance.
