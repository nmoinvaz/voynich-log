# T1756: does an ordinary scribe repeat the abbreviation choice he just made?

Issue #1362. Plan: [`plan.md`](plan.md), pushed before any value it judges.

## Verdict: refuted

Over 91,749 pairs of consecutive twin tokens in 11 manuscripts, the forms agree **0.17 points less**
often than page and place on the line predict, p .935. The bar for support was p below .01.

**The verdict rests on the null.** The rule's null does not hold which word a token is. With the word
held as well, the same pairs agree **0.23 points more** often than expected, p .0002. That reading would
pass the support bar. It does not decide, and it has no power forecast or control of its own.

![Excess agreement under both nulls](t1756.svg)

## Deciding values

| Value | Observed | Bar | Result |
|---|---:|---|---|
| Forecast: planted 2-point copies with p below .01 | 1,000 of 1,000 | at least 970 | pass |
| Forecast: unplanted copies with p below .01 | 11 of 1,000 | at most 20 | pass |
| Positive control: planted copies with p below .01 | 20 of 20 | at least 18 | pass |
| Negative control: unplanted copies with p below .01 | 0 of 20 | at most 1 | pass |
| Manuscripts: p, one-sided upper | .935 | supported below .01, refuted above .05 | refuted |

| Manuscripts | Value |
|---|---:|
| Units | 91,749 |
| Agreeing units | 63,263 (68.95%) |
| Expected | 63,414.7 (69.12%) |
| Excess | -0.17 points |
| Null 99th percentile | +0.25 points |
| Permutations at or above the observed | 9,351 of 10,000 |

The plant copies the previous token's form with probability .0675. The positive control's copies gave
1.71 to 2.21 points.

## Why the two nulls differ

| Units | Word free: excess | p | Word held: excess | p |
|---|---:|---:|---:|---:|
| all | -0.17 | .935 | +0.23 | .0002 |
| same word (9,259) | +18.19 | .0001 | +0.08 | .336 |
| different words (82,490) | -2.23 | 1.0 | +0.24 | .0002 |
| within a line (46,453) | -0.36 | .987 | +0.39 | .0001 |
| across a line break (45,296) | +0.03 | .435 | +0.06 | .266 |
| without H1 (62,490) | -0.17 | .891 | +0.30 | .0001 |

"Word free" permutes forms within page x place cells, as the rule says. "Word held" permutes within
page x place x word.

The large same-word and different-word values in the first column vanish when the word is held. They
come from each word's own rate of abbreviation: a word agrees with itself more, and with other words
less, than the page's average predicts. The plan named this weakness before any value was counted.

The word-held excess is small. It is about a ninth of the planted 2 points, sits mostly within a line,
and does not show across a line break. Page x place x word cells also do not tell a repeated choice from
crowding or a change of habit inside a page.

## Each manuscript (word free, not deciding)

| Manuscript | Units | Excess | Null 99th percentile | p |
|---|---:|---:|---:|---:|
| D1 | 807 | +0.58 | +0.83 | .054 |
| D4 | 199 | -0.84 | +5.69 | .668 |
| H1 | 29,259 | -0.16 | +0.41 | .818 |
| H3 | 1,239 | +0.99 | +1.96 | .138 |
| H4 | 5,028 | -0.65 | +1.46 | .855 |
| H5 | 6,714 | -0.50 | +1.32 | .822 |
| H7 | 4,960 | +0.25 | +0.57 | .169 |
| H9 | 1,081 | +4.81 | +3.05 | .0002 |
| H11 | 8,789 | +0.18 | +0.75 | .276 |
| H12 | 21,245 | +0.14 | +0.41 | .220 |
| H13 | 12,428 | -1.32 | +0.93 | .999 |

## Other readings (word free, not deciding)

| Reading | Units | Excess | p |
|---|---:|---:|---:|
| Herne hand-made pages | 16,121 | -0.24 | .782 |
| Herne machine-read pages | 74,622 | -0.15 | .914 |
| All pages, no 5-token floor | 91,984 | -0.16 | .931 |

## The Voynich beside it

T1693 found +1.02 points, p .0507, in `IT2a`. It is not the same quantity: T1693 takes neighboring words
of two different twins on one line and holds the twin, the page and the third of the line. This test
shows no repeat in the manuscripts under the rule's null, so it gives no ground to call the Voynich
different on this count.

## What went wrong

* The first `counts` run stopped with `KeyError: 'gt'`, exit 1, before writing any output. Only the Herne
  pages carry a hand-made mark, and the script asked the German pages for it too. The toy check missed it.
  Commit `6b274bc0` fixes the line and adds a toy page without the mark to `check`. It was made before any
  count. The plan and bars did not change.
* The plan's null does not hold the word. The issue's rule asks for page x place cells, so the plan kept
  them and added the word-held reading beside. Both readings are above.

## Commands

`<dl>` is the download folder and `<scratch>` a folder outside the repository.

| Command | Exit | Seconds |
|---|---:|---:|
| `python3.14 -B -s scripts/t1756_repeat.py check` | 0 | 1 |
| `sh scripts/t1756_phase.sh <dl> results/t1756 <scratch> counts`, first try | 1 | 57 |
| `sh scripts/t1756_phase.sh <dl> results/t1756 <scratch> counts` | 0 | 56 |
| the same, `calibrate` | 0 | 131 |
| the same, `forecast` | 0 | 33 |
| the same, `control` | 0 | 494 |
| the same, `score` | 0 | 78 |
| `sh scripts/t1756_repeat.sh <dl> <scratch>` | 0 | 847 |
| `python3.14 -B -s scripts/t1756_plot.py` | 0 | 1 |

The first runs used `PYTHONHASHSEED=0`. `t1756_repeat.sh` made every step again under
`PYTHONHASHSEED=1`, and `counts`, `calibration`, `forecast`, `control` and `score` were byte-identical.
