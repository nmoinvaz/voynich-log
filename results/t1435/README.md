# T1435 (#1038): independent recount of T104's Voynich line-edge distinctiveness

**supported.** All eight deciding checks match under the reviewed code's
conventions: 1,514 A and 2,439 B lines, first/last shares 2.5/2.1% (A) and
3.9/2.6% (B). The call (undecided for chant words, refuted for neumes) follows.
My blind pass failed three checks, and two steps the report leaves unstated
account for the line counts.

## Checks

| check | printed | judged | brace letters deleted | blind pass |
|---|---:|---:|---:|---:|
| D1 A lines | 1,514 | 1,514 | 1,514 | **1,550** |
| D2 B lines | 2,439 | 2,439 | 2,439 | **2,463** |
| D3 A first | 2.5% | 2.530 | 2.541 | 2.545 |
| D4 A last | 2.1% | 2.147 | 2.129 | **2.154** |
| D5 B first | 3.9% | 3.948 | 3.933 | 3.948 |
| D6 B last | 2.6% | 2.572 | 2.566 | 2.551 |
| D7 over chant words | 3-8x | 2.7-7.9 | 2.7-7.9 | 2.7-7.9 |
| D8 call | F101 | follows | follows | follows |

No value involves random draws. A 50-digit recomputation agrees with each
judged share. The closest to a rounding edge is B first, 0.0018 points under 3.95.

## Loader

T104 was logged before T155, when `vx.lines` deleted letters inside `{...}`
(T792). Both loaders give every printed digit, so the committed loader is
judged and the logged-era one is reported beside it.

## Unstated steps

The last column changes one step from the judged reading (`unstated.csv`).

| step | report and task row | blind | reviewed code, adopted | other choice fails |
|---|---|---|---|---|
| shortest line | first / middle / last unit | 2 words | **3 words** | 2 words: D1 D2 D4 D5 |
| pages | A and B lines | every `$L` page | **`f<n>r/v` only, no fRos** | fRos kept: D2 |
| `<~>` | silent | splits words | **joins** | split: none |
| `<->` | silent | splits | splits | join: D1 D3 D4 D5 |
| comma | silent | splits | splits | join: D1-D7 |
| loci | lines | P only | P only | all: D1 D2 |
| `[a:b]` | silent | first | first | second: D3 |
| `{...}` | silent | letters kept | kept (deleted when T104 ran) | deleted: none |
| word not a-z | silent | drop word | drop word | strip marks: D1 D3 D4; drop line: D1-D5 |
| glyph units | "glyph units" | cth ckh cph cfh ch sh | same | ch sh only: D3 D5; letters: D3 D5 D7 |
| share | MI over entropy, three classes | pooled, no correction | same | edge against rest: D3-D7 |

## Disagreements with the repo's text

Neither changes a verdict.

- F101 says chant words fall between the bars. Their first-symbol share (0.5%)
  is below a quarter of A's (0.625%). Only the last-symbol share is between.
  The call stays undecided, since refuted needs both below a quarter.
- "3 to 8 times the chant phrase values" holds over chant word phrases. Over
  neume phrases it is 5.4 to 13.2 times. The chant values are printed to one
  decimal, so the top ratio over words is only known to about 7.2-8.8.

## Deviation from plan.md

D8's description said chant words fall between a quarter and half of the bars.
That was copied from F101 and is wrong for the first symbol, as above. I judged
D8 by the call T104's rule gives.

## How independent

- `plan.md` and the blind pass (`blind/`, script at b352c50c) were pushed before
  `t101_104.py` or its imports were opened.
- The blind choices were informed by handover notes from earlier recounts of
  other tasks that use this project's readers.
- The blind pass's variants already showed that 3 words gives 1,514 A lines.
  Both bold line-rule choices count as fitted, not as independent confirmation.
- After the counts were committed, `crosscheck.csv` compared my lines with
  `vx.lines`: 0 differ, and `t101_104.edge_info` gives the same shares.

## Out of scope

Chant, neume, staff-line, Latin and Timm rows are taken as printed.

## Run

Python 3.10.0, standard library, one process, below-normal priority, seconds per
step. All exit 0. A second run gave 12 byte-identical files.

```sh
D=../../voynich-log/dl
python3 -I -B scripts/t1435_recount.py $D/ivtff results/t1435/committed committed
python3 -I -B scripts/t1435_recount.py $D/ivtff results/t1435/logged logged
python3 -I -B scripts/t1435_compare.py $D/ivtff results/t1435
python3 -I -B scripts/t1435_crosscheck.py ../../voynich-research $D results/t1435
```

`checks.csv` cites each printed value as file:line. `cases.csv` lists every
ZL3b line behind a blind-pass failure. Negative control: three perturbed targets
are all rejected. Solver at 73d38a1c (built, unused).
