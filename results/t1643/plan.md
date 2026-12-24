# T1643 plan: does the vowel after ch and sh switch from page to page with the word held fixed?

Issue #1246. A new test, the follow-up named in T1632's caveat. Source: Parisel, arXiv 2604.25979.
Committed and pushed before the power precheck, any control or any page share of a twin form is
computed. "Choice" marks a step the issue leaves open.

## What has been seen

* T1632's report: page-level vowel ratio 2.95 (GC2a) and 2.86 (ZL3b), its strata and page pairs.
  Its `power.json` holds pooled vowel mixes per stratum, three of which are single pages.
* The twin list, `twins.json`: file-wide type counts in paragraph text. No page is kept.
* No page's counts of a twin form.

## Data and reading

The loader, rendering, strata and token reading are T1632's, unchanged.

| File | Role | SHA-256 |
|---|---|---|
| `dl/ivtff/GC2a-n.txt` | decides | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| `dl/ivtff/ZL3b-n.txt` | exploratory | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |
| `results/t442/t442b_tables.json` | v101 to EVA | `688e8b0a90b685a3cf8fcdd086b96de4847e9b897b7415c5ac370e8f253bc45f` |
| `scripts/t442_ivtff.py` | reader | `0a5eb9421bd669ee12d9cb62cb44f7a42d082ed7c920e8a4a1035da1651317e4` |
| `scripts/t1632_lib.py` | chi-square and shuffle | `f84de41fbf45933549e6332f126d203b7686ccdb30628635b105124a40194c44` |

Loci of types `P*` only. Stratum: (`$I`, `$L`, `$H`), a missing value being its own level `?`.

## Twins (`twins.json`)

* A frame is a word with the vowel (e, o, a, y) after one `ch` or `sh` left open.
* Choice: a form needs at least 20 tokens in the file's paragraph text, counted per file. Words
  holding `?` are left out.
* Choice: a frame with three such forms stays one group, a table of three columns, so no token is
  counted twice. Only `sh_` (she, sho, shy) has three.
* Choice: no type may sit in two groups. None did.

| File | Groups | Tokens | Groups with an e form |
|---|---:|---:|---:|
| GC2a | 12 | 2893 | 8 |
| ZL3b | 11 | 2642 | 7 |

The groups without an e form (`ch_l`, `ch_r`, `ch_`, `sh_r`) count in the statistic.

## Units

* A page is eligible with 10 or more twin tokens, all groups together.
* A cell is one group in one stratum. Its table is the eligible pages that hold the group, by form.
* A cell with one page or one form has no degrees of freedom and is left out.
* Choice: the 30-page bar for `undecided` counts the pages left in at least one cell.

## Statistic and null

* Per cell: Pearson chi-square. df = (pages - 1) x (forms present - 1).
* Pooled: the sum of the chi-squares over the sum of the df.
* Null: 10,000 permutations of each cell's tokens between its pages, page counts kept,
  `random.Random(1643)`. p = (1 + permutations at or above the observed sum) / 10,001.

## Power precheck

2,000 planted and 2,000 permuted copies per file from page sizes and pooled cell mixes. It writes
summaries only, since the mix of a small cell shows its pages' shares.

Choice: if under half of the GC2a planted copies pass the null's 99th percentile, 18 of 20 is out
of reach (chance under .001). Then the run stops as `control-failed` with no observed value.
Otherwise the 20 draws decide.

## Controls, scored first

* Positive: every page takes one of two form mixes by a fair coin, one coin per page for all its
  groups, and redraws its twin tokens. 20 draws, seed `1643-<file>-pos-<draw>`. Passes if at least
  18 draws have p < .01.
* Choice: the two mixes are centered on the cell's pooled mix, e share q - .075 and q + .075,
  shifted inside 0..1. The other forms keep their proportions. If the cell is all e, the rest is
  split evenly among the group's other forms.
* Choice: a group without an e form has no e share to move, so it redraws from its cell mix. This
  dilutes the plant.
* Negative: each cell's tokens are permuted between its pages. 20 draws, seed
  `1643-<file>-neg-<draw>`. Passes if at most 1 draw has p < .01.
* Each draw is scored with the same 10,000 permutations as the manuscript.

## Decision, from GC2a only

Checked in this order:

1. **control-failed**: a GC2a control misses its bar. A failed positive control stops the run.
2. **undecided**: fewer than 30 pages scored.
3. **supported**: p < .01.
4. **refuted**: p > .05.
5. **mixed**: otherwise.

Choice: a ZL3b control that misses its bar drops ZL3b from the score and leaves GC2a alone.

## Reported, not deciding

* Ratio, df and p of each stratum and of each twin group, uncorrected.
* Bifolium agreement. A page's lean is its e tokens minus the number expected from its cells, over
  the standard deviation, from groups with an e form. Pairs: pages on different leaves of one
  bifolium (`$Q`, `$B`), and the two sides of a leaf. Both pages in one stratum, panel pages left
  out. Mean absolute difference of the leans against leans reshuffled within stratum, 10,000
  times, seed 1643. p counts reshuffles at or below the observed mean.
* ZL3b, the whole score.

## What the statistic cannot tell apart

* The issue says a page's topic cannot favor one twin. That holds only if the twins are one word
  spelled two ways. If `chedy` and `chody` are different words, a topic can favor one.
* Tokens on one page are still not independent. A page that repeats one form, or copies its
  neighbors, raises the ratio without any habit of the scribe.

## Commands and reproducibility

Python 3.14, standard library, `nice -n 10`, at most 2 processes.

```
python3.14 -B -s scripts/t1643_twins.py <dl> results/t1643/twins.json
python3.14 -B -s scripts/t1643_lib.py
python3.14 -B -s scripts/t1643_power.py <dl> results/t1643/power.json
sh scripts/t1643_run.sh pos   <dl> results/t1643 <scratch> 0
sh scripts/t1643_run.sh neg   <dl> results/t1643 <scratch> 0
sh scripts/t1643_run.sh score <dl> results/t1643 <scratch> 0
sh scripts/t1643_repeat.sh <dl> results/t1643 <scratch>
```

The last runs all three again under `PYTHONHASHSEED=1` and compares with `cmp`. No value depends on
set order.
