# T551 plan: A's scribe uses B's deck, then echoes recent words less often

Issue #167. Written and committed before any T551 text was made or scored.
Not a blind design: T535 (F606) saw A at s 2 and h .4 overshoot near-repeats (+37.3% vs +24.9%) with word types in
band, and T545 (F615) saw A's near-repeats fall with h on the unconcentrated deck.

## Hypothesis (the scribe's process)

One desk serves both hands: the Latin or Italian text, six tables, the concentrated deck, the habit card, the quire
tables copied with edge-keeping changes, and the last five words of the page in view. A's scribe differs in one thing:
he takes the spelling nearest a recent word less often than B's scribe does. A's remaining misses in T533-T545 then
came from giving him the unconcentrated deck and B's habit strength.

## Rule (from the issue)

- T535's settings, s 2 in both sections: r2, m .25, fixed card order, edge-keeping strict r .05, run-together f .08,
  q .50 for A. Only A's h is fitted, from {.1, .2, .3, .4}, on A fit seeds 480-482, Latin Bible: among h with the
  reader at 99% or more on all three, the one whose median near-repeat excess is closest to Voynich A's. Ties take
  the smaller h.
- B is not generated: its settings are T535's and do not depend on A's h.
- Verdict seeds 720-724, Latin Bible and Italian Bible, each with its own reader letter model (as T543), at the one
  h chosen on Latin.
- Near-repeats in band: the T448 match, |x - V| <= max(.25 V, .05), V = +24.9% (about +18.7% to +31.1%).
- **Favored**: on both plaintexts, median A misses of the 12 T448 traits <= 1 and near-repeats in band on at least
  3 of 5 seeds.
- **Refuted**: on either plaintext, median misses >= 3 or near-repeats in band on 0 of 5 seeds.
- **Undecided** otherwise.

## Can the evidence go both ways?

Yes. T535 A at h .4 missed a median of 2 traits with near-repeats in band on 0 of 5, so both bars are open: a lower
h may cure the near-repeats without a new miss, or it may raise types or other misses, as on the s 0 deck.

## Controls, run first

1. h .4, Latin Bible, seed 610 reproduces `results/t535/A_seed610` (lines and layout) byte for byte.
2. Planted h: A texts are made at h .25 (not on the grid), seeds 880-882, Latin Bible. Their median near-repeat
   excess becomes the target of the same fit, over the same grid texts. The fitted h must be within .1 of .25,
   that is .2 or .3. The fit reads only the target's near-repeat number.
3. The reader (holding every quire's tables; he does not know h) recovers at least 99% on every planted and verdict
   text, with no spelling shared between letters and no entry's edge glyph changed. Verdict texts are all made and
   read before any of them is scored. A fit h with a text under 99% is not eligible.

A failed control: control-failed, and nothing is scored past it.

## Settings

T535's, T531's, T530's and T543's code is imported, not edited. `PYTHONHASHSEED=0`, `python3 -P -s -B`,
2 processes, `nice -n 10`.

## Reported, deciding nothing

Per plaintext and seed: the 12 T448 traits, near-repeat excess, types per 10k, edge, R, `gates.py` measures, split
share, reader accuracy. Every text is saved. One line comparing A at s 0 (T545) with A at s 2 at the same h; T545 ran
f .06 and T535's settings are f .08, so that comparison changes the run-together rate as well as the deck. One graph:
A near-repeat excess and types per 10k against h for s 0 (T545) and s 2 (T551), with the Voynich marked.

## Abstaining and labels

No seed is replaced or added. A seed with no unambiguous spelling writes no text: control-failed. Anything chosen
after seeing results is labeled exploratory.
