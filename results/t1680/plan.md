# T1680 plan: does a page that leans to sh also lean to qo and k, with shared words counted once?

Issue #1283. A new test, not a recount. It retries T1675 (#1278), which was control-failed: dropping
every word that sits in two twin lists left no page with a t/k score. No decoding: word forms and
their places are counted.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## The one change, and a conflict in the rule

A word in two twin lists counts in one pair and is dropped from the other. The issue says it goes to
"the pair with the fewest tokens overall (t/k, then ch/sh, then o/qo)". The counts do not give that
order. Mid-line twin tokens with shared words kept (`premise.json`, counted before this plan):

| Pair | `IT2a` | `ZL3b` |
|---|---:|---:|
| ch/sh | 4,279 | 4,305 |
| t/k | 4,795 | 4,779 |
| o/qo | 5,018 | 5,119 |

* **Named order** (t/k, ch/sh, o/qo) **decides**. Choice: it is the concrete rule in the issue.
* **Count order** (ch/sh, t/k, o/qo) is run beside it through every gate, in `count_order/`. It
  decides nothing.
* The two differ only in the words shared by ch/sh and t/k, such as `chckhy` (279 tokens in `IT2a`).
* Under both, o/qo keeps only the words in no other list. That is the o/qo set of T1675, which had a
  score on 21 `IT2a` pages. So two of the three correlations are expected to rest on few pages.

## What has been seen

* T1607's committed twin lists. T1663's plan, script and report, and T1675's.
* T1663's `score_*.json` hold per-pair page z values, with shared tokens kept in both pairs. No
  relation between pairs across pages has been computed from them or from any file.
* T1675's `counts.json`: pages with a score per pair, with shared words dropped and kept.
* The token counts above. No page score, page count or copy under this task's rule.

## Kept from T1675

`scripts/t1680.py` calls `scripts/t1675.py` and changes only the shared words, the planted SD, the
seeds and the control arms. The data files, hashes and loader are T1675's, listed in
`results/t1675/plan.md`. So are these:

* Twins: the `GC2a` lists of `results/t1607/pairs.json`. A twin with one side left adds nothing.
* The left form is `sh`, `qo` or `k`, the direction of T1607's drift.
* Stratum: Currier language x pair x twin x fifth of the line, margins counted after the change.
* Page score per pair: `(O - E) / sqrt(V)`, kept when `V` is at least 2. A page enters when at least
  two of its three pairs have a score.
* Statistic: the mean of the three Pearson correlations of page scores, pooled over languages.
* Null: 10,000 permutations of page labels within Currier language, separately per pair, now seed
  1680. p = (1 + permutations at or above the observed, 1e-9 slack) / 10,001. "p below .01" means at
  most 99 at or above.

## Planted copies

A copy keeps every stratum's `N` and `K` and redeals the left-form labels, with each token's odds
multiplied by `exp(theta)` of its page.

* **Planted:** one `theta` per page, normal with mean 0 and SD .6, used for all three pairs. Positive
  `theta` means more `sh`, `qo` and `k`. Choice: this is the reading of "in the drift's direction".
* **Unplanted null arm:** the same redeal with every `theta` 0.

## Gates, in order

1. **Forecast**, from counts alone: 1,000 planted copies, `random.Random(16801)`. At least 970 must
   have p below .01. Else stop: **control-failed**. Choice: 1,000 copies, T1663's number.
2. **Positive control**: 20 planted copies, `random.Random(16802)`. At least 18 must have p below .01.
3. **Null arm**, reported beside it: 20 unplanted copies, `random.Random(16803)`. No bar. About .2 of
   20 are expected below .01.

`IT2a` gates decide. `ZL3b` runs the same gates, and a `ZL3b` miss only drops `ZL3b`. If `IT2a`
misses a gate, no page score is made and no correlation is computed, for either file.

## Decision, from `IT2a` in the named order only

1. **control-failed**: a gate missed, or two pairs share fewer than 3 entered pages.
2. **supported** (one state moves the three choices together): p < .01.
3. **refuted**: p > .05.
4. **mixed**: otherwise.

A bug, a hash mismatch or a difference between two runs stops the task. No bar changes after a value
is seen.

## Reported, not deciding

* Each of the three r values with its sign and p, over all pages and per Currier language.
* Sign agreement: among pages with all three scores, the share whose scores have one sign (chance
  near .25). For each two pairs, the share of shared pages with one sign (chance near .5).
* The statistic with strata also split by section and hand, and 200 copies with a shared lean plus a
  separate lean per pair (`random.Random(16804)`), both as in T1675.
* `ZL3b`, the whole score. The count order, the whole score.

## What the statistic cannot tell apart

* A state through a sitting from any page property that moves all three, such as section, hand,
  layout or neighboring vocabulary.
* The o/qo pair is only the words outside the other two lists, a small and special part of o/qo.

## Commands and reproducibility

Python 3.14, standard library, `nice -n 10`, at most 2 processes.

```
python3.14 -B -s scripts/t1680.py check
bash scripts/t1680_phase.sh cells    <dl>
bash scripts/t1680_phase.sh forecast <dl>
bash scripts/t1680_phase.sh control  <dl>
bash scripts/t1680_phase.sh scores   <dl>
bash scripts/t1680_phase.sh result   <dl>
```

Each is then run with `--count-order`. Each phase's output is committed before the next runs. The
pair counts and the forecast are committed before any correlation of the manuscript. A repeat remakes
every output under `PYTHONHASHSEED=1` into an empty folder and compares with `cmp`. Nothing in the
code takes a value from set order, so the repeat is not run under five seeds.
