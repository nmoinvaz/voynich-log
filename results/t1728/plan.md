# T1728 plan: is the page a unit of the twin lean, with the no-carry gate written as a size check?

Issue #1334. A new test, not a recount. It is T1724's design (#1330) with a new drift gate and new
seeds. No decoding: word forms and their places are counted.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## What has been seen

* T1701's report: the pooled page lean carries to the next page (Currier B). Its page scores are
  published.
* T1724 stopped at its forecast. Its page arm gave 1,000 of 1,000. Its drift arm gave 943 of 1,000
  with `p > .05`, a rate of 5.7% with `p < .05`. Its copies with `p < .01` were not counted.
* T1724's counts: 65 pairs in `IT2a`, 67 in `GC2a`.
* No half-page lean or correlation of the manuscript has been computed by any task.
* `scripts/t1728_run.py` has run only its self-test, on made-up data.

## Inputs

| Input | Role | SHA-256 |
|---|---|---|
| `dl/ivtff/IT2a-n.txt` | decides | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `dl/ivtff/GC2a-n.txt` | exploratory | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| `results/t1701/pages_{IT2a,GC2a}.json` | check of observed counts | `LOCAL` in `t1724_run.py` |
| `results/t1724/cells_{IT2a,GC2a}.json` | check of pairs | compared byte for byte |

`scripts/t1728_run.py` imports `scripts/t1724_run.py` (SHA-256
`759184a7e1fed3a5fe355c2fb504a8c0f4f6d9525e9bf65e94e8da12c7a61d20`), which pins the rest.

## Units, statistic, null

As [T1724's plan](../t1724/plan.md), by the same code:

* Five classes (ch/sh, o/qo, t/k, `e` runs, `i` runs), mid-line twin tokens of paragraph lines,
  stratum = Currier language x class x twin x fifth of the line.
* A page's top half is its first `ceil(n / 2)` lines. One lean per half over all five classes.
* Pairs of consecutive pages in the same quire and Currier language. A is the top of page p, B its
  bottom, C the top of the next. A pair is used if each has summed `V` of at least 4.
* `G = r(A, B) - r(B, C)`. 10,000 draws, each tossing one coin per pair to swap A and C, two-sided
  `p = (1 + draws with |G| at or above the observed) / 10,001`. Now `random.Random(1728)`.
* `p < .01` means at most 99 draws reach the observed `|G|`. `p > .05` means at least 500.

## Planted copies

As T1724. **Choice:** new seeds, so no copy repeats one T1724 drew.

* **Page arm:** one `t ~ N(0, .6)` log-odds per page, shared by both halves and all five classes,
  nothing carried over. `random.Random(17281)`.
* **Drift:** a first-order chain over half-pages in file order, restarted at each quire, lag-1 .5,
  shared by the five classes, no page effect. `random.Random(17284)`. **Choice, as T1724:** every
  half-page's `t` has SD .6.

## Order of work and gates

1. **Cells:** counts alone. They must equal T1724's committed files. Committed.
2. **Positive control,** first of the tests (decides): 20 page-arm copies (`random.Random(17282)`);
   at least 18 must give `p < .01` with `G > 0`. **Unplanted arm** beside it, no bar: 20 redeals
   (`random.Random(17283)`). Committed.
3. **Forecast,** counts alone, both arms committed before any half-page lean of the manuscript:
   * page arm: 1,000 copies; at least 970 must give `p < .01` with `G > 0` (**choice:** the sign,
     as T1724);
   * size check: 1,000 drift copies; at most 20 may give `p < .01`, **either sign**.
4. **Score.** Only if 2 and 3 pass. Top plus bottom `O - E` must equal T1701's published page
   `O - E`, or the run stops.

A failed gate means **control-failed** and nothing later is run. `GC2a` runs the same gates. A `GC2a`
gate failure drops `GC2a` alone. An `IT2a` failure stops both.

## Odds of passing each gate, computed before the run

Binomial, at the copy rates shown.

| Gate | Bar | Rate | Chance of passing |
|---|---|---|---|
| Size check | at most 20 of 1,000 | 1% (exact size) | 99.9% |
| Size check | at most 20 of 1,000 | 1.14% (as T1724's excess at .05) | 99.4% |
| Size check | at most 20 of 1,000 | 2% | 56% |
| Page arm | at least 970 of 1,000 | 98% | 98.7% |
| Page arm | at least 970 of 1,000 | 97% | 55% |
| Positive control | at least 18 of 20 | 97% | 98% |

The size check catches only a test whose false positive rate is about double the nominal one or
more. A pass does not show the swap null to be exact.

## Decision, from `IT2a` only

1. **control-failed:** an `IT2a` gate missed.
2. **supported** (the page is a unit): `p < .01` and `G > 0`.
3. **refuted** (the lean runs on across the turn): `p > .05`.
4. **mixed:** otherwise, including `p < .01` with `G < 0`.

Abstain (**undecided**, report the fault) on a bug, a hash mismatch, a count that differs from
T1701's or T1724's, fewer than 3 pairs, an undefined `r`, or two runs that differ. No bar changes
after a value is seen.

## Reported, not deciding

* Page arm with a separate lean per class, 200 copies (`random.Random(17285)`).
* The other drift reading, step noise SD .6, 200 copies (`random.Random(17286)`).
* Same-leaf, facing and other pairs. Currier B alone. Each class alone, `e` and `i` apart. `G` per
  class weighted by its pairs.

## What the statistic cannot tell apart

* A page setting from a paragraph lean (T1678). A paragraph can cross the middle of a page but
  almost never the page edge, so it raises `r(A, B)` over `r(B, C)` by itself.
* A sitting or pen from anything else fixed per page and not in the strata: section, hand, subject,
  drawing, exemplar.
* A top and a bottom that lean differently on every page shift a mean only, which `r` ignores.
* A **refuted** verdict is only a failure to see a page edge at this power.

## Commands and reproducibility

Python 3.14, standard library, `nice -n 10`, 2 processes, one per file.

```
python3.14 -B -s scripts/t1728_run.py check
bash scripts/t1728_phase.sh cells    <dl>
bash scripts/t1728_phase.sh control  <dl>
bash scripts/t1728_phase.sh forecast <dl>
bash scripts/t1728_phase.sh score    <dl>
bash scripts/t1728_repeat.sh <dl> <scratch>
```

The first run uses `PYTHONHASHSEED=0`. No value depends on set order. The repeat remakes every phase
that ran into `<scratch>` under `PYTHONHASHSEED=1` and compares with `cmp`.
