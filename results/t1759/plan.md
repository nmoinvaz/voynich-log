# T1759 plan: does an ordinary scribe's page lean reach two pages ahead, or only the next page?

Issue #1365. A new test, not a recount. It is T1752 (#1358) at lag two, with pairs and shuffles held
inside one scribe's work. Only real manuscripts are counted. Nothing is decoded.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## What has been seen

* T1752: the pooled lag-one mean product, 7.73, and `r` .850 over whole manuscripts. With scribe and work
  held in `z` (Herne), lag-one `r` .451. Each manuscript's lag-one value.
* H1's page `z` by scribe and work (T1752's `h1.json`): two groups, means 6.3 and -13.3.
* No product or correlation at lag two or beyond, on any manuscript. No block sizes.

## What the deciding rule can and cannot say

The issue frames the test as fading habit against slow drift. **The deciding rule does not separate
them.** Both leave pages two apart alike, and the power forecast asks a fading chain to reach `p` below
.01. So:

* **supported** says the lean reaches two pages ahead, inside one scribe's work. It does not say drift.
* **refuted** says pages two apart are less alike than a fading chain of lag one .46 predicts.
* Only the lag curve, which does not decide, bears on fading against drift.

The lag curve's comparison has its own bias. The issue compares lag `k` with the lag-one value to the
power `k`. Each page's `z` carries sampling noise of its own. A fading habit seen through that noise gives
lag `k` = `L x f^k` with reliability `L` below 1, so lag two is **above** the square of lag one. The powers
are reported as asked. The ratio of each lag to the one before is reported beside them: it stays level
under a fading habit and is near 1 under a slow drift.

## Data

As T1752: the files of `results/t1616/SHA256SUMS` under `~/Source/voynich-log/dl`, checked by the loader
on every run that reads the corpus. No IVTFF file is read, though the assignment message names them: the
corpus is T1736's medieval manuscripts.

`scripts/t1759_lag.py` imports T1752's script, which checks the hashes of everything it reuses. It also
stops unless these hold:

| Reused file | SHA-256 |
|---|---|
| `scripts/t1752_pool.py` | `95c69698211e4f831acef1537388de228152adc20d8c8b145bac37718bcd533c` |
| `results/t1752/manuscripts.json` | `a2147ec5b742b71add0e1fcf566b21c40315b4c46379dd105c22a4927d9352d3` |

Every step that reads the corpus stops unless each manuscript's counts equal T1747's.

## Units

* **Manuscripts**: the 11 that T1752 admitted.
* **Twins and page `z`**: as T1752's deciding reading. Strata are the twin over the whole manuscript,
  `z = (O - E) / sqrt(V)`, and a page is scored with at least 5 twin tokens.
* **Blocks**: manuscript x scribe x work, as the issue names them. T1752's deciding pairs and shuffles used
  whole manuscripts, so "as T1752" and the named blocks differ. **Choice**: the named blocks decide, and
  the whole-manuscript reading is reported beside them.
* A page's scribe and work are those of most of its lines. **Choice**: a tie goes to the one that comes
  first on the page. German manuscripts record neither, so each is one block.
* **Lag `k`**: page pairs `k` page turns apart in T1747's page order, both ends in one block and both
  scored. The pages between need not be scored or in the block. **Choice**.

## Statistic and null

* Statistic: the mean of (earlier page's `z` x later page's `z`) over all lag-two pairs, each pair counted
  once. No centering.
* Null: 10,000 orders, `random.Random(1759)`. In each order every block's pages, scored or not, move among
  that block's places, and pairs are rebuilt.
* One-sided `p = (1 + orders at or above the observed) / 10,001`, slack 1e-9.

## Gates, in order

1. **Pair counts** per lag, committed first.
2. **Size check**, 1,000 copies each, at most 20 with `p` below .01. **Choice**, as T1752: "no order" is
   read both ways and both must pass.
   * Page leans (seed 17593): each page draws a lean from a normal with SD .6 log-odds, on its own. Labels
     are redealt within each twin with its total kept, and `z` is computed as for the real pages.
   * Independent `z` (seed 17594): `z` is standard normal on every page.
3. **Power forecast**, from counts alone (seed 17591): 1,000 copies with `z` an AR(1) series of lag-one
   .46 along each block's pages in file order. At least 970 must have `p` below .01. If fewer, the lag-one
   value that gives 97% is found by bisection and reported.
4. **Positive control** (seed 17592): 20 more such copies. At least 18 must have `p` below .01.

A gate that misses: **control-failed**, and the manuscripts are not scored. The size check is the negative
control.

The forecast plants `z` of unit size on every page. Real `z` differ in size between manuscripts, so the
forecast likely overstates the power. The label plant below says by how much.

## Decision

| Lag-two `p` | Verdict |
|---|---|
| below .01 | supported: the lean reaches two pages ahead |
| above .05 | refuted: only the next page |
| .01 to .05 | mixed |

A hash mismatch, a bug, or a difference between two runs stops the task. No bar changes after a value is
seen.

## Reported, not deciding

Each with its own orders, `random.Random(1759)`.

* **The lag curve**, lags 1 to 5: mean product, null q99, `p`, and `rho`. `rho` is Pearson's `r` of `z`
  less its block's mean, minus the median of the same `r` over the shuffled orders. **Choice**: centering
  keeps block offsets out of the curve, and the null median takes out the bias centering puts in. Beside
  it: lag-one `rho` to the power `k`, and `rho` over the previous lag's `rho`.
* The curve for each manuscript alone, and for the pool without H1.
* The curve with whole manuscripts as blocks (T1752's pairs). Its lag-one mean product must equal T1752's
  7.73, a check on this code.
* Herne with scribe and work held in `z` too, lags 1 and 2.
* **Planted power through labels** (seed 17595): 200 copies where the page leans form an AR(1) series of
  lag-one .46 along each block.

## What the statistic cannot tell apart

* A scribe's habit from a transcription's. Most Herne pages are machine readings, and one model or one run
  of faint pages covers neighbors.
* A drift of the scribe from a drift of the exemplar or the text.
* The Herne expansions are not hand-checked. Latin scribes are not tested.

## Commands and reproducibility

Python 3.14, standard library, `nice -n 10`, at most 2 processes. No value depends on set order.

```
python3.14 -B -s scripts/t1759_lag.py check
PYTHONHASHSEED=0 sh scripts/t1759_run.sh counts|size|forecast|control|score|power <dl> results/t1759 <scratch>
```

Counts, size and forecast are committed before the control, the control before the score. The steps are
then made again under `PYTHONHASHSEED=1` into `<scratch>` and compared with `cmp`.
