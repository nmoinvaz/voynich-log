# T570 plan: the chart sends common endings to the tables he seldom deals

Issue #186. Written and committed before any T570 text was written or scored.

Not a blind design: the scribe, plaintext and target are T535's, and the rule was proposed after T565 (F635) and
T566 (F639), from the observation that r2 sends y, the commonest ending, to a seldom-dealt table.

## Hypothesis (the scribe's process)

The cipher scribe keeps k of his six tables on the desk. He knows which endings he writes most and which tables his
deck seldom gives. He writes his junction chart by one rule: after the commonest ending, open from the table that
comes up least; after the next commonest, from the next least, and so on. The next word's opening is then forced away
from what a plain card draw would give, so the coupling between words stays with fewer tables.

## Chart rule (fixed, no draws, no selection)

- **Endings.** The classes of a word's last glyph are y, n, l, r, other (T461). Count the last glyph of every word in
  `results/t535/B_seed610.lines.jsonl` (T535's scribe, six tables, r2; 22,996 words). Rank commonest first. Ties go in
  the order y, n, l, r, other (none occur).
- **Tables.** Rank the k kept tables by cards dealt (T565's re-deal at s 2), fewest first. Among equal card counts the
  table later in deck order comes first, as in T565's order for putting tables away.
- **Assignment.** The i-th ending gets table number i mod k of that ranking.
- The kept tables are T565's. The same chart serves B and A. No Voynich number is read.

| Ending | y | r | n | l | other |
|---|---:|---:|---:|---:|---:|
| Words | 10,030 | 3,848 | 3,748 | 2,720 | 2,650 |

| k | Tables, fewest cards first (cards) |
|---:|---|
| 6 | gamma2 1, gamma1 1, beta3 1, beta2 1, beta1 4, alpha 44 |
| 4 | beta3 1, beta2 2, beta1 4, alpha 45 |
| 3 | beta2 2, beta1 5, alpha 45 |

| k | y | n | l | r | other |
|---:|---|---|---|---|---|
| 6 | gamma2 | beta3 | beta2 | gamma1 | beta1 |
| 4 | beta3 | beta1 | alpha | beta2 | beta3 |
| 3 | beta2 | alpha | beta2 | beta1 | beta1 |

For comparison, r2 is y gamma1, n alpha, l beta1, r beta1, other beta3.

The reader is told the tables in use and the chart.

## Settings

T565's scribe and T535's cell imported unchanged; only the chart entry differs. k in {4, 3}; k 6 with the rule chart
is descriptive only. Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.
`PYTHONHASHSEED=0`, `python3 -P -s -B`.

## Controls, run first

1. With six tables and the chart set to r2, the code reproduces `results/t535/B_seed610` (lines and layout) byte for
   byte.
2. The reader recovers at least 99% of the letters of that text.
3. Hidden k, as in T565 and T566: a B text at k 3, seed 521, under the rule chart, stands in for the Voynich. The fit
   rule run on the fit seeds must pick k 3, and the hidden text must be read at 99% or more. With two candidates this
   is a weak control: a blind pick passes half the time.

Any failure: control-failed, and nothing is compared with the Voynich. Control 3 needs the fit texts, whose measures
do not depend on the target.

## Fit rule (B, seeds 480-482)

As T566. Per k (4, 3), medians over three seeds; the reader is the lowest. Eligible: types per 10k within 25% of the
target and reader 99% or more. Pick: fewest of the 12 T448 traits missed; ties go to the smaller relative error in
types, then the larger k.

## Verdict rule (issue #186)

Verdict seeds 830-834 at the picked k, B and A. A is held out from the fit.

- **control-failed**: a control fails, or any verdict text is undecodable or read under 99%.
- **refuted**: in B, the fit-median `gates.py` edge excess is below 70% of Voynich B's at k 4 and at k 3. An
  undecodable k counts as below.
- **favored**: in both sections, the T448 traits Edge MI and R are both in band on the same seed on at least 4 of 5
  seeds, median types within 10%, median split share within 25%, median misses at most 2 (B) and 3 (A).
- **undecided** otherwise. If no k is eligible, no verdict seeds are run.

Verdict seeds are run and reported even if the fit already refutes; they cannot lift that verdict.

## Abstaining

Seeds are not replaced or added. Anything chosen after seeing results is labeled exploratory.
