# T1715 plan: does the next page start the way this page ended?

Issue #1320. A new test, not a recount. If the scribe wrote page after page in the current order, the
end of a page is closer in time to the start of the next page than the start of the same page is.
No decoding: word forms and their places are counted.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## What has been seen

* The plans, reports and scripts of T1678 (paragraph lean, supported), T1701 (page lean across the
  page turn, supported) and T1705 (control-failed).
* T1678's per-paragraph `z` and T1701's page scores are published. This plan's author did not read
  them.
* No paragraph `z` of this design has been computed, and no page pair has been counted.
* `scripts/t1715_run.py` has run only its self-test, on made-up data.

## Inputs

| Input | Role | SHA-256 |
|---|---|---|
| `dl/ivtff/IT2a-n.txt` | decides | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `dl/ivtff/GC2a-n.txt` | exploratory | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| `results/t1607/pairs.json` | twin lists | `8ec2d1bbddac7bff2ba4aa80d90934f56f368eb202c8717d018e8582e0c01a5b` |
| `scripts/t1671.py` | paragraphs and tokens | `41826da362bdc7943335944f062c281fbc012782da8200cae84f7ac4720db0c9` |
| `scripts/t1663.py` | cells, redeal | `ceb4fcae58b4780503fe58564fdcc441f689fdd8658edc52a8c62537d2ddb137` |
| `scripts/t1674.py` | page records, planted redeal | `3c2861dd456d9022f5aaeca9ece437492ce02961e115006f7893ea98b1b79769` |
| `scripts/t1701_run.py` | consecutive page pairs | `3e76f876167dde50f3862dd86ca0245fa3f31ed3b41f76bd92b8f583e7b7fcae` |

The script also checks `t1600.py`, `t442_ivtff.py`, `t442_load.py` and the v101 table (`LOCAL` in the
script). `scripts/t1715_run.py` at this commit is
`c55868b71561682f161c5c8e179b3fbabd09f7bf5de511f6189be4c67c5f7401`.

## Units

