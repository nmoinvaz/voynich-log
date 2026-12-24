# T1755 plan: do an ordinary scribe's different abbreviable words lean together on a page?

Issue #1361. A new test, not a recount. It asks of medieval scribes what T1712 and T1716 asked of the
Voynich: whether disjoint sets of words lean the same way on a page. Only real manuscripts are counted.
Nothing is decoded.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## What has been seen

* T1736: each manuscript's mean `z^2` with all twins pooled, also with scribe and work held.
* T1752: consecutive-page products of the all-twin `z`, and H1's two blocks (mean `z` 6.34 and -13.31).
* T1752's counts: twins, pages and scored pages per manuscript.
* No `z` of either set of this plan, and no product of two sets' `z` on any manuscript.

## Data

As T1752: the 11 manuscripts of `results/t1752/manuscripts.json`, read from the files of
`results/t1616/SHA256SUMS` under `~/Source/voynich-log/dl`. The loader checks every hash, and every step
stops unless each manuscript's counts equal T1747's. No IVTFF file is read, though the assignment message
names them: the corpus is T1736's medieval manuscripts.

`scripts/t1755.py` imports `scripts/t1752_pool.py`, which pins the loader chain.

| Reused file | SHA-256 |
|---|---|
| `scripts/t1752_pool.py` | `95c69698211e4f831acef1537388de228152adc20d8c8b145bac37718bcd533c` |
| `results/t1752/manuscripts.json` | `a2147ec5b742b71add0e1fcf566b21c40315b4c46379dd105c22a4927d9352d3` |

The issue says "page order as T1752". The statistic compares two sets on the same page, so no page order
enters it.

## Units

* Twins: T1736's, per manuscript (at least 5 mid-line tokens of each form).
* **Sets** (choice of rank measure): twins ranked by their mid-line tokens of both forms, most first, ties
  by the word's code points. Ranks 1, 3, 5, ... are set 1, ranks 2, 4, 6, ... set 2.
* Cell: one page, all of one set's twins pooled. `z = (O - E) / sqrt(V)` as T1736.
* **Choice: each twin's own share is its share within the manuscript, scribe and work.** The issue's null
  permutes within those groups. With a manuscript-wide share, a scribe who abbreviates more would give
  both sets a `z` of the same sign on every page of their block, larger on longer pages. Long pages are
  long for both sets, so the two `z` would agree without any page lean. That reading is reported beside the
  verdict, not deciding.
* A page is scored when each set has at least 3 tokens on it and `V` above 0.
* D1 and D4 record neither scribe nor work, so each is one group. No page of the others has two scribes or
  works.

## Statistic and null

* Statistic: the mean of `z1` x `z2` over all scored pages of all manuscripts. No centering.
* Null: 10,000 permutations, `random.Random(1755)` per reading, of set 2's page `z` among the scored pages
  of the same manuscript, scribe and work.
* One-sided `p = (1 + permutations at or above the observed) / 10,001`, slack 1e-9.

## Planted copies

**Choice: a page lean is planted through the labels**, as T1736, not on `z`, so thin pages lose what they
would lose. Each page draws one lean per set from a normal with mean 0 and SD .6 log-odds, the two
correlating at `rho`. Within each twin (and scribe and work) the labels are redealt by Fisher's noncentral
hypergeometric with the total kept. This uses counts only: page tokens and each twin's total.

Copy `i` of a gate with seed `s` uses `random.Random(s * 100000 + i)`.

## Gates, in order

1. **Counts**: the two word sets and each scored page's tokens and `V` per set. No `O` or `E`.
2. **Size check**: 1,000 copies with `rho` 0 (seed 17553). At most 20 may have `p` below .01.
3. **Power forecast**: 1,000 copies with `rho` .3 (seed 17551). At least 970 must have `p` below .01. If
   fewer, the `rho` that gives 97% is found by bisection and reported.
4. **Positive control**: 20 copies with `rho` .3 (seed 17552). At least 18 must have `p` below .01.

A gate that misses: **control-failed**, and nothing is scored. There is no separate negative control: the
size check is it.

## Decision

| `p` | Verdict |
|---|---|
| below .01 | supported: the shared lean is ordinary |
| above .05 | refuted |
| .01 to .05 | mixed |

A hash mismatch, counts unlike the committed ones, a bug, or a difference between two runs stops the task.
No bar changes after a value is seen.

## Reported, not deciding

Each with its own permutations, `random.Random(1755)`, and with Pearson's `r` over the same pages.

* Each manuscript alone, and its share of the pooled sum of products.
* Without H1.
* Manuscript only as the stratum: shares and permutations both manuscript-wide.
* Manuscript-wide shares, with permutations still within scribe and work.
* Herne hand-made (ground-truth) pages only and machine-read (HTR) pages only.
* The Voynich beside it: T1712's and T1716's mean products. They are not the same quantity, since they pair
  single twins or classes and use another null.

## What the statistic cannot tell apart

* A scribe's lean from a transcription's. Most Herne pages are machine readings, and a faint page that
  drops marks would lower both sets together. The hand-made pages are the check.
* A habit about words from one about room: a crowded page may abbreviate every word more. Both are shared
  leans here.
* A change of exemplar or a habit of a few pages within one scribe's work from a lean of one page.
* The Herne expansions are not hand-checked. Latin scribes are not tested.

## Commands and reproducibility

Python 3.14, standard library, `nice -n 10`, at most 2 processes. No value depends on set order.

```
python3.14 -B -s scripts/t1755.py check
PYTHONHASHSEED=0 sh scripts/t1755_run.sh counts <dl> results/t1755 <scratch>
PYTHONHASHSEED=0 sh scripts/t1755_run.sh size <dl> results/t1755 <scratch>
PYTHONHASHSEED=0 sh scripts/t1755_run.sh forecast <dl> results/t1755 <scratch>
PYTHONHASHSEED=0 sh scripts/t1755_run.sh control <dl> results/t1755 <scratch>
PYTHONHASHSEED=0 sh scripts/t1755_run.sh score <dl> results/t1755 <scratch>
```

Sets, page counts, size and forecast are committed before the control, the control before the score. The
steps are then made again under `PYTHONHASHSEED=1` into `<scratch>` and compared with `cmp`.
