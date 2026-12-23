# T1509 · Recount of T1294, conjugate leaves outside the herbal quires (#1112)

**Verdict: supported.** An independent parser and script reproduce F1376. All 18
deciding rows and all 255 compared rows in [checks.csv](checks.csv) pass.

| Reading | Value | T1294 | Recount |
|---|---|---:|---:|
| ZL3b | matched pairs | 9 | 9 |
| ZL3b | D | 0.0711528424 | 0.0711528424 |
| ZL3b | draws ≥ D, of 20,000 | 1 | 1 |
| ZL3b | control detections, of 20 | 20 | 20 |
| IT2a | matched pairs | 9 | 9 |
| IT2a | D | 0.0773706403 | 0.0773706403 |
| IT2a | draws ≥ D, of 20,000 | 0 | 0 |
| IT2a | control detections, of 20 | 20 | 20 |

The matched pairs are quire M hand 2 B 4, quire S hand 1 A 1 and quire T hand 3
B 4. D > 0 with upper p < .01 in both readings, so the call follows.

## Independence

[plan.md](plan.md) was pushed at `53a8d39d`, the gate at `ad7780e3` and the score
at `2085db7e`. No t1294 or t1286 script or log was opened before `2085db7e`.
That includes `scripts/t442_ivtff.py`, the only repository module T1294 imports.
The recounter had read other loaders (zl_lines, vx.py, mx.py, fold.py), none of
which T1294 imports.

The recount was not blind to the values. T1294's and T1286's result files,
including pair lists and per-leaf token counts, were read first.

## Deviations

- Run on the Mac mini with Python 3.14, not surface-laptop-4 with 3.10.
- The plan lists the stated rule that sheet numbers run inward from 1. The count
  script did not test it. `t1509_check.py` does, and all 35 leaves of the
  nonherbal quires pass.
- The first run of the check script paired contrast rows by position and showed
  16 false failures. T1294 orders them by stratum, the recount by folio. It now
  pairs them by reading and folios.

## Unstated steps

[unstated.csv](unstated.csv) lists each with its effect. None changes a count.
[order.csv](order.csv) repeats the observed null in T1294's draw order.

The committed reader is the one T1294 ran: `t442_ivtff.py` last changed on
2026-12-21. Nothing in either script depends on set or dict order, so hash seeds
were not swept.

## T1294's code and text

T1294's own gate, score and audit commands, rerun here under Python 3.14, give
byte-identical control files, contrasts.csv and audit.csv. Its count script runs
20,000 draws and 20 trials. Its audit script is identical to T1286's.

No text slip was found in T1294's README, plan or F1376.

## Commands

From the repository root. Each exited 0. Each output was made twice and matched
under `cmp`.

```sh
dl=~/Source/voynich-log/dl/ivtff
run="nice -n 10 python3.14 -I -B"
$run scripts/t1509_count.py gate "$dl" results/t1509/control
$run scripts/t1509_count.py score "$dl" results/t1509/control
$run scripts/t1509_order.py "$dl" results/t1509/order.csv
$run scripts/t1509_check.py results/t1509/checks.csv
```

The rerun of T1294, into an empty directory `$out`:

```sh
$run scripts/t1294_count.py gate "$dl" "$out/control"
$run scripts/t1294_count.py score "$dl" "$out/control"
$run scripts/t1294_audit.py "$dl" "$out/control" "$out"
diff -r results/t1294/control "$out/control"
cmp results/t1294/contrasts.csv "$out/contrasts.csv"
cmp results/t1294/audit.csv "$out/audit.csv"
```
