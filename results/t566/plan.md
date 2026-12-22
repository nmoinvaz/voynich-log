# T566 plan: fewer tables, with the chart redrawn for the tables he keeps

Issue #182. Written and committed before any T566 text was written or scored.

Not a blind design: the scribe, plaintext and target are T535's, and the lever was chosen after T565 (F635).

## Hypothesis (the scribe's process)

The cipher scribe keeps k of his six tables on the desk and draws up his little junction chart for those tables, so
every chart call names a table he has. T565's gains in word types and split share then stay, and the coupling between
a word's last glyph and the next word's first glyph survives.

## How r2 was made

`scripts/t466_unfitted.py`: `rnd = random.Random(4662)`, then one `rnd.choice(tables)` for each class of the last
glyph in the order y, n, l, r, other, over the six tables in deck order (alpha, beta1, beta2, beta3, gamma1, gamma2).

**No counts go in.** r2 is a random draw. It was one of six charts (`abc`, r1 to r5) and T466 chose it, with q and m,
by gate measures on Voynich A. T489 onward kept it.

## Rebuild rule (fixed)

The same call, with `tables` = the k tables on the desk in deck order. Same seed 4662, same class order, one draw.
No other seed is tried and no Voynich number is read. T565's choice of which tables stay is unchanged.

| k | y | n | l | r | other |
|---:|---|---|---|---|---|
| 6 (= r2) | gamma1 | alpha | beta1 | beta1 | beta3 |
| 4 | alpha | beta1 | beta1 | beta3 | beta1 |
| 3 | beta2 | alpha | alpha | alpha | beta1 |

The selection that favored r2 is not repeated for k 4 or k 3.

Expectation, stated before any run: at k 4 the draw gives y the table alpha, which holds 45 of the 52 cards, so the
call after y is close to a plain card draw and coupling may not come back.

The reader is told the tables in use and the redrawn chart.

## Settings

T565's scribe and T535's cell imported unchanged; only the chart entry differs. k in {4, 3}. Latin Bible, `vx.bible`,
the first 60,000 words (Genesis on); 56,000 letters used. `PYTHONHASHSEED=0`, `python3 -P -s -B`.

## Controls, run first

1. With six tables the rebuilt chart equals r2, and the text reproduces `results/t535/B_seed610` (lines and layout)
   byte for byte.
2. The reader recovers at least 99% of the letters of that text.
3. Hidden k, as in T565: a B text at k 3, seed 521, stands in for the Voynich. The fit rule run on the fit seeds must
   pick k 3, and the hidden text must be read at 99% or more. With only two candidates this is a weak control: a
   blind pick passes half the time.

Any failure: control-failed, and nothing is compared with the Voynich. Control 3 needs the fit texts, whose measures
do not depend on the target.

## Fit rule (B, seeds 480-482)

Per k, medians over three seeds; the reader is the lowest. Eligible: types per 10k within 25% of the target and reader
99% or more. Pick: fewest of the 12 T448 traits missed; ties go to the smaller relative error in types, then the
larger k (T565's order).

## Verdict rule (issue #182)

Verdict seeds 810-814 at the picked k, B and A. A is held out from the fit (but r2's original selection used A).

- **control-failed**: a control fails, or any verdict text is undecodable or read under 99%.
- **refuted**: in B, the fit-median `gates.py` edge excess is below 60% of Voynich B's at k 4 and at k 3. An
  undecodable k counts as below.
- **favored**: in both sections, the T448 traits Edge MI and R are both in band on at least 4 of 5 seeds, median types
  within 10%, median split share within 25%, median misses at most 2 (B) and 3 (A).
- **undecided** otherwise. If no k is eligible, no verdict seeds are run.

The issue names "edge" without a measure. For refuted it is the gate excess, the number T565 and the issue's tables
quote; for favored it is the T448 trait, which has a band. "Edge and R in band on 4/5" is read as both in band on the
same seed. Verdict seeds are run and reported even if the fit already refutes; they cannot lift that verdict.

## Abstaining

Seeds are not replaced or added. Anything chosen after seeing results is labeled exploratory.
