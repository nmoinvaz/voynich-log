# T1475: recount of T412c

## Verdict

**supported.** Under the reviewed code's conventions all 71 deciding values match, both controls
pass, both transcriptions call "same letter", and the verdict follows. No failing case.
All 18 pair counts match exactly, including the 6 non-deciding bench-bench ones.

| Text (A+B) | D(BP)/D(PP) logged | recount | z(BP) logged | recount |
|---|---:|---:|---:|---:|
| ZL | .78 | .76 | 3.4 | 3.76 |
| IT2a | .84 | .84 | 3.9 | 4.13 |

| Control | ZL logged | ZL recount | IT2a logged | IT2a recount |
|---|---:|---:|---:|---:|
| Pseudo-bench median z | 4.3 | 4.13 | 4.1 | 4.15 |
| Share z >= 3 | .96 | .90 | .92 | .90 |
| Median ratio | .90 | .89 | .87 | .90 |
| Shuffled-bench median z | 0.6 | 1.02 | 0.2 | 0.40 |
| Share \|z\| < 3 | .98 | .98 | 1.00 | 1.00 |

## Blind pass

The blind pass (checks_blind.csv) failed 17 of 89 rows, all of them pair counts in
ZL and IT2a, mainly because it kept words the reviewed code drops. Every draw-based value was
within tolerance. The cause is the unstated steps in unstated.csv, not the rule.

Only the docstring of scripts/t412c_bench_gallows.py was read before the blind push, because the
report does not state the units, controls or decision rule in full.

## Loader

The logged values reproduce with letters inside {...} kept. That is what the reviewed code's own
reader does. With those letters deleted (checks_drop.csv), ZL's pair counts, D(BP) in AB and A, and
the AB and A ratios fail (ZL AB ratio .86 against .78). IT2a has no braces and is unchanged.

## What ran

All with `nice -n 10 python3.14 -I -B`, from the repository root, D = ~/Source/voynich-log/dl/ivtff.

| Command | Output | Exit |
|---|---|---:|
| scripts/t1475_count.py D | counts.json (blind) | 0 |
| scripts/t1475_check.py counts.json keep, drop | checks_blind.csv, checks_blind_drop.csv | 0 |
| scripts/t1475_reviewed.py D steps | steps.json | 0 |
| scripts/t1475_reviewed.py D counts | counts_reviewed.json | 0 |
| scripts/t1475_check.py counts_reviewed.json keep, drop | checks.csv, checks_drop.csv | 0 |
| scripts/t1475_explore.py D | explore.json | 0 |

Each counting script ran twice with byte-identical output. No set or dict order enters the draws,
so hash seeds were not varied.

After the blind push the reviewed code was read, and its `tokens` and `pairs` functions were run
once from a scratch script. They give the logged pair counts.

The blind scripts were later given options for the reviewed conventions. The blind version is the
one in the blind first pass commit.

## Exploratory (after seeing results, not deciding)

The shuffled-bench control centers above zero (median z 0.6 logged, 1.02 here for ZL). The null
permutes plain identities as well as bench ones, so part of z(BP) does not come from the bench
letters. Holding plain identities as written and shuffling only bench identities within page, 2000
times (explore.json):

| Layout | ZL D(BP) | ZL z | IT2a D(BP) | IT2a z |
|---|---:|---:|---:|---:|
| A+B | .034 | 2.84 | .040 | 3.42 |
| A | .023 | 1.37 | .024 | 1.33 |
| B | .040 | 2.52 | .049 | 3.19 |

Under this stricter null ZL would fall just under the z >= 3 gate. The frozen rule does not use it,
so the verdict stands, with that caveat.

## Text slips

- results/t412c/t412c.md:3 does not say that the null and controls use only words on lines with two
  or more counted words, or that words with uncertain signs are dropped.
- results/t412c/run.log:30 holds a home-folder path.

No number in the report or in F445 fails.
