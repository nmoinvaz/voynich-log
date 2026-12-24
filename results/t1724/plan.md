# T1724 plan: is the page a unit of the twin lean, or does the lean run on across the page turn?

Issue #1330. A new test, not a recount. It compares a page's two halves with the bottom of that page
and the top of the next. No decoding: word forms and their places are counted.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## What has been seen

* T1701's report: the pooled page lean carries to the next page (Currier B). Its page scores are
  published. No half-page lean, count or correlation has been computed.
* T1715 stopped at its power forecast. T1678 found a paragraph lean.
* `scripts/t1724_run.py` has run only its self-test, on made-up data.

## Inputs

| Input | Role | SHA-256 |
|---|---|---|
| `dl/ivtff/IT2a-n.txt` | decides | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `dl/ivtff/GC2a-n.txt` | exploratory | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| `results/t1701/pages_{IT2a,GC2a}.json` | check of observed counts | `LOCAL` in the script |

Scripts imported: T1663 (loader, strata, cells, redeal), T1674 (page places, planted redeal), T1701
(page pairs, classes, twins), T1715 (swap contrast, planted leans). Their hashes are in `LOCAL`;
T1701 checks T1679's script and twin list against its own.

## Units

* **Classes:** T1701's five: ch/sh, o/qo, t/k (from T1663), `e` runs and `i` runs (from T1679).
  Mid-line twin tokens of paragraph lines. Stratum = Currier language x class x twin x fifth of the
  line, as T1663. A token in two classes counts in each.
* **Lines:** **choice:** the lines T1663's loader keeps (paragraph lines with at least 4 readable
  words). A page's top half is its first `ceil(n / 2)` lines, its bottom half the rest.
* **Half-page lean:** **choice:** one score per half, `z = sum(O - E) / sqrt(sum V)` over the
  half's cells in all five classes, so every token weighs alike. `E` and `V` are each cell's own,
  from the strata. Halves share the page's strata, so top plus bottom gives the page's `O - E`.
* **Pairs:** T1701's consecutive page pairs (next place in the quire, same quire and Currier
  language). Per pair: A the top of page p, B its bottom, C the top of page p+1.
* **Floor, choice:** a pair is used if A, B and C each have summed `V` of at least 4, the floor
  T1701 put on a page.
* Neighboring pairs share a half: C of one pair is A of the next.

## Statistic and null

* `G = r(A, B) - r(B, C)`, Pearson `r` over the pairs, pooled over quires.
* **Null:** 10,000 draws from `random.Random(1724)`. Each tosses one coin per pair and swaps that
  pair's A and C.
* Two-sided `p = (1 + draws with |G| at or above the observed) / 10,001`, slack 1e-9. `p < .01`
  means at most 99 draws reach it; `p > .05` means at least 500.

## Planted copies

Each copy redeals the labels within every stratum, keeping its size and `A` count, with each token's
odds multiplied by `exp(t)`, `t` its half-page's planted log-odds. No observed label is used.

* **Page effect:** one `t ~ N(0, .6)` per page, shared by its two halves, nothing carried over.
  **Choice:** one lean for all five classes, since the half-page lean is one quantity (as T1715's
  paragraph lean). Separate leans per class, T1701's plant, are reported on 200 copies.
* **Drift:** a first-order chain over half-pages in file order, restarted at each quire, lag-1 .5,
  shared by the five classes, no page effect. **Choice:** every half-page's `t` has SD .6. The other
  reading (the step noise has SD .6) is reported on 200 copies.

## Order of work and gates

1. **Cells:** lines, tokens and `V` per half, pairs. Counts alone. The script stops if a page's
   halves do not sum to T1701's page tokens and `E`. Committed first.
2. **Forecast,** counts alone, committed before any half-page lean of the manuscript:
   * page effect: 1,000 copies (`random.Random(17241)`); at least 970 must give `p < .01` with
     `G > 0` (**choice:** the sign);
   * drift: 1,000 copies (`random.Random(17244)`); at least 950 must give `p > .05`.
   * If either misses: **control-failed**, and no half-page lean is scored. If the page arm missed,
     the SD that gives 97% is searched: .7 to 2.0 by .1, 200 copies each, the first with at least
     194 confirmed on 1,000 (same seed).
3. **Positive control** (decides): 20 page-effect copies (`random.Random(17242)`); at least 18 must
   give `p < .01` with `G > 0`, else **control-failed** and the manuscript is not scored.
4. **Unplanted arm,** beside it, no bar: 20 redeals (`random.Random(17243)`); counts with `p < .01`
   and `p < .05`. Committed with the positive control.
5. **Score.** Top plus bottom `O - E` must equal T1701's published page `O - E`, or the run stops.

`GC2a` runs the same gates. A `GC2a` gate failure drops `GC2a` alone. An `IT2a` failure stops both.

## Decision, from `IT2a` only

1. **control-failed:** an `IT2a` gate missed.
2. **supported** (the page is a unit): `p < .01` and `G > 0`.
3. **refuted** (the lean runs on across the turn): `p > .05`.
4. **mixed:** otherwise, including `p < .01` with `G < 0`.

Abstain (no verdict, report the fault) on a bug, a hash mismatch, a count that differs from
T1701's, fewer than 3 pairs, an undefined `r`, or two runs that differ. No bar changes after a value
is seen.

## Reported, not deciding

* Same-leaf (p recto, p+1 its verso), facing (p verso, p+1 the next recto) and other pairs.
* Currier B alone (and A, if it has 3 pairs).
* Each class alone, `e` and `i` among them, with `V` at least 1 on A, B and C (**choice**).
* The other reading of "pooled as T1701": `G` per class, weighted by each class's pairs, one coin a
  page pair for all classes.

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
python3.14 -B -s scripts/t1724_run.py check
bash scripts/t1724_phase.sh cells    <dl>
bash scripts/t1724_phase.sh forecast <dl>
bash scripts/t1724_phase.sh control  <dl>
bash scripts/t1724_phase.sh score    <dl>
bash scripts/t1724_repeat.sh <dl> <scratch>
```

The first run uses `PYTHONHASHSEED=0`. No value depends on set order. The repeat remakes every phase
that ran into `<scratch>` under `PYTHONHASHSEED=1` and compares with `cmp`. A difference would be
traced with seeds 0 to 4.
