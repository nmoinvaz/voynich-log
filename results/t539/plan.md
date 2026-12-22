# T539 plan: T535's scribe without run-together words

Issue #155. Written and committed before any T539 text was scored. Registered run, no fitting.

This is not a blind design. T535's f 0 ablation (B seeds 610-612) was seen: median misses 2, types per 10k inside
the band. The plaintext, target and quire boundaries are those of every earlier run. Only seeds 630-634 are new.

## Hypothesis (the scribe's process)

The cipher scribe has the Latin Bible, six tables and a deck of cards on the desk, copies the tables at each new quire
keeping every entry's first and last glyph, and sometimes takes the card nearest a word he has just written. In T535
he also runs some words together. Running words together is what gives him too many word types: a scribe who always
lifts the pen between words matches the type count and loses nothing else.

## Can the evidence go both ways?

Yes. f 0 may cost word-pair MI, drift, near-repeats or halves, and T535's ablation already showed misses on the first
three. Types per 10k may also fall outside the band on the new seeds.

## Settings, all fixed

T535's: r2, m .25, fixed card order, s 2, edge-keeping strict quire revisions r .05, card habit h .4, q .70 (B) and
.50 (A). The only change: fusion f .08 becomes f 0. T535's script is imported, not edited. Plaintext: Latin Bible,
`vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used. `PYTHONHASHSEED=0`, `python3 -P -s -B`.

## Controls, run first

1. With f .08 the script reproduces `results/t535/B_seed610` (lines and layout) byte for byte.
2. T518's three controls of the slot-regular classifier pass.
3. On every verdict text no spelling is shared between letters on any table and no entry has a changed edge.
4. The reader recovers at least 99% of the plaintext letters on every verdict text, A and B.

Any failure: control-failed, and no T539 text is scored against the Voynich.

## Decision rule (issue #155)

Verdict seeds 630-634, A and B. Misses are of the 12 T448 traits against the section's Voynich text, median of five
seeds. "Types inside the band" is T448's own match for types per 10k.

- **favored**: median B misses at most 1, median A misses at most 2, and B types per 10k inside the band on at least
  4 of 5 seeds.
- **refuted**: median B misses 3 or more.
- **undecided** otherwise.

## Also reported, deciding nothing

The 12 traits per seed, `gates.py` measures, h2, drift rho, near-repeat excess, split share (expected to fall, as is
h2), T518's slot-regular token and type shares, and the misses of T533 and T535 beside T539's.

## Abstaining

Seeds are not replaced or added. A seed with no unambiguous spelling writes no text: control-failed. Anything chosen
after seeing results is labeled exploratory.
