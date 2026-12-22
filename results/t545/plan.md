# T545 plan: Currier A's scribe echoes recent words less often than B's

Issue #161. Written and committed before any T545 text was made or scored.
Not a blind design: T533 (F602) and T543 (F614) saw A's near-repeats overshoot at h .4, and A miss word types on
14 of 15 seeds.

## Hypothesis (the scribe's process)

Currier A and B were written by different hands (Davis gives hand 1 to A). Both scribes have the same desk: chart,
habit card, quire tables, modifier, fusion, and the last five words of the page in view. A's scribe takes the spelling
nearest one of those words less often than B's does.

## Rule (from the issue)

- A gets its own h from {.1, .2, .3}, fitted on A, seeds 480-482, Latin Bible: among h with the reader at 99% or
  more on all three, the one whose median near-repeat excess is closest to Voynich A's; ties take the smaller h.
- B keeps h .4.
- Verdict seeds 670-674, Latin Bible and Italian Bible, each with its own reader letter model (as T543), at the one
  h chosen on Latin.
- Refuted: no h of the grid brings A's median near-repeat excess (fit seeds) within 50% of the Voynich's, that is
  |median - V| <= .5 V (V = +24.9%: from about +12.4% to +37.4%).
- Favored: on both plaintexts, median A misses of the 12 T448 traits <= 1, and near-repeats inside the T448 band
  (|x - V| <= max(.25 V, .05): about +18.7% to +31.1%) on at least 4 of 5 seeds.
- Otherwise undecided.

If the fit refutes, the verdict seeds are still run at the chosen h, for the report only.

## Can the evidence go both ways?

Yes. A lower h may bring near-repeats into the band, or the excess may stay high if it does not come from the habit.
Favored is strict: A missed word types at h .4, and the habit adds types, so a lower h is not expected to cure them.
That leaves room for no other miss.

## Controls (first)

1. A seed 600 at h .4, Latin Bible, reproduces `results/t533/A_seed600` (lines and layout) byte for byte.
2. The reader (holding every quire's tables; he does not know h) recovers at least 99% on every text, with no
   spelling shared between letters and no entry's edge glyph changed. Verdict texts are all made and read before any
   of them is scored.

A failed control: control-failed, and nothing is scored past it. An h with a fit text under 99% is not eligible; if
none is eligible, control-failed.

## Settings

As T533 and T543: r .05 edge-keeping quire revisions, A q .50, m .25, s 0, f .06. T533's and T543's code is imported,
not edited. `PYTHONHASHSEED=0`, `python3 -P -s -B`, 2 processes, `nice -n 10`.

## Reported, deciding nothing

Per plaintext and seed: the 12 T448 traits, near-repeat excess, `gates.py` measures, split share, reader accuracy.
Every scored text is saved. One graph: A near-repeat excess against h on the fit seeds, with the verdict seeds,
T533's h .4 seeds (600-604, quoted) and the Voynich.

## Abstaining and labels

No seed is replaced or added. Anything chosen after seeing results is labeled exploratory.
