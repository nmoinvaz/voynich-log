# T585 plan: predict each chart's coupling from the tables before writing a word

Issue #201. Written and committed before any T585 text was generated.

## Hypothesis (the scribe's process)

The cipher scribe has six tables, a deck and a short chart on the desk. After a word he looks at its last sign and, part of
the time, takes the next word's opening table from the chart instead of a card. A chart couples words as much as it makes
the next word's first sign predictable from this word's ending. That can be worked out from the desk alone, before he
writes anything.

Alternative: the measured coupling does not follow this number (the parts of the process the formula leaves out set it).

## Formula (fixed)

- c: the ending class of a word (y, n, l, r, other), from its last glyph.
- s_t(g): the share of table t's 46 spellings (23 whole-word `unigram`, 23 first-half `prefix`, one count each) that open
  with glyph g.
- w_t: table t's share of the 52 cards at s 2: alpha 44, beta1 4, beta2 1, beta3 1, gamma1 1, gamma2 1.
- T(c): the table the arm's chart names for class c.
- q = .70, the B chart-following rate.

P(g | c) = q s_T(c)(g) + (1 - q) sum_t w_t s_t(g)

P(c): counted on `results/t535/B_seed610.lines.jsonl`, over words that have a next word on the same line:
l 2418, other 2376, y 8851, r 3423, n 3333 (total 20401).

Predicted MI = sum_c P(c) sum_g P(g | c) log2( P(g | c) / sum_c' P(c') P(g | c') ), in bits.

The same seed-610 frequencies are used for every arm. Left out on purpose: plaintext letter frequencies, the card habit h,
joins f, redraws of ambiguous pairs and the change of ending frequencies under each chart. Quire revisions keep each
spelling's first glyph, so s_t holds in every quire.

## Predicted MI (bits)

r2 is y gamma1, n alpha, l beta1, r beta1, other beta3: **0.2559**.

| Table | n to it | l to it | y to it (T571, seen) | r to it (T576, seen) |
|---|---:|---:|---:|---:|
| alpha | 0.2559 | 0.2356 | 0.1944 | 0.2210 |
| beta1 | 0.2528 | 0.2559 | 0.1522 | 0.2559 |
| beta2 | 0.2544 | 0.2535 | 0.1597 | 0.2511 |
| beta3 | 0.2750 | 0.2616 | 0.1837 | 0.2566 |
| gamma1 | 0.2433 | 0.2304 | 0.2559 | 0.2119 |
| gamma2 | 0.2721 | 0.2685 | 0.1876 | 0.2714 |

`n to alpha` and `l to beta1` are r2 itself, so those two of the 12 new arms are one text with one prediction. Their B
texts are written once at seeds 920-924 and copied under both names.

The 12 new arms span .2304 to .2750, a narrow range next to the seen arms (.1522 to .2714). Seed spread of the edge excess
in T576 was about .005 to .015, so the rank test has limited resolution. This is a limit of the registered arms; the rule
is not changed.

## Arms

- **Registered:** r2 with only the n entry changed (six tables) and with only the l entry changed (six tables). T535 as is
  (six tables, s 2, h .4, f .08, r .05, q .70). B seeds 920-924.
- **Exploratory:** the prediction against T571's y arms and T576's r arms (edges already seen); r2 with r to gamma2 on seeds
  920-924, A and B; r2 (n to alpha) on A seeds 920-924 as its paired baseline.

Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used. `PYTHONHASHSEED=0`, `python3 -P -s -B`.
The predictions are reproduced by `scripts/t585_predict_mi.py ... predict` (`predict.json`).

## Controls, run first

1. The r2 arm at B seed 610 reproduces `results/t535/B_seed610` (lines and layout) byte for byte.
2. The reader recovers at least 99% of the letters of the control text and of every new text. No text is compared with the
   Voynich until all pass.

## Decision rule (issue #201)

Per arm, the measure is the median over B seeds 920-924 of the `gates.py` edge excess. Over the 12 new arms, rho is
Spearman's rank correlation of that median with predicted MI, ties given average ranks.

- **favored**: rho >= .8.
- **refuted**: rho <= .3.
- **undecided** otherwise.

Reported beside it, deciding nothing: rho over the 11 distinct new arms, over the 12 seen arms and over all 24.

The r to gamma2 check is scored by T535's plan (B misses at most 2, A at most 3) and by the stricter line in the task
(B at most 1, A at most 2, edge excess and R inside the T448 band). Both are reported.

## Abstaining

A failed control, an undecodable text or a text read under 99% gives **control-failed**: no verdict, and nothing is
compared with the Voynich. Seeds are not replaced or added. Anything chosen after seeing results is labeled exploratory.
