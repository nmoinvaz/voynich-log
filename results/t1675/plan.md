# T1675 plan: does a page that leans to sh also lean to qo and k?

Issue #1278. A new test, not a recount. T1663 found that each page leans to one form of a twin pair.
T1607 found that along the line `sh`, `qo` and `k` sit further left than `ch`, `o` and `t`. If one
state moves all three choices, a page's three leans agree in direction. If each choice is its own
habit, they are unrelated across pages. No decoding: word forms and their places are counted.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## What has been seen

* T1607's committed twin lists, T1663's plan, script and report. The author recounted T1663 (T1672).
* T1663's `score_*.json` hold per-pair page z values, with shared tokens kept. No relation between
  pairs across pages has been computed from them or from any file. T1669 computed `ZL3b` page values.
* From the twin lists alone: 42 words sit in two pairs. Dropping them leaves both sides of 17 of 19
  ch/sh twins, 3 of 23 o/qo twins and 3 of 25 t/k twins. So the test may well lack power. No token,
  cell or page count after the drop has been computed.

## Data

| File | Role | SHA-256 |
|---|---|---|
| `dl/ivtff/IT2a-n.txt` | decides | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `dl/ivtff/ZL3b-n.txt` | exploratory | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |
| `results/t1607/pairs.json` | twin lists | `8ec2d1bbddac7bff2ba4aa80d90934f56f368eb202c8717d018e8582e0c01a5b` |
| `scripts/t1663.py` | cells, strata | `ceb4fcae58b4780503fe58564fdcc441f689fdd8658edc52a8c62537d2ddb137` |
| `scripts/t1600.py` | loader | `d1d3a19c6fe7035771b65d3b8bbb633294d9d3efa9d158c504648839943e2237` |
| `scripts/t442_ivtff.py` | token reader | `0a5eb9421bd669ee12d9cb62cb44f7a42d082ed7c920e8a4a1035da1651317e4` |

## Units

* Loader, page, mid-line token and fifth of the line: T1663's, unchanged, through
  `t1663.read_pages` and `t1663.tokens`.
* Twins: the `GC2a` lists of `results/t1607/pairs.json` for both files, as T1663 used. Choice.
* A word in two lists is left out of both pairs, before any margin is counted. The dropped words and
  their mid-line counts are committed. A twin with one side left adds nothing to `V` or `O - E`.
* The left form is `sh`, `qo` or `k`, the second word of each twin.
* Stratum: Currier language (`$L`, missing is `?`) x pair x twin x fifth, margins counted after the
  drop.
* Cell: page and pair. `O` is its left-form tokens, `E` the sum of `n K / N`, `V` the sum of
  `n (N - n) K (N - K) / (N^2 (N - 1))`. The page score is `(O - E) / sqrt(V)`, kept when `V` is at
  least 2 (exact fractions, `t1663.build`). Positive means the page leans to the left form.
* A page enters when at least two of its three pairs have a score.

## Statistic and null

* For each two pairs, Pearson's r of the page scores over the entered pages that have both. The
  statistic is the plain mean of the three r values, pooled over Currier languages.
* Null: 10,000 permutations. In each, and for each pair on its own, the pair's scores are dealt anew
  among the pages that have a score in that pair, within Currier language. So each r keeps its page
  count. `random.Random(1675)`, one generator per file, the same permutations for every copy.
* One-sided: p = (1 + permutations with a mean at or above the observed, 1e-9 slack) / 10,001.
  "p below .01" means at most 99 permutations at or above.
* If any two pairs share fewer than 3 entered pages, there is no statistic: **control-failed**.

## Planted copies

A copy keeps every stratum's `N` and `K`. The left-form labels are redealt within the stratum with
each token's odds multiplied by `exp(theta)`: one Bernoulli per token, redrawn until the total is
`K` (as `t1663.planted`, with the shift drawn per page). `theta` is normal with mean 0 and SD .4.

| Arm | theta of a page |
|---|---|
| shared | one draw, used for all three pairs |
| independent | one draw per pair |
| both | a shared draw plus an independent draw per pair |

Each copy's cells, scores and p come from the same code as the manuscript's.

## Gates, in order

1. **Forecast**, from counts alone: 1,000 shared copies, `random.Random(16751)`. At least 970 must
   have p below .01. Else stop: **control-failed**. Choice: 1,000 copies, T1663's number.
2. **Positive control**: 20 shared copies, `random.Random(16752)`. At least 18 must have p below .01.
3. **Negative control**: 20 independent copies, `random.Random(16753)`. At most 1 may have p below
   .01. Choice, added here: the issue fixes one positive arm, and the task message asks for a
   negative one. A miss means the test reads separate habits as one state, so it is
   **control-failed**. A sound null misses this bar with chance .017.

`IT2a` gates decide. `ZL3b` runs the same gates, and a `ZL3b` miss only drops `ZL3b`.

## Decision, from `IT2a` only

1. **control-failed**: an `IT2a` gate missed.
2. **supported** (one state moves the three choices together): p < .01.
3. **refuted**: p > .05.
4. **mixed**: otherwise.

A bug, a hash mismatch or a difference between two runs stops the task. No bar changes after a value
is seen.

## Reported, not deciding

* Each of the three r values with its sign and one-sided p, over all pages and per Currier language,
  from the same permutations.
* Among pages with all three scores, the share whose three scores have one sign. Chance is near .25.
  A score of exactly 0 counts as not agreeing.
* The statistic with strata also split by section (`$I`) and hand (`$H`), and the null permuting
  within language, section and hand. The rule holds only Currier language.
* 200 copies of the "both" arm, `random.Random(16754)`: how often p is below .01 when each pair also
  has its own lean. The forecast assumes it has none, and T1663 says it has.
* `ZL3b`, the whole score.

## What the statistic cannot tell apart

* A state through a sitting from any page property that moves all three, such as section, hand,
  paragraph layout or neighboring vocabulary.
* A refuted result covers only the words that sit in one pair. They are a small and special part of
  the o/qo and t/k words.

## Commands and reproducibility

Python 3.14, standard library, `nice -n 10`, at most 2 processes, one per file.

```
python3.14 -B -s scripts/t1675.py check
bash scripts/t1675_phase.sh cells    <dl>
bash scripts/t1675_phase.sh forecast <dl>
bash scripts/t1675_phase.sh control  <dl>
bash scripts/t1675_phase.sh scores   <dl>
bash scripts/t1675_phase.sh result   <dl>
bash scripts/t1675_repeat.sh <dl> <scratch>
```

Each phase's output is committed before the next runs. The page scores are committed before any
correlation of the manuscript's scores is computed. The repeat remakes every output under
`PYTHONHASHSEED` 0 to 4 and compares with `cmp`.
