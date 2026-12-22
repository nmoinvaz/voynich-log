# T561 plan: the scribe usually lifts his pen after two half-units, but not always

Issue #177. Written and committed before any T561 text was generated or scored.

## Hypothesis (the scribe's process)

The scribe is T546's, half reading. On his desk are the Latin Bible, six tables and a deck of cards. He spells one
half-word unit at a time, looks at the glyph his pen just finished, and lifts with chance .95 after a word ending
(y n r l m g b u), else .1. New habit: once the word under his pen holds two half-units he usually stops there, but
not always. T546's glyph-tied lifts hold split share, singletons and types but leave word lengths too varied. T547's
hard stop at two fixes the lengths but loses the one-off words. A soft stop should land between them.

## The rule, exactly

- A prefix half and a suffix half count 1 half-unit each. A whole-word unit counts 2.
- T546's pen draw is made as before, from the same stream. When it says "no space" and the open word now holds 2 or
  more half-units, he lifts anyway with chance c. The draw for c comes from its own stream (`cap <seed>`).
- When the open word holds 1 half-unit and the next unit is a whole word, he lifts before it with chance c (T547's
  rule for a unit that would take the word past two). One draw per such meeting.
- The issue says the space at two half-units is "taken with chance c instead of always". This reads c as applying on
  top of the glyph habit, so a full word takes a space with chance p + (1 - p) c. It is the only reading under which
  c 0 is T546, as the issue's control requires.
- c 0 is T546's scribe. c 1 is a hard cap of 2.
- Line width: at c 0, T546's own formula. At c > 0, cipher words per written word expected from the glyph chances and
  the cap, computed exactly over the first 20,000 units (all units when the glyph rule is off, as T547).
- Everything else is T546's, imported and not edited: p_f .95, p_o .1, final set, tables, revisions, card habit.

## Reader

T546's segmenting reader, unchanged. It is told p_f, p_o and the final set, not c.

## Controls, run first

1. c 0 reproduces `results/t546/B_seed680` (lines and layout) byte for byte, with T546's recorded recovery.
2. c 1 reproduces a hard cap of 2 on the T546 base: the reference is T547's own `place` source, with only its pen
   chance replaced by T546's glyph chance and its width expectation by this script's, run on B seeds 630 and 680.
3. c 1 with the glyph rule off (.85, .1) reproduces `results/t547/B_seed690` byte for byte.
4. The expected-words count equals T547's `words_expected` with the glyph rule off at c 1.
5. The final set is y n r l m g b u; T518's classifier controls pass; T529's ratio on the Voynich is .95 (A) and
   1.09 (B); the regular-join share is 8.2% (A) and 6.8% (B).
6. The reader recovers at least 99% of the letters of B seed 630 at c .95, .85 and .7.
7. On every text no spelling is shared between letters on any table and no entry has a changed edge.
8. The reader recovers at least 99% of the letters on every verdict text.

Any failure: control-failed, verdict texts not scored against the Voynich.

## Fit and verdict (issue #177)

Fit: B, seeds 480-482, c in {.95, .85, .7}, medians of three. A cell is eligible if all three readings are at 99% or
more, median split share is within 25% (relative) of Voynich B and median singletons within 10% (relative). Chosen:
the eligible cell with the fewest median T448 misses; tie to singletons closest to Voynich B, then larger c. If no
cell is eligible, the readable cell nearest both bounds (smallest of the larger of split distance / 25% and singleton
distance / 10%; then fewer misses, then larger c) is still run on the fresh seeds, but it cannot be favored. A is held
out.

Verdict: seeds 760-764, A and B, at the chosen c. Medians of five, each section against its own Voynich value.

- **favored**: an eligible cell was chosen, and in both sections types per 10k within 10% (relative), word-length CV in
  band (within the larger of 25% and .03), split share within 25% (relative), singletons within 10% (relative), and
  median T448 misses B at most 2, A at most 3.
- **refuted**: not favored, no grid c has B fit median singletons within 10% together with median CV in band, and the
  chosen c does not hold both in both sections on the verdict seeds.
- **undecided** otherwise.

## Can the evidence go both ways?

Yes. Singletons and word-length CV at c between 0 and 1 are not known before the run, and the two need not move
together: CV may enter its band only near c 1, where singletons are already lost. This is not a blind design. The
soft cap was proposed after T546 and T547 were seen, on the same plaintext and target. Only c and seeds 760-764 are
new.

## Also reported, deciding nothing

The 12 traits per seed, `gates.py` measures, split share, singletons, types per 10k, word-length CV, edge excess, R,
word-pair MI, T529 ratio, regular-join share, half-units per written word and reader accuracy. Verdict texts are saved
in `results/t561/`, grid texts in `results/t561/grid/`.

## Settings and abstaining

Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used. `PYTHONHASHSEED=0`,
`python3 -P -s -B`. Seeds are not replaced or added. A seed with no unambiguous spelling writes no text:
control-failed. T529's ratio abstains where a class has under 30 one-off words. Anything chosen after seeing results
is labeled exploratory.
