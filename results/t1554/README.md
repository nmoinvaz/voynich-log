# T1554: recount of T289 (near-the-pen scribe who joins words)

**Verdict: supported.** All 34 deciding values pass under the reviewed code's convention, and the call follows:
best J is 0 and T289 is not supported.

| Value | T289 | Recount |
|---|---|---|
| S79 misses, seed 1, J 0/.02/.04/.08 | 4/5/5/8 | 4/5/5/8 |
| Hapax split, seed 1, same J (%) | 35.7/32.9/31.9/29.7 | 35.7/32.9/31.9/29.7 |
| S79 misses, seeds 21 to 23 | 5/5/5 | 5/5/5 |
| Hapax split, seeds 21 to 23 (%) | 34.5/35.0/35.0 | 34.5/35.0/35.0 |
| Hapax split, Voynich B (%) | 41.4 | 41.4 |

`checks.csv` has 162 rows. One fails, and it does not decide: F291 says the scribe without joining "makes 35%" of its
hapaxes split. I compared that with seed 1, which gives 35.7%. The test seeds give 34.5 to 35.0%. Every other value
that comes from T289's report prints digit for digit.

## The blind pass

The blind pass (`blind_*`) was committed and pushed before any T289 code was opened. It reaches the same best J and
call, but 13 of 158 rows fail, two of them deciding:

| Deciding row | T289 | Blind | Tolerance |
|---|---:|---:|---:|
| S79 misses, seed 1, J 0 | 4 | 5 | 0.5 |
| S79 misses, seed 1, J .08 | 8 | 9 | 0.5 |

The tolerance is 0.5 because the test seeds show no spread in the miss count, so the rule set before the counts is as
tight as it can be. These rows are judged under the reviewed convention, as the brief says. The tolerance was not
changed. `unstated.csv` lists the steps that differ and what each does alone.

## What ran

From the worktree root, with `E="env PYTHONHASHSEED=K nice -n 10 python3.14 -B -s"`:

| Command | K | Exit |
|---|---|---:|
| `$E scripts/t1554_recount.py results/t1554/blind_hK.json` | 0, 0 again (`h0b`), 1 to 4 | 0 |
| `$E scripts/t1554_reviewed.py results/t1554/reviewed_hK.json` | 0, 0 again (`h0b`), 1 to 4 | 0 |
| `$E scripts/t252_joins.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible "$PWD/unused" ~/Source/voynich-log/dl` | 0 | 0 |
| `$E scripts/t1554_effects.py results/t1554/effects.csv` | 0 | 0 |
| `nice -n 10 python3.14 -B -s scripts/t1554_checks.py results/t1554` | unset | 0 |

`cmp` of `h0` against `h0b` (JSON and log) passed for both builds. `t252_joins.py` reproduces the cipher-model
(5.4, 9.3%) and Latin (1.2, 2.3%) figures that F291 cites. One seed takes about 9 s.

Across hash seeds 0 to 4 no value in `checks.csv` changes. Outside those rows, the word-order measure moves the miss
count of one spread-only run (reviewed build, J .04, seed 21).

## Departures

- The first command of the session also asked for `results/t289.log`. It was refused before anything ran. No log was
  opened at any point.
- Before the counts, a search of `findings.csv` also showed F288 to F290 and part of the T796 finding, which the brief
  does not list. None holds a T289 value.
- The first reviewed run overlapped the blind reruns, so two processes ran for a few minutes. Each run is
  deterministic and the repeats match.

## Exploratory, after seeing results

- One seed per J is a weak basis for "4 -> 8 misses". Changing only the random stream of the copy distance gives
  5/6/5/5 on seed 1.
- Mean misses over seeds 1 and 21 to 23 by J are 4.75/5.0/6.0/7.5 (reviewed) and 5.0/5.0/6.0/7.5 (blind). Joining
  does not help in either.
- The call sits on its boundary: "partial" needs a mean below 5.0. In the blind build J .02 averages 4.67 on seeds 21
  to 23, so picking it would have read "partial".

## Text slips

- `results/t289.md:13`: no blank line before the second table, so it merges into the first.
- `scripts/t289_fuse.py:81` and `:85`: `"\\n"` prints a literal backslash-n, so the script as committed does not print
  the report as committed.
