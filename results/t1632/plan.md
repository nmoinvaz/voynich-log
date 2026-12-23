# T1632 plan: does the vowel after ch and sh vary from page to page more than chance?

Issue #1235. A new test, a powered redesign of T1606 with no two-state fit. After Parisel
(arXiv 2604.25979). Committed and pushed before any page share, control or score is computed.
"Choice" marks a step the issue leaves open.

## What has been seen

Page sizes and the pooled vowel mix of each stratum, from `scripts/t1632_power.py` (`power.json`),
and T1606's report. The script counts each page in memory but writes no page's vowel counts.

## Data

| File | Role | SHA-256 |
|---|---|---|
| `dl/ivtff/GC2a-n.txt` | decides | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| `dl/ivtff/ZL3b-n.txt` | exploratory | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |
| `results/t442/t442b_tables.json` | v101 to EVA | `688e8b0a90b685a3cf8fcdd086b96de4847e9b897b7415c5ac370e8f253bc45f` |
| `scripts/t442_ivtff.py` | reader | `0a5eb9421bd669ee12d9cb62cb44f7a42d082ed7c920e8a4a1035da1651317e4` |

* As T1606: the T442 reader, and GC2a (v101) rendered unit by unit to EVA with the pooled T442b
  table. A unit without a mapping becomes `?`.
* Loci: types `P*` only. The issue says paragraph tokens. T1606 also counted labels.

## Units

* A unit is one match of `(?:ch|sh)([eoay])` inside one token. A token with two matches gives two
  units. Nothing is matched across a token break.
* Choice: the four vowels e, o, a, y of the issue's list. T1606 itself counted only o and e.
* A page is eligible with 20 or more units.
* Stratum: (`$I`, `$L`, `$H`) of the file's page header. `$H` is Davis's hand as T1607 used it.
  GC2a and ZL3b agree on all four header fields used. Choice: a missing value is its own level `?`.
* Choice: a stratum with one eligible page has no degrees of freedom and is left out. The count of
  30 eligible pages for `undecided` counts the pages left.

| File | Eligible pages | Pages scored | Units | df |
|---|---:|---:|---:|---:|
| GC2a | 185 | 182 | 11,569 | 510 |
| ZL3b | 183 | 180 | 11,545 | 503 |

## Statistic and null

* Per stratum: Pearson chi-square of the pages by vowels table. df = (pages - 1) x (vowels present
  in the stratum - 1).
* Pooled: the sum of the chi-squares over the sum of the df.
* Null: 10,000 permutations of the units between the pages of each stratum, page sizes kept,
  `random.Random(1632)`. p = (1 + permutations at or above the observed sum) / 10,001.
* A permutation sorts 56 random bits per unit with the vowel code in the low byte.

## Planted size and controls

The paper in `dl/t458_parisel` is arXiv 2604.19762, not 2604.25979. It gives no switch size for this
test. So the plant is the issue's fallback: **the two mixes differ by .10 in the e share.**

* Choice: the two mixes are centered on the stratum's pooled mix, e share q - .05 and q + .05. If
  that leaves 0..1, the pair moves inside it and keeps the gap of .10. The other vowels keep their
  proportions.
* Positive, scored first: every page takes one of the two mixes by a fair coin and redraws all its
  units from it. 20 draws, seed `1632-<file>-pos-<draw>`. Passes if at least 18 draws have p < .01.
* Negative: the units of each stratum are permuted between its pages. 20 draws, seed
  `1632-<file>-neg-<draw>`. Passes if at most 1 draw has p < .01.
* Each draw is scored with the same 10,000 permutations as the manuscript.

### Can the control pass?

2,000 planted and 2,000 permuted copies per file, built from page sizes and pooled mixes alone:

| File | Null 99th percentile of the ratio | Median planted ratio | Planted copies above it |
|---|---:|---:|---:|
| GC2a | 1.153 | 1.330 | .990 |
| ZL3b | 1.164 | 1.333 | .988 |

The 18 of 20 bar is within reach.

## Decision, from GC2a only

Checked in this order:

1. **control-failed**: a GC2a control misses its bar. A failed positive control stops the run: no
   negative control, no score.
2. **undecided**: fewer than 30 pages scored.
3. **supported**: p < .01.
4. **refuted**: p > .05.
5. **mixed**: otherwise.

Choice: a ZL3b control that misses its bar drops ZL3b from the score and leaves GC2a alone.

## Reported, not deciding

* The ratio, df and permutation p of each stratum.
* Facing pages and leaf sides. Leaf: `fNr` with `fNv`. Facing: `fNv` with `f(N+1)r`, across quire
  breaks too. Page ids with a panel number (`f67r1`) are left out, and so is a pair whose two pages
  fall in different strata. Measure: mean total variation distance between the two pages' vowel
  shares. Null: page shares reshuffled among the pages of each stratum, 10,000 times, seed 1632.
  p counts reshuffles with a mean at or below the observed one.
* The same ratio with e and o only, T1606's two vowels.
* ZL3b, the whole score.

## What the statistic cannot tell apart

Units on one page are not independent. A page that repeats one word, or keeps one topic's
vocabulary, also raises the ratio. A `supported` verdict says pages vary more than independent
units would, not that a scribe changed a habit.

## Commands and reproducibility

Python 3.14, standard library, `nice -n 10`, at most 2 processes, one per file.

```
python3.14 -B -s scripts/t1632_lib.py
python3.14 -B -s scripts/t1632_power.py <dl> results/t1632/power.json
sh scripts/t1632_run.sh pos   <dl> results/t1632 <scratch> 0
sh scripts/t1632_run.sh neg   <dl> results/t1632 <scratch> 0
sh scripts/t1632_run.sh score <dl> results/t1632 <scratch> 0
```

The positive control is committed before the score. Then all three run again under
`PYTHONHASHSEED=1` into `<scratch>` and are compared with `cmp`. No value depends on set order.
