# T522 plan: strict revised cipher tables on new seeds

Fixed before any run.

## Hypothesis (the scribe's process)

The cipher scribe has six tables and a deck of cards on the desk. For each new quire he copies the tables and alters
some entries by one glyph, reaching for a spelling the tables already hold, but never one that another letter has in
that column on any table. T512's exploratory runs of this rule at r .05 gave the Voynich's drift in a readable cipher.

## Design

- T512's code, imported unchanged, with `STRICT` on and the Naibbe word check on. r = .05.
- B: T509's setting. A: T489's setting. Seeds 540-544 in both, not used by any earlier T512 run.
- Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); the text uses 56,000 letters.
- `PYTHONHASHSEED=0`, `python3 -P -s -B`.

## Controls (first, in this order)

1. The script reproduces `results/t512/explore/strict_*_rev005_B_seed500` (lines and layout) byte for byte. The A
   text of seed 500 is compared too.
2. The reader recovers at least 99% of the plaintext letters on every one of the 10 texts.

Either failure: control-failed, and nothing is scored against the Voynich.

## Decision rule (from issue #138)

Drift matches on a seed when the T448 trait matches the Voynich section's (rho >= .1, p < .01).

- **favored**: drift matches on 5 of 5 seeds in A and in B, with the reader at 99% or more.
- **refuted**: drift matches on fewer than 3 of 5 seeds in either section.
- **undecided** otherwise.

## Abstaining and labels

A seed on which the scribe finds no unambiguous spelling writes no text: control-failed, since the reader cannot be
checked on it. No seed is replaced. Anything chosen after seeing scores is labelled exploratory.

## Cost (descriptive, decides nothing)

Edge MI excess, split share, singletons, h2, near-repeats and the 12 T448 traits, median and seeds matching. Beside
them, the same measures at r = 0 (unrevised tables) on the same seeds, so the price of revision is paired. Also the
count of spellings shared between letters on any quire's tables, which must be 0.
