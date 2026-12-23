# T1484: recount of T559

**Verdict: supported.** All 103 deciding values match, both control gates pass in the rebuilt controls, and
the registered row gives the same call, refuted (rho -.0020, p .972 against .971).

| Value | T559 | Recount |
|---|---:|---:|
| Rings / labels / unreadable / tied | 32 / 363 / 8 / 18 | same |
| Registered rho | -.0020 | -.0020 |
| Registered p | .97094 | .97207 |
| Tie to last: rho, p | +.1152, .0392 | +.1152, .0390 |
| Locus order: rho, p | +.1649, .0030 | +.1649, .0028 |
| R1 planted angle, angle test | .945 | .953 |
| R2 unplanted, angle test | .010 | .013 |

`checks.csv` holds every row, including the 32 per-ring rhos and all six control shares. No deciding row fails.

## Method

The rows are judged under the reviewed code's conventions (`unstated.csv`). The loader that
reproduces the logged values keeps the letters inside `{...}`; this is the committed one. With those letters
deleted (column `brace_drop`) 35 deciding rows fail, for example registered rho -.0127 and locus rho +.1737.
The call is refuted under both.

The controls were rebuilt, not taken as printed: 400 files per row, 2,000 draws per file, own seed.

## Runs

From the repository root, `D=~/Source/voynich-log/dl/ivtff/ZL3b-n.txt`. Each ran twice (hash seeds 0 and 1),
exit 0, outputs identical under `cmp`. Nothing depends on set order.

```sh
python3.14 -B -s scripts/t1484_recount.py $D > results/t1484/blind_run0.txt
python3.14 -B -s scripts/t1484_judged.py $D results/t559/results.md results/t1484/checks.csv results/t1484/counts.txt
python3.14 -B -s scripts/t1484_effects.py $D > results/t1484/exploratory.txt
```

The blind counts (commit bc600a1b) were pushed before any reviewed script was opened. No script docstring was
read before that: the clock times are in the data file. T559's scripts were read, not run.

The blind pass did not reproduce every number: it left only `?` labels unreadable (5 rather than 8), which moves
the rhos by up to .008. Its call was also refuted (rho -.0041, p .941).

## Unstated steps

| Step | Reviewed code | Effect |
|---|---|---|
| Unreadable label | any character outside a-z | decides whether the logged values reproduce |
| Weights of the angle-against-locus rho | all labels | -.108, not -.106 |
| Equal angles in "angle order equals locus order" | ordered by locus index | none |
| L runs | also split at `@` | none |
| Glyph units | gallows benches, ch, sh count one | none |
| Planted trim rank | (angle, index) order | control shares only |
| Null sd | uncentered | none |

## Text slips

1. `results/t559/plan.md:29` and `:55`: line 55 says the locus-order and angle p of each differing set use 200,000
   draws. `scripts/t559_ring_angle_registered.py:87` uses 100,000, for the sensitivity rows too. Line 29 is correct
   for the registered test only.
2. `findings.csv:639` (F638): "synthetic planted-angle and planted-locus controls passed". The planted-locus rows
   are descriptive and have no bar; the gates are R1 and R2.
3. `findings.csv:639` (F638): "what orders the labels is the transcriber's numbering, not the clock" goes further
   than the counts. They show no rise with angle under one tie rule; under the last-tied rule the rise is +.115
   (p .039). The row labels the sentence exploratory.

## Exploratory, after the scores

`results/t559/plan.md:19-20` says ties go to the first gap "clockwise from the top" and then orders gaps by the
angle where they begin, so a gap that straddles 12:00 comes last. One ring (f73r) has such a tied gap. Taking it
first gives rho -.021, p .70: the call does not change.
