# T915 · Independent recount of T902

[Issue 518](https://github.com/nmoinvaz/voynich-log/issues/518). Plan: `plan.md`, committed as `a4fef02f` before any check.

## Verdict

**Supported.** The recount, written from `plan.md`, `README.md` and issue 505's rule text, reproduces every
row of `results/t902/arms.csv` (72 rows: pairs and pages exactly, excess, expected, R, se and z to the
file's four decimals), all 12 rows of `conditions.csv` and `verdict.csv` (refuted). 121 checks run, 0 fail.
The README table matches at its own rounding: pairs exactly, R and se to 2 decimals, z to 1 decimal.

| Arm | ZL pairs | ZL R (se) | ZL z | IT2a pairs | IT2a R (se) | IT2a z |
|---|---:|---:|---:|---:|---:|---:|
| cross | 2516 | .05 (.08) | 0.5 | 2478 | .07 (.09) | 0.8 |
| skip | 1880 | -.05 (.10) | -0.5 | 1847 | .12 (.10) | 1.1 |
| first-second | 3155 | .71 (.07) | 10.5 | 3123 | .71 (.07) | 10.0 |
| penultimate-last | 3181 | .48 (.08) | 6.1 | 3133 | .45 (.08) | 5.5 |

Cross upper bounds R + 1.96 se: .21 (ZL) and .25 (IT2a), both under .3. Both edge arms carry in both
readings. The rule gives refuted, as filed. The sha256 of both transcriptions matches `results/t847/sources.csv`.

## Unstated steps

`unstated.csv` reruns the recount once per alternative and counts failing checks (of 121).

| # | Step | First convention (reproduces) | Alternative | Fails |
|---|---|---|---|---:|
| U1 | Units | ch, sh, benches cth ckh cph cfh, `@NNN;` atomic | no benches | 108 |
| | | | single characters | 116 |
| U2 | Apostrophe in ligatures | a unit | dropped | 46 |
| U3 | Paragraph opening | implicit and `<%>` lines are first lines | only `<%>` lines | 0 |
| U4 | IT2a pages | IT2a's `$L` | ZL's `$L` | 0 |
| U5 | P loci | all | drop suffix loci | 0 |
| U6 | Near-copy | distance 0 or 1 | distance 1 only | 74 |
| U7 | Edit distance on | units | characters | 71 |
| U8 | Cross and skip end lines | two or more words | one word allowed | 48 |
| U9 | Exchange mean | all k*k targets | derangements | 97 |
| U10 | `e_L` pages | pages with >= 2 mid pairs | all pages | 0 |
| U11 | Drawing arm | every neighbor pair across a gap | mid-line only | 12 |
| U12 | Alternative `[a:b]` | first | second | 49 |

Judgments:

* U1, U2, U6, U7, U8, U9, U12 matter. Each alternative breaks the pair counts or R, so the plan's
  words plus the first convention pin them. The plan leaves U1 and U2 open and the data choose them:
  benches atomic, apostrophe kept as a unit.
* U3, U4, U5 and U10 do not change a number. U3 does not because only one line in ZL and none in IT2a opens
  a paragraph without `<%>`. U10 does not because no page has fewer than 2 mid pairs.
* U11 is the one step that only the beside rows test. Mid-line only gives 484 drawing pairs against
  T902's 567. Every neighbor pair across a gap gives 567.

## Beside, not decisive

Both A-only and B-only rows, the near-copies-kept variant and the drawing arm match too (all inside the
72-row check). The gate's 500-trial plants were not rerun: they draw from T902's seeded generators.
The exchange mean and variance were checked against every permutation of the page's targets on all pages
with 3 to 6 pairs in the cross and first-second arms: 73 ZL and 72 IT2a pages, worst error 4e-14.

## Limits

* The verdict covers T902's arithmetic and parse on these two files. It does not test whether the rule
  is a good test of the link.
* The gate was not recounted.
* U3, U4, U5 and U10 are not discriminated by T902's numbers.
* No decoding was attempted.

## Replay

```sh
python3 -I -B scripts/t915_recount.py ~/Source/voynich-log/dl results/t915
PY=python3 bash scripts/t915_unstated.sh ~/Source/voynich-log/dl results/t915/unstated.csv
```

Two runs of each gave byte-identical `score.csv`, `checks.csv` and `unstated.csv`. One run takes about 10 s.
