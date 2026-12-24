# T1713 plan: does a page that writes longer e and i runs also add the plume to ch?

Issue #1318. A new test, not a recount. No decoding: word forms and their places are counted.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## Two things the rule does not say

**Direction.** T1663 takes `ch` as its A form. A hand that is generous with strokes writes more
`sh` and longer runs. Choice: here the plume lean is toward `sh`, so both leans rise with more
strokes and the one-sided upper test is the hypothesis's direction. Taken the other way, a generous
hand would give a negative r. Each result also carries `p_lower_tail`.

**Shared tokens.** Many tokens are in a `ch`/`sh` twin and in a run-length twin (`chedy` is in
`chedy`/`shedy` and in `cheedy`/`chedy`). Counted before this plan (`premise.json`, counts only):

| Mid-line twin tokens | `IT2a` | `GC2a` |
|---|---:|---:|
| `ch`/`sh` | 4,279 | 4,567 |
| `e` and `i` runs | 5,987 | 6,458 |
| in both | 1,790 | 1,939 |

A shared token's two choices are tied through the word: `sh` words run long a little more often
(25% against 22% in `IT2a`). This gives r of about -.01 with no page lean at all. It leans against
"supported". The permutation null and the made-up copies do not reproduce it.

Choice: the deciding reading keeps every token, as T1663 and T1679 do. The reading without shared
tokens has no such tie. It is reported beside, with its own power.

## Files and loader

* `IT2a` decides. `GC2a` is exploratory. Files, hashes and the page-wise T1607 loader are T1663's.
* Twins: T1663's `ch`/`sh` list (`results/t1607/pairs.json`). T1679's `e` and `i` lists
  (`results/t1679/t1639_pairs.md`), without `aiiin`/`aiin`. Both are imported.
* Tokens: mid-line twin words, the first and last word of a line left out.
* Strata: Currier language x twin x fifth of the line, with the class. As T1663 and T1679.

## Page scores

* Per token, T1663's expectation and variance from its stratum's margins.
* Plume z of a page: `(sum O - sum E) / sqrt(sum V)` over its `ch`/`sh` tokens, O counting `sh`.
* Run z of a page: the same over its `e` and `i` tokens together, O counting the longer form.
* A page enters with at least 10 tokens in each of the two classes.
* Choice: the 10-token floor replaces the cell floors of T1663 (V at least 2) and T1679 (V at
  least 1). The reading with those floors is reported beside.
* The score run checks that every cell above those floors has the committed z of T1663 (sign turned)
  and of T1679, within 1e-9.

## Statistic and null

* Pearson correlation of the two page z, each page weighted by its token count. Choice: the weight is
  the page's `ch`/`sh` tokens plus its run tokens, so a shared token counts twice. Means are
  weighted and taken over all pages, not per language.
* Null: 10,000 permutations of the run z among pages of one Currier language, `random.Random(1713)`.
  Weights stay with their page. Choice: the same permutations for every made-up manuscript.
* p = (1 + permutations at or above the observed, 1e-9 slack) / 10,001. One-sided upper.

## Made-up manuscripts

A copy keeps every stratum's size and A count and redeals the A labels. Each token's odds are
multiplied by `exp(lean)` of its page. A lean is a fair coin of plus or minus its size, per page.
The two classes are redealt apart, so a copy does not keep the word tie above.

| Arm | Plume lean | Run lean (`e` and `i` alike) | Shared lean on both | Copies | Seed |
|---|---:|---:|---:|---:|---:|
| Calibration | .4 | .6 | none | 20 | 17131 |
| Forecast | none | none | .4 | 1,000 | 17132 |
| Positive control | none | none | .4 | 20 | 17133 |
| Shared beside own, not deciding | .4 | .6 | .4 | 200 | 17134 |

Choice: "added to both classes" in the forecast means the shared lean is the only lean, as in T1680,
T1690 and T1712. The other reading, a shared lean on top of each class's own, is the last row. It is
harder to detect and says how much a "refuted" can miss.

## Order and gates

1. **Calibration.** At most 1 of 20 copies with p below .01. Else **control-failed**, stop.
2. **Forecast**, from counts alone. At least 970 of 1,000 with p below .01. Else **control-failed**,
   with the smallest size on the grid .45 to 3.0 (step .05) that reaches 970. Stop. The forecast
   without shared tokens (seed 17132) is reported beside and gates nothing.
3. **Positive control.** At least 18 of 20 with p below .01. Else **control-failed**, stop.
4. **Score.**

Each step is committed and pushed before the next. `IT2a` gates decide. `GC2a` runs the same gates,
and a `GC2a` miss only drops `GC2a`.

## Decision, from `IT2a`

* **supported** (one stroke habit per page): p below .01.
* **refuted**: p above .05.
* **mixed**: otherwise.
* **undecided**: a bug, a hash mismatch, or a difference between two runs. No verdict is given.

No bar changes after a value is seen.

## Reported, not deciding

* `e` runs alone, `i` runs alone, and Currier B alone, each with its own 10-token rule and null.
* Without shared tokens. With T1663's and T1679's cell floors.
* Permutations within language, section and hand. The same with strata also split by section and
  hand. Either guards against a section that moves both leans, which the deciding null does not.
* `GC2a`, everything.

## What has been seen

This runner has read the scripts of T1663, T1679, T1696 and T1712, T1680's and T1690's plans and
reports, and the counts above. The `score_*.json` of T1663 and T1679 hold the per-page values on
main. No relation between the two has been computed from them or from any file.

## What the statistic cannot tell apart

A hand's stroke habit from anything else on a page that moves both choices, such as section, topic
or a change of hand within a language.

## Commands

Python 3.10, standard library, one process at below-normal priority.

```
py -3.10 -B -s scripts/t1713_lean.py check
py -3.10 -B -s scripts/t1713_premise.py <dl>
bash scripts/t1713_phase.sh calibration <dl>
bash scripts/t1713_phase.sh forecast <dl>
bash scripts/t1713_phase.sh control <dl>
bash scripts/t1713_phase.sh score <dl>
bash scripts/t1713_repeat.sh <dl> <scratch>
```

The first run has `PYTHONHASHSEED=0`. The repeat makes every JSON again under seed 1 and compares
bytes. No value here depends on set order.
