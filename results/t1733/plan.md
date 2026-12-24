# T1733 plan: with section and hand held, do longer e and i runs still go with plain ch?

Issue #1339. Exploratory: the direction was seen in T1713, so no call here can confirm it. No
decoding: word forms and their places are counted. "Choice" marks a step the issue leaves open.

## What has already been seen

This test is not blind. `results/t1713/README.md` (T1713, same runner) already reports these, with
permutations within language, section and hand under seed 1713:

| File | Pages | r | lower-tail p |
|---|---:|---:|---:|
| `IT2a` | 84 | -.522 | .0094 |
| `GC2a` | 93 | -.546 | .0041 |

The same report has r = -.530 (`IT2a`) for Currier B alone. It does not report single sections.
What is new here: seed 1733, pages alone in their stratum left out, a two-sided p, the gates and the
split by section.

The two-sided definition below decides how a lower tail near .0094 is read. Doubling it gives about
.019 (mixed). A p by distance from the null's mean would give about .01. The choice is made knowing
this.

A textbook (Fisher z) estimate for r = -.3 on about 81 pages at two-sided p below .01 gives power
near .6. The bar is .97. The forecast is likely to fail. It is run as fixed.

## Units, loader, tokens

All from `scripts/t1713_lean.py`, imported unedited through `scripts/t1733_lean.py`.

* `IT2a` decides. `GC2a` is beside it. Files, hashes and the page-wise loader are T1663's.
* Pairs: T1663's `ch`/`sh` twins (`results/t1607/pairs.json`). T1679's `e` and `i` twins
  (`results/t1679/t1639_pairs.md`), without `aiiin`/`aiin`.
* Tokens: mid-line twin words. The first and last word of a line are left out.
* Page leans, unchanged: cells stratified by Currier language x twin x fifth of the line. Plume z
  counts `sh`. Run z counts the longer form, `e` and `i` together.
* A page is eligible with at least 10 tokens in each class.
* Negative r therefore means longer runs go with plain `ch`.

Choice: "change only the strata" means the strata of the permutation. The cells that make the page
leans stay as they are, since the rule says "T1713's page leans".

## Strata, statistic, null

* Stratum of a page: (language `L`, section `I`, hand `H`) from the page header. A missing field is
  `?`.
* A page alone in its stratum among the eligible pages is left out and counted.
* r: T1713's token-weighted Pearson correlation over the kept pages.
* Null: 10,000 permutations of the run z within strata, `random.Random(1733)`. Weights stay with
  their page. The same permutations for every made-up copy.
* Choice, two-sided p: `min(1, 2 * (1 + k) / 10001)`, k the smaller of the counts of permutations at
  or below and at or above the observed r (1e-9 slack). The null need not center on 0.
* Reported beside, not deciding: p by distance from the null's mean.

## Made-up copies

A copy keeps every cell stratum's size and A count and redeals the A labels. A token's odds are
multiplied by `exp(lean)` of its page. A lean is a fair coin of plus or minus its size, per page.

* **Negative control (calibration).** T1713's independent leans: plume .4, run .6, none shared.
  20 copies, seed 17331. Bar: at most 1 with p below .01.
* **Positive control (forecast).** One shared coin per page, of size s, entering the plume lean
  negated and the run lean as it is, and no other lean. 1,000 copies, seed 17332. Bar: at least 970
  with p below .01.
* Choice, s "giving r of -.3": the mean r of 200 copies (seed 17335) is measured on a grid of s from
  .01 to 2.00, step .01. Bisection finds the first s with mean r at or below -.3. Of it and the step
  below, the one with mean r nearer -.3 is used. The forecast's own mean r is reported.
* Both use counts alone. No observed lean enters.
* Not deciding: the same forecast with target r -.35, -.40, -.45 and -.50, to show what size of
  effect the test can see.

## Order and gates

Each step is committed and pushed before the next.

1. Stratum counts (`counts_*.json`).
2. Calibration. A miss: **control-failed**, stop.
3. Forecast, the positive control. A miss: **control-failed**, stop. The manuscript is not scored.
4. Score, only after both pass for `IT2a`. `GC2a` runs the same gates, and a `GC2a` miss only drops
   `GC2a`.

The message asks for the positive control first. The issue says calibration first. The issue's order
is followed. Both come before any score.

## Decision, from `IT2a`

* **supported** (the link holds with section and hand held): p below .01 and r below the null's mean.
* **refuted**: p above .05, or p below .01 with r above the null's mean.
* **mixed**: otherwise.
* **control-failed**: a gate above misses.
* **undecided**: a bug, a hash mismatch, or a difference between two runs.

The issue gives no supported or refuted bar. These are T1713's, made two-sided. No bar changes after a
value is seen. Every call is exploratory.

## Score, if the gates pass

r, two-sided p, pages kept and left out: all pages, Currier B alone, and each section `I` with at
least 10 kept pages. Smaller sections are listed with their page counts only. A subset keeps the same
strata and seed.

## Commands

Python 3.10, standard library, one process at below-normal priority. `<dl>` holds the
transliteration files.

```
py -3.10 -B -s scripts/t1733_lean.py check
bash scripts/t1733_phase.sh counts <dl>
bash scripts/t1733_phase.sh calibration <dl>
bash scripts/t1733_phase.sh forecast <dl>
bash scripts/t1733_phase.sh score <dl>
bash scripts/t1733_repeat.sh <dl> <scratch>
```

The first run has `PYTHONHASHSEED=0`. The repeat makes every JSON again under seed 1 and compares
bytes. No value here depends on set order.