* **Tokens** (T1678's): T1607's loader, mid-line words that are a side of a T1607 `GC2a` twin, for
  both files. Pairs `ch`/`sh`, `o`/`qo`, `t`/`k`. A word in two lists counts once in each.
* **Paragraph** (T1678's): from `<%>` to `<$>`, over every `P*` locus of a page.
* **Stratum:** Currier language x pair x twin x fifth of the line.
* **Choice, the main one: the page is not in the stratum.** T1678 held it, to ask what differs inside
  a page. Here the question is whether a lean carries from one page to the next. With each page's own
  totals held, a paragraph's value is only its distance from its own page, and a lean that runs on
  across the page turn is removed with the page. The page-held reading is forecast beside, from
  counts alone, not deciding.
* **Paragraph value:** one cell per paragraph, pooled over the three glyph pairs. `O` is its count of
  A forms. `E` and `V` are summed over the strata of its tokens (`E = sum n K / N`,
  `V = sum n (N-n) K (N-K) / (N² (N-1))`). `z = (O - E) / sqrt(V)`.
* **Choice:** a paragraph has a value if its `V` is at least .5 (T1678's floor), compared exactly.
* **Page pair** (T1701's): difference of places 1 among all pages of one quire in the file, same
  Currier language (`$L`, a missing value being its own group).
* **Kept pairs:** the first page has at least 2 paragraphs, and three paragraphs have a value: page p's
  first and last, and page p+1's first. **Choice:** "first" and "last" are by file order over all the
  page's paragraphs. A pair whose paragraph lacks a value is dropped, not moved to another paragraph.
* Fewer than 3 kept pairs: **undecided**.

## Statistic and null

* `C` = Pearson `r`(last of p, first of p+1) minus `r`(first of p, first of p+1), over the kept pairs.
* 10,000 draws. In each, every pair swaps its "first" and "last" values by its own fair coin; the next
  page's value stays. `random.Random(1715)`, one coin vector per draw in pair order.
* One-sided `p = (1 + draws with C at or above the observed) / 10,001`, slack 1e-9. `p < .01` means at
  most 99 draws reach it.

## Planted copies

A copy keeps every stratum's size and `A` count and redeals the labels with each token's odds
multiplied by `exp(t)`, `t` its paragraph's planted lean. It uses no observed label.

* `t` follows a first-order chain through the paragraphs in file order, across page turns, with lag-1
  correlation .5.
* **Choice:** every paragraph's `t` has SD .6 (T1678's plant size), so the step SD is `.6 sqrt(.75)` =
  .52. The chain restarts at each quire, where no pair crosses.
* **Choice:** one `t` per paragraph, used for all three glyph pairs (T1678's).

## Order of work and gates

1. **Cells**: kept pairs, their tokens and `V`, and how many pairs each step drops. No `O - E`.
   Committed first.
2. **Forecast**, counts alone: 1,000 planted copies (`random.Random(17151)`). At least 970 must give
   `p < .01`, else **control-failed**. No positive control is run and no lean is compared. Committed.
   * On a miss, the lag-1 that gives 97% is searched: .1 to .8 by .1, then .85, .9, .95 and .99, 200
     copies each, same seed. A value with at least 194 is confirmed on 1,000. A chain that is nearly
     constant gives the first and last paragraphs one lean, so power may fall again as the lag-1
     rises, and no value may reach 97%. The whole curve is reported.
3. **Positive control** (decides): 20 planted copies (`random.Random(17152)`); at least 18 must give
   `p < .01`, else **control-failed** and the manuscript is not scored.
4. **Unplanted arm**, beside it, no bar: 20 redeals with no plant (`random.Random(17153)`), counts
   with `p < .01` and `p < .05`. Committed with the positive control.
5. **Score**, `IT2a` and `GC2a`.

`GC2a` runs the same gates. A `GC2a` gate failure drops `GC2a` alone. An `IT2a` failure stops both.

## Decision, from `IT2a` only

1. **control-failed**: an `IT2a` gate missed.
2. **undecided** (choice): fewer than 3 kept pairs.
3. **supported** (writing ran on across the page turn in the current order): `p < .01`.
4. **refuted**: `p > .05`.
5. **mixed**: otherwise.

Abstain (no verdict, report the fault) on a bug, a hash mismatch or two runs that differ. No bar
changes after a value is seen.

## Forecast readings reported, not deciding

200 copies each, from counts alone:

* Step SD .6 instead of a marginal SD of .6 (seed 17155).
* Each glyph pair on its own chain (seed 17156). T1680 found no link between the page leans of
  three such choices.
* One lean per page, chained from page to page (seed 17154). This is the issue's other outcome, so the
  share with `p < .01` shows whether the swap null holds its size when a page's first and last
  paragraphs differ in token count.
* The page-held strata (seed 17157).

## What the statistic cannot tell apart

* A sitting that ran past the page turn from a slow change of subject, exemplar or ink that moves
  within a page.
* Any habit of first paragraphs: `r`(first, first) compares two first paragraphs. A shared habit of
  page-opening paragraphs would lower `C` and work against support.
* A last paragraph is often shorter than a first one, so the two are not exactly exchangeable under
  one lean per page. The page-lean forecast row measures this.
* The pooled value counts one token twice when it is in two pairs.
* A refuted result rules out a chain of the planted size and strength, not a weaker one.

## Commands and reproducibility

Python 3.14, standard library, `nice -n 10`, 2 processes, one per file.

```
python3.14 -B -s scripts/t1715_run.py check
bash scripts/t1715_phase.sh cells    <dl>
bash scripts/t1715_phase.sh forecast <dl>
bash scripts/t1715_phase.sh search   <dl>     # only after a missed forecast
bash scripts/t1715_phase.sh control  <dl>     # only after a passed forecast
bash scripts/t1715_phase.sh score    <dl>     # only after a passed control
bash scripts/t1715_repeat.sh <dl> <scratch>
```

The first run uses `PYTHONHASHSEED=0`. The repeat remakes every phase that ran into `<scratch>` under
`PYTHONHASHSEED=1` and compares with `cmp`. **Choice:** no value depends on set order, so seeds 0 to 4
are not all run unless a difference appears.
