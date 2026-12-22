# T530 plan: revisions that keep each spelling's first and last glyph

Fixed before any run.

## Hypothesis (the scribe's process)

The cipher scribe has six tables and a deck of cards on the desk. For each new quire he copies the tables and alters
some entries by one glyph, as in T522's strict rule, but he leaves the first and last glyph of every entry as it was:
he only touches the inside. Junction coupling lives at word edges, so it should survive while drift stays.

## Can the evidence go both ways?

Yes. Interior revisions may give too little drift (fewer legal edits, smaller changes to the word stock), and edge
excess may still fall (revised words change what follows them, and card draws differ).

## Count first

Per section, the share of card weight on codes of three or more glyphs. A code is one table entry; its weight is its
table's card count in that section's deck over the total for all 414 codes. Under 30% in either section:
**untestable**, stop.

## Design

- T522 and T512 imported unchanged, strict on, Naibbe word check on, r = .05.
- The only change: `t498_sheet_mutate.edits`, which proposes the one-glyph edits, is filtered to those whose first and
  last glyph equal the entry's. A two-glyph entry may gain a glyph in the middle, since neither edge changes. The same
  codes are drawn as in T522 (7 per column per quire); a drawn code with no legal edit stays as it is (counted stuck).
- B: T509's setting. A: T489's setting. Seeds 590-594. r = 0 on the same seeds as the baseline.
- Also, descriptive only: T522's strict arm (no restriction) on seeds 590-594, so the comparison is paired.
- Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.
- `PYTHONHASHSEED=0`, `python3 -P -s -B`.

## Controls (first)

1. With the restriction off, the script reproduces `results/t522/B_seed540` (lines and layout) byte for byte.
2. Every quire's tables in the T530 arm keep every entry's first and last glyph, and share no spelling between letters.
3. The reader recovers at least 99% of the plaintext letters on every text.

Any failure: control-failed, and nothing is scored against the Voynich.

## Decision rule (issue #146)

Drift matches on a seed when the T448 trait matches the section's (rho >= .1, p < .01). Edge excess is
`gates.edge_excess`, compared as the median of five seeds with the r = 0 median on the same seeds.

- **favored**: drift matches 5/5 in A and B, and T530's median edge excess is within 10% of r = 0 (either side) in both.
- **refuted**: drift matches fewer than 3 of 5 in either section.
- **undecided** otherwise.

## Abstaining and labels

A seed on which the scribe finds no unambiguous spelling writes no text: control-failed. No seed is replaced.
Split share, near-repeats, singletons, h2 and the 12 T448 traits are reported and decide nothing. Anything chosen after
seeing scores is labelled exploratory.
