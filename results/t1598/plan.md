# T1598 plan: do tied ranks cross a logged rho bar?

Written after `census.csv` and before any rerun.

## Reruns

The census finds four listed scripts that rank ties by position and back a rho-based call with inputs that
can tie. The other 24 average ties or compute no rank correlation.

| Script | Finding | Rank function swapped | Run |
|---|---|---|---|
| `t066_stream.py` | F062 | `t063_two_processes.rank` | its main block |
| `t177_183.py` | F185 | `t177_183.ranks` | `t183(repo)` only; the other functions use no rank |
| `t487_sweep.py` | F559 | `t177_183.ranks` | its main block |
| `t498_sheet_mutate.py` | F566 | `t177_183.ranks` | its main block |

## Commands

`scripts/t1598_run.py LOADER RANKS NAME [OUTDIR]` imports each script unedited. `RANKS` is `original` or
`average`. `average` gives tied values the mean of their 0-based positions, so the mean rank is unchanged.
`LOADER` is `committed`, or `logged`, which deletes letters inside `{...}` as the reader did when F062 was
logged. Data: `~/Source/voynich-research` (816e49d) and `~/Source/voynich-log/dl`.

```sh
env PYTHONHASHSEED=K nice -n 10 python3.14 -P -s -B scripts/t1598_run.py logged original t066_stream
env PYTHONHASHSEED=K nice -n 10 python3.14 -P -s -B scripts/t1598_run.py committed original t177_183
env PYTHONHASHSEED=K nice -n 10 python3.14 -P -s -B scripts/t1598_run.py committed original t487_sweep <scratch>
env PYTHONHASHSEED=0 nice -n 10 python3.14 -P -s -B scripts/t1598_run.py committed original t498_sheet_mutate <scratch>
```

K runs 0 to 4. `t498_sheet_mutate.py` asserts seed 0, so it runs under seed 0 only. One command runs at a
time; the last two use the script's own pool of 2.

## Reproduction, before any average-rank value is read

With original ranks, under the loader named above:

- Counts (cells, pages, misses, matched seeds, verdict strings) match exactly.
- A rho that is fixed by its inputs matches to the last printed digit.
- A drift rho moves with set order. It reproduces if the logged value lies within the seeds' minimum and
  maximum, widened by half its last printed digit.
- A permutation p matches within 4 standard errors, `sqrt(se_logged^2 + se_own^2)` with 200 draws each, plus
  half its last printed digit. At 0 hits or all hits, both SEs use `pbar = (hits_a + hits_b + 1) / (n_a + n_b + 2)`.
- F062 must reproduce under `logged`. Its `committed` values are reported beside them.

A script that does not reproduce is not run with average ranks, and is reported.

## Rank swap check

Before any run: on a vector with ties, the original and swapped functions must differ; with no ties they must
agree. The same is checked through `t066_stream`, `scorecard.drift` and the `SC` module of both sheet scripts.

## Deciding rows

A call crosses if any row below changes between original and average ranks. Under hash seeds, a row is judged
on all five; a row that holds under some seeds only is undecided.

| Finding | Deciding rows |
|---|---|
| F062 | Voynich A rho >= largest of 5 languages + .2; the same for Voynich B |
| F185 | herbal A rho > .1 and p < .01; Latin drifts by the same bar; Naibbe p >= .05 |
| F559 | control 4: every r = 1 rho above every r = 0 rho with p < .01 (logged fail); no r has 3 of 5 seeds with rho >= .1 and p < .01 |
| F566 | verdict; controls 1 to 4; every grid r matches A in >= 3 of 5 seeds; chosen r; B matches in >= 3 of 5 seeds |

F559's control 4 came from `t487_sheet_revision.py`, which is not listed. The sweep composes the same r = 0 and
r = 1 texts, so its two rows give the control's values without running that script.

Verdict for T1598: supported if no deciding row crosses; refuted if at least one does, naming it; undecided
if a script does not reproduce or a row holds under some seeds only and no other row crosses.
