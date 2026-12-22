# T550 plan: the vocabulary budget, a smaller card stock before joining

Issue #166. Written and committed before any T550 text was scored.

This is not a blind design. The scribe, the plaintext and the target are T535's, and the grid was chosen after T515,
T535 and T544 were seen.

## Hypothesis (the scribe's process)

The cipher scribe has the Latin Bible, six tables and a deck of cards on the desk, as in T535. He favors a handful of
cards, so few spellings are in daily use, and now and then he runs two words together. With a small enough base
stock, joins give one-off words without passing the Voynich's word-type count.

## Can the evidence go both ways?

Yes. A heavier deck lowers types but also lowers singletons (T490), and joins raise both. A cell may hold all three
vocabulary measures, or none may.

## Settings

T535's (r2, m .25, fixed card order, edge-keeping strict r .05, h .4, q .70 B and .50 A), imported unchanged. Varied:
deck exponent s {2, 2.5, 3, 3.5} and run-together rate f {.06, .1, .15, .2}. `PYTHONHASHSEED=0`, `python3 -P -s -B`.

## Time

One B text at s 2, f .08 took 37 s to write, read and measure on this loaded Mac (a text T535 had already scored).
48 grid texts, 1 hidden text and 10 verdict texts at 2 processes come to 20 to 60 minutes. The full 4 x 4 grid is run.

## Controls, run first

1. s 2, f .08 reproduces `results/t535/B_seed610` (lines and layout) byte for byte.
2. The reader recovers at least 99% of the letters of that text.
3. Hidden setting: a B text at s 3, f .15, seed 521 (not an edge cell, not a fit seed) is the fit's target in place
   of the Voynich. The rule below, run on the fit seeds' grid, must pick s 3, f .15.

Any failure: control-failed, and no cell is compared with the Voynich. Control 3 needs the grid texts, so they are
written and measured first; their measures do not depend on the target.

## Fit rule (B, seeds 480-482)

Per cell, medians over the three seeds; the reader is the lowest of the three.

- **Gates** (T456's two, `gates.py`): edge MI excess and singleton share each within 25% of the target's.
- **Eligible**: gates pass and reader at 99% or more.
- **Pick**: among eligible cells, fewest of the 12 T448 traits missed. Ties go, in order, to more vocabulary measures
  held (types within 25%, singletons within 10%, split share within 25%), then the smaller sum of the three relative
  errors, then smaller s, then smaller f.
- If no cell is eligible on the Voynich, the same order picks among readable cells, the choice is exploratory, and the
  verdict cannot be favored.

## Verdict rule (issue #166)

Verdict seeds 710-714 at the chosen cell, B and A. A is held out: it takes no part in the fit. Medians of five seeds.

- **control-failed**: any verdict text under 99% recovery.
- **refuted**: no grid cell's B fit medians hold types, singletons and split share at once (all 16 cells count,
  eligible or not).
- **favored**: in both sections types within 25%, singletons within 10%, split share within 25%, median misses at
  most 2, reader at 99% or more.
- **undecided** otherwise.

h2 is reported and decides nothing. Also reported: the 12 traits, gate measures, near-repeat excess, drift, T518's
slot-regular shares.

## Abstaining

Seeds are not replaced or added. A text with no unambiguous spelling is recorded as undecodable and its cell is not
eligible. Anything chosen after seeing results is labeled exploratory.
