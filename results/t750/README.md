# T750 · Untestable: the same-length exchange misses a 1.3 raise too often

**Untestable at the gate.** A 1.3 raise planted on long final lines was found in 14 of 20 copies in both ZL and GC2a,
and 16 were needed. No ratio under the new exchange was computed. Whether the long final-line excess
([T746](../t746/README.md), F836) is beyond line length stays open.

[Plan](plan.md) · [Tables](tables.md) · [Added after the gate](after.md) · [Gate ZL](gate_ZL.json), [Gate GC](gate_GC.json)

![Share of synthetic copies detected, by the size of the planted raise](t750.svg)

## Question and rule

T746 exchanged marks among all the usable gaps of a page, so it ignored line length. Here marks move only among lines
of the same length band on the same page (1-4, 5-7, 8-10, 11 or more usable gaps). The statistic is the marks on long
final lines over their expectation. Both readings above 1 would mean beyond length, both including 1 length only. The
gate comes first: raise long final lines' per-gap rate by 1.3 in 20 exchanged copies and detect it in at least 16.

## What the gate shows

- Lines alone in their band are not the cause. 700 of ZL's 752 long final gaps and 1,153 of GC2a's 1,216 share their
  stratum with other gaps.
- A 1.3 raise shows as a ratio of 1.25 (ZL) and 1.23 (GC2a), because the raised marks also enter the expectation. The
  plan fixed the raise on the rate, as T746 did.
- Unraised copies average 1.010 (ZL) and 1.001 (GC2a) over 200, and fire in 4% and 1%.
- Over 200 copies, added after the gate, a 1.3 raise is found 55% of the time in ZL and 79% in GC2a. ZL reaches 80%
  at 1.45. GC2a is at 89.5% at 1.35.
- The bands match length well from 5 to 10 gaps. ZL long final lines have 5.92 and 9.00 gaps, their stratum-mates 5.91 and
  8.95. Outside that ZL matches less well: 2.88 against 2.29 in 1-4, and 13.62 against 12.88 in 11 or more.

## Limits

- Exploratory. The marks are two transcribers' readings.
- The power table and the band match were added after the gate failed. They use mark totals and gap counts only.
- The score phase stops at the gate check. Its code past that check has never run on data.

## Checks

- The plan was committed before the gate, and no observed ratio exists.
- Fixtures pass. Each of the five planted faults (`--mutate=bands`, `expect`, `pooled`, `edge`, `noraise`) exits 1.
- A second gate run and a second power run gave byte-identical files.
- Long final gap and mark totals equal T740's.

```
t750_run.sh fixture
t750_run.sh gate ZL|GC
t750_run.sh after
t750_run.sh score ZL|GC
t750_run.sh report
t750_graph.py
```

## Every table

### Gate (long final lines' per-gap rate raised by 1.3, 20 exchanged copies)

| Sample | Reading | Pages | Long final gaps | Movable gaps | Mean raised ratio | Detected | Unraised ratio | Unraised detected |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| All | ZL | 206 | 752 | 700 | 1.245 | 14 | 1.017 | 0 |
| All | GC | 206 | 1216 | 1153 | 1.233 | 14 | 1.041 | 0 |
| A | ZL | 114 | 260 | 234 | 1.207 | 6 | 0.960 | 0 |
| A | GC | 114 | 263 | 232 | 1.219 | 6 | 0.951 | 0 |
| B | ZL | 82 | 435 | 431 | 1.249 | 8 | 0.975 | 1 |
| B | GC | 82 | 912 | 904 | 1.233 | 13 | 0.976 | 0 |

### Power by raise size, all pages (200 exchanged copies)

| Reading | Rate raised by | Mean ratio shown | Share detected |
|---|---:|---:|---:|
| ZL | 1.00 | 1.010 | 0.040 |
| ZL | 1.30 | 1.234 | 0.550 |
| ZL | 1.35 | 1.272 | 0.655 |
| ZL | 1.40 | 1.309 | 0.715 |
| ZL | 1.45 | 1.343 | 0.800 |
| ZL | 1.50 | 1.377 | 0.895 |
| GC | 1.00 | 1.001 | 0.010 |
| GC | 1.30 | 1.249 | 0.790 |
| GC | 1.35 | 1.286 | 0.895 |
| GC | 1.40 | 1.323 | 0.950 |
| GC | 1.45 | 1.361 | 0.970 |
| GC | 1.50 | 1.399 | 0.985 |

### Band match: usable gaps per line

| Band | Reading | Long final lines | Alone in stratum | Their mean gaps | Stratum-mates' mean gaps |
|---|---|---:|---:|---:|---:|
| 1-4 | ZL | 16 | 0 | 2.88 | 2.29 |
| 1-4 | GC | 17 | 0 | 2.65 | 2.23 |
| 5-7 | ZL | 25 | 0 | 5.92 | 5.91 |
| 5-7 | GC | 26 | 1 | 5.96 | 5.96 |
| 8-10 | ZL | 50 | 1 | 9.00 | 8.95 |
| 8-10 | GC | 51 | 0 | 9.33 | 9.00 |
| 11+ | ZL | 8 | 0 | 13.62 | 12.88 |
| 11+ | GC | 44 | 0 | 12.25 | 12.51 |
