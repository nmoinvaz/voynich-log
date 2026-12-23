# T1430: independent recount of T129 (DFA of word length, ZL3b A and B)

**Verdict: supported**, under the loader as it ran when T129 was logged (letters inside `{...}` deleted, before T796) and T129's own 13-point scale set. Under the committed loader the units and alphas differ slightly and the call still holds.

Two runs of every script are byte-identical (`diff -r run1 run2`; checks.csv identical). Run time about 3 minutes each, one process, nice 10.

## Deciding rows (logged loader, 13 scales)

| Row | Printed | Own | Result |
|---|---:|---:|---|
| A units | 11,232 | 11,232 | match |
| B units | 23,039 | 23,039 | match |
| A alpha | 0.590 | 0.5900 | match |
| B alpha | 0.595 | 0.5949 | match |
| Shuffled A alpha | 0.525 | mean of 400 draws 0.5212 (sd per draw 0.0097) | within tolerance 0.0392 (diff 0.0038) |
| Call: both nearer Vietnamese than chant | A 0.020 vs 0.104; B 0.025 vs 0.099 | | follows |
| Call: Vietnamese is nearest language | | | follows |
| Both Voynich alphas above shuffled | | 0.590, 0.595 vs 0.521 (about 7 sd per draw) | follows |

Shuffled-A tolerance: the reviewed code ran **one** draw (`random.Random(1).shuffle`, scripts/t127_129_092.py:72), so SE_target is the one-draw sd 0.0097 and the tolerance is 4*sqrt(SE_target^2+SE_own^2)+0.0005 = 0.0392. If the target had been a 400-draw mean the tolerance would be 0.0032 and the diff 0.0038 would fail; the report does not say which, the code does. My own seed-1 shuffle reproduces 0.525 exactly, but it uses the same RNG call as the reviewed code, so it is not an independent check. The call depends on Monte Carlo only through the shuffled row, and not through the 0.590 and 0.595 comparison with chant.

## Beside: committed loader (letters in `{...}` kept, scripts/vx.py:37)

| Row | Printed | Own |
|---|---:|---:|
| A units | 11,232 | 11,194 |
| B units | 23,039 | 22,996 |
| A alpha | 0.590 | 0.5915 (0.592) |
| B alpha | 0.595 | 0.5932 (0.593) |

The call is unchanged (A 0.022 and B 0.023 from Vietnamese, about 0.10 from chant). The shuffled single draw becomes 0.506.

## Unstated-steps table

Task row and F126 state only "word length in glyph units, DFA over scales 4 to 256". My blind baseline (all locus types, glyph units, power-of-two scales 4 to 256, braces deleted) gave A 11,605 and B 24,067 units and alphas 0.604 and 0.614, so it did not reproduce. The steps below were taken from the reviewed code after my counts were frozen (counts_first.txt, sha256 in order.txt).

| Step | Reviewed code's convention | Where | Effect if taken otherwise |
|---|---|---|---|
| Lines used | paragraph lines only (locus type `P`); labels (`L`) and circular text (`C`) dropped | scripts/vx.py:33 | blind all-locus count exceeds the printed by 373 (A) and 1,028 (B) with the word filter also off |
| Word filter | keep a word only if it matches `[a-z]+`; drops words with `?`, `@NNN;` or `'` | scripts/vx.py:38 | A +47 and B +72 for `?` alone |
| `{...}` | letters deleted in the logged run; kept in the committed loader | scripts/vx.py:37 | units 11,194 and 22,996; alphas 0.592, 0.593 |
| `[a:b]` | first alternative | scripts/vx.py:36 | small, not needed for the match |
| `,` | word separator | scripts/vx.py:37 | joining gives 10,792 and 22,374 units |
| `<->` | word separator | scripts/vx.py:36 | |
| `<~>` and other tags | removed, neighbors joined | scripts/vx.py:37 | |
| Glyph units | `cth ckh cph cfh ch sh` one glyph, else one letter | scripts/song_check.py:22 | |
| Series | all words of a language in file order; lines and pages concatenated | scripts/vx.py:44 | |
| Scale set | 13 scales 4, 6, 8, 12, 16, 24, 32, 48, 64, 96, 128, 192, 256 | scripts/t127_129_092.py:19 | power-of-two scales (7) give 0.592 and 0.601, not the printed values |
| DFA form | cumulative sum of mean-subtracted lengths, non-overlapping windows from the start, linear detrend, F = sqrt(mean of window variances), OLS slope of ln F on ln s | scripts/t127_129_092.py:19-28 | alternatives in grid_dfa.csv move alpha by up to 0.01 |
| Shuffled A | one draw, `random.Random(1)` on the A series | scripts/t127_129_092.py:72 | |

The report and task row leave the loci filter, the word filter, the scale set and the shuffle draw count unstated. These are plan defects, not failing checks. The exact printed values reproduce only with the 13-scale set, so "scales 4 to 256" alone does not define the exponent.

## Findings for the coordinator

1. F126 was not among T796's eight reruns. T129's series comes through `vx.voynich`, which now keeps brace letters, so rerunning the committed script gives A 0.592 and B 0.593 on 11,194 and 22,996 units, not the logged 0.590, 0.595, 11,232, 23,039. The verdict is unchanged.
2. The exploratory fit step (finding which conventions hit the counts) used the printed counts as targets. Only the counts and alphas of the final reading agree with T129 beyond that fit; the 13-scale set and the loader were then read from the code, not fitted.

## Files

- `plan.md`, `order.txt` (hashes), `counts_first.txt` (frozen blind counts)
- `checks.csv`, `run1/`, `run2/` (grid_parse.csv, grid_dfa.csv, baseline.txt, shuffle.txt, pass2.csv)
- scripts: `t1430_recount.py` (blind baseline and grids), `t1430_recount2.py` (reviewed conventions), `t1430_checks.py`, `t1430_explore*.py` (exploratory fit of unit counts, not scored)
